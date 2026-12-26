"""One small client for a decision model: Jev through OpenRouter, or your own server.

Settings come from the environment, never from the code:
  OPENROUTER_API_KEY   your key (hosted Jev)
  DECISIONS_URL        optional: your own server, e.g. http://127.0.0.1:8000/v1/systemone
  DECISIONS_API_KEY    optional: the key you set on your own server
  DECISIONS_MODEL      optional: defaults to typesafe/jev-1.16 on OpenRouter
"""
import json
import os
import random
import time

import requests

HOSTED = "https://openrouter.ai/api/v1/decisions"
RETRY = {408, 429, 500, 502, 503, 504, 524, 529}


class JevError(Exception):
    """The call failed for good. .status is the HTTP code (0 = no reply); .hint says what to do."""

    def __init__(self, status, message, hint):
        super().__init__(f"{status or 'no reply'}: {message}. {hint}")
        self.status, self.hint = status, hint


HINTS = {
    400: "Fix the request: the message says which part.",
    401: "Check the API key.",
    402: "Add credits, or raise this key's limit.",
    403: "The key isn't allowed to do this, or a budget is used up.",
    404: "Check the address and the model name.",
    413: "Send less text.",
    422: "A question has the wrong shape: the message names the field.",
    429: "Too many requests: slow down.",
}


def _settings():
    url = os.environ.get("DECISIONS_URL") or HOSTED
    hosted = url.startswith("https://openrouter.ai/")
    key = os.environ.get("OPENROUTER_API_KEY" if hosted else "DECISIONS_API_KEY")
    if hosted and not key:
        raise JevError(401, "OPENROUTER_API_KEY is not set", "Set it in your environment, not in the code.")
    model = os.environ.get("DECISIONS_MODEL") or ("typesafe/jev-1.16" if hosted else None)
    return url, key, model


def _error(r):
    """(message, metadata) from an error reply that may not even be JSON."""
    try:
        body = r.json()
    except ValueError:
        return r.text[:200] or r.reason, {}
    err = body.get("error", body) if isinstance(body, dict) else body
    if isinstance(err, dict):
        return str(err.get("message") or err.get("detail") or err)[:300], err.get("metadata") or {}
    return str(err)[:300], {}


def _seconds(value):
    try:
        return max(0.0, float(value))
    except (TypeError, ValueError):
        return None


def ask(state, questions, *, model=None, tries=4, timeout=10, deadline=30, budget=None):
    """Returns (answers, reply). answers[name] is None when the model refused or skipped that question:
    treat None as "a person decides", never as a no."""
    url, key, default_model = _settings()
    body = {"state": state, "questions": questions}
    if model or default_model:
        body["model"] = model or default_model
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    size = len(json.dumps(body, ensure_ascii=False).encode())
    stop_at = time.monotonic() + deadline

    for attempt in range(1, tries + 1):
        left = stop_at - time.monotonic()
        ticket = budget.reserve(size) if budget else None      # raises BudgetReached before anything is sent
        status, message, wait = 0, "no reply", None
        try:
            r = requests.post(url, json=body, headers=headers, timeout=min(timeout, max(1, left)))
            status = r.status_code
        except requests.RequestException as e:                 # timeout, refused connection, broken reply
            message = type(e).__name__
            if budget:
                budget.settle(ticket)                          # it may have been billed: count the estimate
        else:
            if status == 200:
                try:
                    reply = r.json()
                    answers = reply["answers"]
                except (ValueError, KeyError, TypeError):
                    if budget:
                        budget.settle(ticket)
                    raise JevError(200, "the reply has no answers", "Is this address really a decisions endpoint?") from None
                if budget:
                    budget.settle(ticket, (reply.get("usage") or {}).get("cost"))
                return {n: _checked(answers.get(n), q["type"]) for n, q in questions.items()}, reply
            message, meta = _error(r)
            if budget:                                         # 4xx: refused before the model ran
                budget.settle(ticket, 0 if 400 <= status < 500 and status != 408 else None)
            wait = _seconds(r.headers.get("Retry-After"))
            busy = status == 402 and meta.get("limit_source") == "openrouter_in_flight_budget"
            if r.headers.get("X-Should-Retry") == "false" or not (status in RETRY or busy):
                raise JevError(status, message, HINTS.get(status, "Retrying won't help."))
        if wait is None:
            wait = 0.5 * 2 ** (attempt - 1)                    # 0.5 s, 1 s, 2 s
        wait += random.uniform(0, 0.25)                        # so many clients don't retry together
        if attempt == tries or time.monotonic() + wait >= stop_at:
            raise JevError(status, message, HINTS.get(status, "Tried several times. Send this one to a person."))
        time.sleep(wait)


def _checked(answer, kind):
    """The answer if it has the type we asked for, else None (a refusal, or nothing)."""
    if not isinstance(answer, dict) or answer.get("type") not in (kind, None) or answer.get(kind) is None:
        return None
    return answer
