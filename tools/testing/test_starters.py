"""Runs every starter in tools/starters against the local stand-in server (standin.py): a good reply, 400, both kinds of
402, 429, 5xx, 529, a timeout, an HTML error page, a refusal, and the daily cap under parallel requests.
    python tools/testing/test_starters.py [--deps]     --deps: also LangGraph, FastAPI (installed here) and Express (npm)
Prints ALL OK. This proves the error handling, not the model: nothing here talks to Jev."""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

import standin

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE.parent / "starters"
server, BASE = standin.start()
tmp = pathlib.Path(tempfile.mkdtemp(prefix="jbstart"))
n = 0


def ok(name, cond, detail=""):
    global n
    n += 1
    if not cond:
        print("FAIL", name, detail)
        sys.exit(1)


def bundle(kind, *parents):
    d = tmp / kind
    d.mkdir()
    for p in (*parents, kind):
        for f in (SRC / p).iterdir():
            shutil.copy(f, d / f.name)
    return d


def env(mode, **more):
    e = {k: v for k, v in os.environ.items() if not k.startswith(("OPENROUTER", "DECISIONS", "JEV"))}
    return dict(e, DECISIONS_URL="%s/%s" % (BASE, mode), PYTHONIOENCODING="utf-8", NODE_NO_WARNINGS="1", **more)


def run(cmd, cwd, mode, **more):
    standin.SEEN.pop(mode, None)
    t = time.time()
    r = subprocess.run(cmd, cwd=cwd, env=env(mode, **more), capture_output=True, text=True, encoding="utf-8", timeout=90)
    return r.stdout.strip(), r.stderr.strip(), standin.SEEN.get(mode, 0), time.time() - t


PY = [sys.executable, "main.py"]
JS = ["node", "main.mjs"]
CASES = [  # mode, message, expected start, number of requests
    ("good", "I was charged twice", "billing", 1), ("good", "the app crashes", "tech", 1), ("good", "hello", "human  (not sure", 1),
    ("e400", "x", "human  (error 400", 1), ("e402", "x", "human  (error 402", 1), ("flight", "I was charged", "billing", 2),
    ("e429", "I was charged", "billing", 2), ("toolarge", "x", "human  (error 429", 1), ("longwait", "x", "human  (error 429", 1),
    ("e500", "I was charged", "billing", 3), ("e529", "x", "human  (error 529", 4), ("html", "I was charged", "billing", 2),
    ("notjev", "x", "human  (error 200", 1), ("refusal", "x", "human  (not sure", 1), ("missing", "x", "human  (not sure", 1)]
py, js = bundle("python"), bundle("javascript")
for cmd, cwd in ((PY, py), (JS, js)):
    for mode, msg, want, calls in CASES:
        out, err, seen, secs = run(cmd + [msg], cwd, mode)
        ok("%s %s" % (cmd[0], mode), out.startswith(want) and seen == calls, "%r %r calls=%s" % (out, err, seen))
    # no key and no own server: a clear message, nothing sent
    e = {k: v for k, v in env("x").items() if k != "DECISIONS_URL"}
    r = subprocess.run(cmd, cwd=cwd, env=e, capture_output=True, text=True, timeout=30)
    ok("no key", "OPENROUTER_API_KEY is not set" in r.stdout, r.stdout + r.stderr)

# timeouts: gives up inside the deadline
t = time.time()
r = subprocess.run([sys.executable, "-c", "from jev import *\ntry: ask('x', {'a': {'type': 'noul', 'instructions': 'x'}}, timeout=1, deadline=3)\nexcept JevError as e: print(e.status, e)"],
                   cwd=py, env=env("slow"), capture_output=True, text=True, timeout=60)
ok("python timeout", r.stdout.startswith("0 no reply") and time.time() - t < 7, r.stdout + r.stderr)
r = subprocess.run(["node", "--input-type=module", "-e", "import {ask} from './jev.mjs'; try { await ask('x', {a:{type:'noul',instructions:'x'}}, {timeout:1000, deadline:3000}) } catch (e) { console.log(e.status, e.message) }"],
                   cwd=js, env=env("slow"), capture_output=True, text=True, timeout=60)
ok("node timeout", r.stdout.startswith("0 no reply: timed out"), r.stdout + r.stderr)

# the cap under parallel requests: three processes, many requests each, one budget file
CAP = 0.002
worker_py = "import threading\nfrom jev import ask\nfrom budget import *\nimport main\nb = Budget(%r, alarm=lambda m: print('ALARM', m, flush=True))\ndef go():\n    for i in range(20):\n        try: ask('I was charged', main.QUESTIONS, budget=b); print('sent', flush=True)\n        except BudgetReached: print('stopped', flush=True)\nts = [threading.Thread(target=go) for _ in range(8)]\n[t.start() for t in ts]; [t.join() for t in ts]" % CAP
worker_js = "import {ask} from './jev.mjs'; import {Budget, BudgetReached} from './budget.mjs'; import {QUESTIONS} from './route.mjs'; const b = new Budget(%r, undefined, m => console.log('ALARM', m)); await Promise.all(Array.from({length: 160}, async () => { try { await ask('I was charged', QUESTIONS, {budget: b}); console.log('sent') } catch (e) { if (!(e instanceof BudgetReached)) throw e; console.log('stopped') } }))" % CAP
for name, cmd, cwd in (("python", [sys.executable, "-c", worker_py], py), ("node", ["node", "--input-type=module", "-e", worker_js], js)):
    for f in cwd.glob("jev_budget*"):
        f.unlink()
    standin.SEEN.pop("busy", None)
    ps = [subprocess.Popen(cmd, cwd=cwd, env=env("busy"), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(3)]
    outs = [p.communicate(timeout=120) for p in ps]
    text = "\n".join(o[0] for o in outs)
    ok(name + " cap: no crash", all(p.returncode == 0 for p in ps), "\n".join(o[1] for o in outs)[-800:])
    spent = standin.SEEN["busy"] * standin.COST
    ok(name + " cap holds", text.count("sent") == standin.SEEN["busy"] and 0 < spent <= CAP, "spent %.6f of %s" % (spent, CAP))
    ok(name + " stops the rest", text.count("stopped") > 0)
    for level in ("50%", "100%"):
        rang = text.count("budget: %s of" % level)   # 50% looks at money really spent: a burst can hit the cap before that
        ok(name + " alarm once " + level, rang == 1 or (level == "50%" and spent < CAP * 0.5 and rang == 0), "rang %d times" % rang)
    print("     %s: %d of 480 requests sent, $%.5f of a $%.3f cap" % (name, standin.SEEN["busy"], spent, CAP))

out, err, seen, _ = run([sys.executable, "evaluate.py", "labelled.csv", "a/one", "a/two"], py, "good")
ok("evaluate", "3 of 3 right" in out and "Different answers: 0 of 3" in out and (py / "calibration.csv").read_text().splitlines()[1] == "0.97,1", out + err)

if "--deps" in sys.argv:
    lg = bundle("langgraph", "python")
    out, err, *_ = run([sys.executable, "graph.py", "I was charged twice"], lg, "good")
    ok("langgraph auto", "Billing has your message" in out, out + err)
    out, err, *_ = run([sys.executable, "graph.py", "x"], lg, "e529")
    ok("langgraph human", "A person will read this" in out, out + err)

    def web(cmd, cwd, port):
        p = subprocess.Popen(cmd, cwd=cwd, env=env("good", PORT=str(port)), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            for _ in range(100):
                try:
                    urllib.request.urlopen("http://127.0.0.1:%d/health" % port, timeout=2)
                    break
                except OSError:
                    time.sleep(0.2)
            def post(body):
                q = urllib.request.Request("http://127.0.0.1:%d/triage" % port, json.dumps(body).encode(), {"Content-Type": "application/json"})
                try:
                    with urllib.request.urlopen(q, timeout=20) as r:
                        return r.status, json.loads(r.read())
                except urllib.error.HTTPError as e:
                    return e.code, None
            a, b, c = post({"message": "I was charged twice"}), post({"message": "hello"}), post({"message": ""})
            h = json.loads(urllib.request.urlopen("http://127.0.0.1:%d/health" % port).read())
            return a, b, c, h
        finally:
            p.kill()
    fa = bundle("fastapi", "python")
    a, b, c, h = web([sys.executable, "-m", "uvicorn", "app:app", "--port", "8791"], fa, 8791)
    ok("fastapi", a[1]["queue"] == "billing" and b[1]["queue"] == "human" and c[0] == 422 and h["spent_today_usd"] > 0, str((a, b, c, h)))
    ex = bundle("express", "javascript")
    subprocess.run(["npm", "install", "--silent", "--ignore-scripts"], cwd=ex, shell=os.name == "nt", check=True, timeout=300)
    a, b, c, h = web(["node", "server.mjs"], ex, 8792)
    ok("express", a[1]["queue"] == "billing" and b[1]["queue"] == "human" and c[0] == 400 and h["spent_today_usd"] > 0, str((a, b, c, h)))
shutil.rmtree(tmp, ignore_errors=True)
print("ALL OK (%d checks, against the stand-in server)" % n)
