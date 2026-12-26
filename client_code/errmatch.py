"""Error lookup (#errors): which known problem does a pasted error message look like? Pure Python, in the browser.

    find(text, errors) -> [{"e": error, "why": [what matched], "score": n}]   best first, at most 3; [] when nothing fits
    status(text)       -> "429" or None: the HTTP status inside the text
    hide_keys(text)    -> the text with anything that looks like an API key blacked out (before it is shown again)

errors = JB.KB.ERRORS (theme/assets/jb-kb.js): {id, codes, title, any: [phrases], retry, cause, fix, go, src}.
"""
import re

CODES = ("400", "401", "402", "403", "404", "408", "413", "415", "422", "429", "500", "502", "503", "504", "524", "529")
# In the order they are trusted: a line that names the status, a JSON "code", then a bare number near the word error.
STATUS_RES = [r'(?:status(?:[ _]?code)?|http(?:/[0-9.]+)?|http error|statuscode)["\']?\s*[:=]?\s*["\']?([45][0-9][0-9])',
              r'["\']?(?:code|status)["\']?\s*[:=]\s*["\']?([45][0-9][0-9])',
              r'(?:error|errors?:?)\s*["\'(:]*\s*([45][0-9][0-9])',
              r'^\s*([45][0-9][0-9])(?![0-9])',
              r'([45][0-9][0-9])\s*(?:error|client error|server error|bad request|unauthorized|payment|forbidden|not found|too many|unprocessable|internal|service|gateway)']
KEY_RE = re.compile(r"(sk-[A-Za-z0-9_\-]{4})[A-Za-z0-9_\-]{6,}")
BEARER_RE = re.compile(r"([Bb]earer\s+)([A-Za-z0-9_\-\.]{12,})")


def hide_keys(text):
    return BEARER_RE.sub(lambda m: m.group(1) + "(hidden)", KEY_RE.sub(lambda m: m.group(1) + "...(hidden)", text or ""))


def status(text):
    low = (text or "").lower()
    for pattern in STATUS_RES:
        for line in low.split("\n"):
            m = re.search(pattern, line)
            if m and m.group(1) in CODES:
                return m.group(1)
    return None


def find(text, errors):
    low = " ".join((text or "").lower().split())
    if not low:
        return []
    code = low if low in CODES else status(text)
    hits = []
    for e in errors:
        score, why = 0, []
        phrases = [p for p in e["any"] if p.lower() in low]
        if phrases:
            best = max(len(p) for p in phrases)
            score += 40 + min(best, 30) + 6 * (len(phrases) - 1)
            why = ['says "%s"' % p for p in phrases[:2]]
        if code and code in e["codes"]:
            score += 30 if len(e["codes"]) == 1 else 26
            why.insert(0, "status %s" % code)
        elif code and e["codes"] and phrases:
            score -= 35  # the words fit, but the status says it is something else
        if score > 20:
            hits.append((score, why, e))
    hits.reverse()  # the list goes from special to general: on a bare status number the general one comes first
    hits.sort(key=lambda h: -h[0])
    if not hits:
        return []
    top = hits[0][0]
    return [{"e": e, "why": why, "score": s} for s, why, e in hits if s >= top - 45][:3]
