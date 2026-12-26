"""When was a code example really run? Records of real runs, and the newest Jev version we know of.

The guide shows two different, true labels: "Checked against the docs on <date>" (theme/assets/jb-kb.js) and
"Run on <version>, <date>". The second one comes only from here: an admin presses Run in Admin -> Snippets, the
example's own request goes to the provider set in Admin -> Jev API, and the reply is stored. A record counts only while
the example's request is unchanged (hash). Stored in app_settings: "snippet_runs" {id: record}, "newest_jev" {id, at}.
"""
import hashlib
import json
import re
import time

import anvil.http
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Jev
from .kb_data import KB

EXAMPLES = {e["id"]: e for e in KB["RUNS"] + KB["EXAMPLES"]}
MODELS_URL = "https://openrouter.ai/api/v1/models?output_modalities=decisions"
VERSION_RE = re.compile(r"^typesafe/jev-(\d+)\.(\d+)$")


def _hash(req):
    return hashlib.sha256(json.dumps(req, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]


def _runs():
    """Records whose example still exists with the same request."""
    saved = C.get_setting("snippet_runs", {}) or {}
    return {k: v for k, v in saved.items() if k in EXAMPLES and v.get("hash") == _hash(EXAMPLES[k]["req"])}


def newest():
    """The newest version known: the one written in the guide, or a newer one an admin's look-up found."""
    known, found = KB["newest"], C.get_setting("newest_jev", None) or {}
    return dict(found) if tuple(found.get("v") or (0, 0)) > tuple(known["v"]) else dict(known, at=KB["checked"])


@anvil.server.callable
def snippet_status():
    """For the labels on every code block: {runs: {id: {model, at, own}}, newest: {...}}. Public, no personal data."""
    return {"runs": {k: {"model": v["model"], "at": v["at"], "own": v["own"]} for k, v in _runs().items()}, "newest": newest()}


@anvil.server.callable
def snippet_reply(example_id):
    """The recorded reply of one example (shown on #run/<id> while its code is unchanged), or None."""
    r = _runs().get(example_id if isinstance(example_id, str) else "")
    return {"model": r["model"], "at": r["at"], "own": r["own"], "ms": r["ms"], "reply": r["reply"]} if r else None


@tables.in_transaction
def _record(example_id, record):
    saved = dict(C.get_setting("snippet_runs", {}) or {})
    if record is None:
        saved.pop(example_id, None)
    else:
        saved[example_id] = record
    C.set_setting("snippet_runs", saved)


# ------------------------------------------------------------------------------------------- admin
@anvil.server.callable(require_user=True)
def admin_snippets():
    C.require_admin()
    runs, s = _runs(), Jev.settings()
    return {"items": [{"id": k, "title": e["title"], "run": ({x: runs[k][x] for x in ("model", "at", "ms", "cost", "own")} if k in runs else None)}
                      for k, e in EXAMPLES.items()],
            "ready": Jev._ready(s), "where": Jev._endpoint(s) if Jev._ready(s) else "", "newest": newest()}


@anvil.server.callable(require_user=True)
def admin_run_snippet(example_id):
    """Send this example's own request for real, and keep the reply if every question was answered."""
    me = C.require_admin()
    e = EXAMPLES.get(example_id if isinstance(example_id, str) else "")
    if e is None:
        return C.fail("That example no longer exists.")
    s = Jev.settings()
    if not Jev._ready(s):
        return C.fail("Nothing to run on yet: save a key or your own server's address in the Jev API tab first.")
    t0 = time.time()
    try:
        reply = Jev._clean_reply(Jev._post(s, e["req"]["state"], e["req"]["questions"]))
        error = None if reply else "Unexpected reply from the decisions server."
    except Exception as x:  # anvil.http.HttpError and network errors
        reply, error = None, Jev._error_text(x, s["provider"])
    ms = int((time.time() - t0) * 1000)
    usage = (reply or {}).get("usage") or {}
    app_tables.jev_runs.add_row(user=me, created=C.now(), questions=len(e["req"]["questions"]), ms=ms, ok=reply is not None,
                                input_tokens=usage.get("input_tokens") or 0, cost=usage.get("cost") or 0, error=error)
    if reply is None:
        return C.fail(error)
    unanswered = [n for n, q in e["req"]["questions"].items() if (reply["answers"].get(n) or {}).get(q["type"]) is None]
    if unanswered:
        return C.fail("The reply came, but without an answer to: %s. Not recorded." % ", ".join(unanswered))
    _record(example_id, {"hash": _hash(e["req"]), "model": str(reply["model"] or Jev._model(s) or "model not named")[:80], "at": C.now().date().isoformat(),
                         "ms": ms, "cost": usage.get("cost") or 0, "own": s["provider"] == "selfhosted", "reply": reply})
    return C.ok(model=reply["model"], ms=ms)


@anvil.server.callable(require_user=True)
def admin_forget_snippet(example_id):
    C.require_admin()
    _record(str(example_id), None)
    return C.ok()


@anvil.server.callable(require_user=True)
def admin_check_versions():
    """Read OpenRouter's public models list (no key, nothing about anyone is sent) for a newer Jev."""
    C.require_admin()
    try:
        data: dict = anvil.http.request(MODELS_URL, json=True, timeout=20)  # type: ignore
        found = [(int(m.group(1)), int(m.group(2))) for x in data["data"] for m in [VERSION_RE.match(str(x.get("id")))] if m]
    except Exception:
        return C.fail("OpenRouter's models list didn't answer. Try again later.")
    if not found:
        return C.fail("No Jev version is in OpenRouter's list any more. Check by hand.")
    v = max(found)
    C.set_setting("newest_jev", {"id": "typesafe/jev-%d.%d" % v, "name": "Jev %d.%d" % v, "v": list(v), "at": C.now().date().isoformat()})
    return C.ok(newest=newest(), is_new=v > tuple(KB["newest"]["v"]))
