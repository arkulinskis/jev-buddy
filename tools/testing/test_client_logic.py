"""Tests for the pure Python the pages run in the browser: errmatch, fit, budget, convert, calib.

    python tools/testing/test_client_logic.py
"""
import importlib.util
import itertools
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


errmatch, fit, budget, convert, calib = [load(ROOT / "client_code" / (n + ".py"), "c_" + n) for n in ("errmatch", "fit", "budget", "convert", "calib")]
KB = load(ROOT / "server_code" / "kb_data.py", "kb_data").KB
bad, n = [], [0]


def ok(name, good, got=""):
    n[0] += 1
    if not good:
        bad.append("%s: %s" % (name, got))


# ---- error lookup
CASES = [('{"error":{"code":402,"message":"Insufficient credits. Add more using https://openrouter.ai/credits"}}', "credits"),
         ("requests.exceptions.HTTPError: 429 Client Error: Too Many Requests for url: https://openrouter.ai/api/v1/decisions", "rate"),
         ("KeyError: 'OPENROUTER_API_KEY'", "env"), ("401 Unauthorized", "key"), ("429", "rate"), ("529", "overloaded"),
         ('{"error":{"message":"typesafe/jev-1.16 is not a chat model","code":400}}', "chat-endpoint"),
         ("max_tokens_exceeded", "too-long"), ("Error: connect ECONNREFUSED 127.0.0.1:8000", "own-server"),
         ("Access to fetch at 'https://openrouter.ai' from origin 'http://localhost' has been blocked by CORS policy", "browser"),
         ("requests.exceptions.ReadTimeout: HTTPSConnectionPool: Read timed out.", "timeout"),
         ("HTTP/1.1 502 Bad Gateway", "bad-gateway"), ("status code 413", "too-big"), ("503 Service Unavailable", "no-provider")]
for text, want in CASES:
    got = errmatch.find(text, KB["ERRORS"])
    ok("lookup " + text[:40], got and got[0]["e"]["id"] == want, [h["e"]["id"] for h in got])
for e in KB["ERRORS"]:   # each entry's own phrases find it
    for p in e["any"]:
        got = errmatch.find((e["codes"][0] + " error: " if e["codes"] else "") + p, KB["ERRORS"])
        ok("%s finds itself by %r" % (e["id"], p), e["id"] in [h["e"]["id"] for h in got], [h["e"]["id"] for h in got])
ok("nothing for nonsense", errmatch.find("the cat sat on the mat 4711", KB["ERRORS"]) == [])
ok("nothing for empty", errmatch.find("  ", KB["ERRORS"]) == [])
ok("keys hidden", "abcdef" not in errmatch.hide_keys("Bearer sk-or-v1-abcdefabcdefabcdef"), errmatch.hide_keys("Bearer sk-or-v1-abcdefabcdefabcdef"))

# ---- fit: every combination ends in an answer, and the three outcomes are all there
kinds, routes = {}, set()
for combo in itertools.product(*[[k for k, _ in q["options"]] for q in fit.QUESTIONS]):
    a = dict(zip([q["id"] for q in fit.QUESTIONS], combo))
    r = fit.decide(a)
    kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    routes |= {x for x, _ in r["next"]}
    ok("fit packs", fit.unpack(fit.pack(a)) == a)
    ok("text is always no", a["out"] != "text" or r["kind"] == "no")
    ok("harm is never yes", a["wrong"] != "harm" or r["kind"] != "yes")
    ok("own machines get no hosted advice", a["where"] != "own" or not {"run/first-call", "starters"} & {x for x, _ in r["next"]})
ok("fit has all three outcomes", set(kinds) == {"yes", "rule", "no"}, kinds)
ok("broken share link", fit.unpack("zz") == {} and not fit.complete(fit.unpack("a--zz")))

# ---- budget
p = budget.plan(100000, 250, 2.0, 50, 100, 0.042)
ok("day", abs(p["day"] - 1.05) < 1e-9, p)
ok("allowed", p["allowed"] == 190476, p["allowed"])
ok("allowed never over the cap", p["allowed"] * p["call"] <= 2.0 + 1e-9)
ok("alarms", [a[0] for a in p["alarms"]] == [50, 80, 100])
ok("suggest", p["suggest"] == 5.0 and budget.round_up(0.63) == 1 and budget.round_up(13) == 20, p["suggest"])
ok("zero is fine", budget.plan(0, 0, 0, 0, 0, 0.042)["allowed"] == 0)

# ---- converter
r = convert.convert(json.dumps({"type": "object", "properties": {
    "category": {"type": "string", "enum": ["billing", "bug", "other"], "description": "What the ticket is about"},
    "is_urgent": {"type": "boolean"}, "anger": {"type": "integer", "minimum": 1, "maximum": 5},
    "summary": {"type": "string"}, "tags": {"type": "array", "items": {"enum": ["vip", "trial"]}}, "amount": {"type": "number"},
    "confidence": {"type": "number", "minimum": 0, "maximum": 1}}}))
q = r["questions"]
ok("schema enum", q["category"]["type"] == "choice" and list(q["category"]["criteria"]) == ["billing", "bug", "other"], q)
ok("schema bool", q["is_urgent"]["type"] == "noul")
ok("schema scale", q["anger"]["type"] == "score" and len(q["anger"]["criteria"]) == 5)
ok("schema array", q["tags_vip"]["type"] == "noul" and q["tags_trial"]["type"] == "noul", list(q))
ok("schema leaves text and numbers", [x[0] for x in r["left"]] == ["summary", "amount"], r["left"])
r = convert.convert("""You are a support agent. Read the ticket and answer in JSON.
Classify the ticket as billing, technical or sales.
Is the customer asking for a refund?
Rate the anger from 1 to 5.
Write a short summary.
Priority:
- high: the site is down
- low: a question
""")
q = r["questions"]
ok("prompt list", any(x["type"] == "choice" and {"billing", "technical", "sales", "other"} == set(x["criteria"]) for x in q.values()), q)
ok("prompt yes/no", any(x["type"] == "noul" and "refund" in x["instructions"] for x in q.values()), q)
ok("prompt scale", any(x["type"] == "score" and len(x["criteria"]) == 5 for x in q.values()), q)
ok("prompt bullets", "priority" in q and q["priority"]["criteria"].get("high") == "The site is down", q)
ok("prompt leaves the writing", any("summary" in a.lower() for a, _ in r["left"]), r["left"])
ok("names are valid", all(__import__("re").match(r"^[a-z][a-z0-9_]{0,39}$", k) for k in q), list(q))
ok("nothing in, nothing out", convert.convert("")["questions"] == {})

if hasattr(calib, "sim"):   # the shared threshold maths: landing gate = simulator
    rows = calib.synthetic()
    pre = calib.prefix(rows)
    for a, f in ((0.8, 0.5), (0.5, 0.0), (0.99, 0.75), (0.7, 0.9)):
        s = calib.sim(pre, a, f)
        f2 = min(f, a)
        slow = [sum(1 for c, g in rows if calib._bucket(c) >= calib.step(a)), sum(1 for c, g in rows if calib._bucket(c) >= calib.step(a) and not g),
                sum(1 for c, g in rows if calib.step(f2) <= calib._bucket(c) < calib.step(a))]
        ok("sim %s/%s" % (a, f), [s["auto"], s["wrong"], s["confirm"]] == slow and s["auto"] + s["confirm"] + s["human"] == 600, (s, slow))

print("client logic: %d checks, %d failed" % (n[0], len(bad)))
for b in bad:
    print("  FAIL " + b)
sys.exit(1 if bad else 0)
