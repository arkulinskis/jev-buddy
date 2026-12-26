"""Prompt or JSON schema -> Jev questions (#migrate/chat). Pure Python, in the browser; no model is used.

    convert(text) -> {"questions": {name: question}, "left": [(what, why)], "notes": [..], "kind": "schema" | "prompt"}

It is a careful reader, not a clever one: it takes what it can recognise (enums, booleans, 1 to 5 grades, "a, b or c",
"yes or no") and lists everything else under "left", so nothing disappears in silence. The person finishes the wording.
"""
import json
import re

TEXT_WORDS = ("summary", "summarize", "summarise", "explain", "explanation", "reason", "reasoning", "write", "reply", "draft", "rewrite",
              "translate", "description", "message", "title", "comment", "notes")
STOP = ("the", "a", "an", "is", "are", "this", "that", "of", "to", "as", "it", "in", "or", "and", "one", "following", "either", "if", "whether")


def slug(text, fallback="question"):
    words = [w for w in re.split(r"[^a-z0-9]+", re.sub(r"([a-z])([A-Z])", r"\1_\2", text or "").lower()) if w]
    if re.match(r"^[A-Za-z][A-Za-z0-9_]*$", text or ""):
        keep = words  # already a name (is_urgent): keep all of it
    else:
        keep = [w for w in words if w not in STOP][:4] or words[:4]
    s = "_".join(keep)[:40].strip("_")
    if not s:
        return fallback
    return s if s[0].isalpha() else ("q_" + s)[:40]


def label(text):
    s = re.sub(r"[^A-Za-z0-9_ \-]+", "", text or "").strip()[:40].strip()
    return s


def sentence(text):
    s = " ".join((text or "").split()).strip(" -*\"'")
    return s[:1].upper() + s[1:] if s else ""


def _choice(instructions, options, descriptions=None):
    crit = {}
    for o in options:
        l = label(o)
        if l and l not in crit:
            crit[l] = (descriptions or {}).get(o) or None
    if not any(k.lower() in ("other", "none", "unclear", "unknown") for k in crit):
        crit["other"] = "None of the above"
    return {"type": "choice", "instructions": instructions, "criteria": crit}


def _noul(instructions):
    return {"type": "noul", "instructions": instructions, "criteria": {"true": "", "false": ""}}


def _put(out, name, q):
    base, i = name, 2
    while name in out["questions"]:
        name = "%s_%d" % (base[:37], i)
        i += 1
    out["questions"][name] = q


# ------------------------------------------------------------------ JSON schema (also a tool / function definition)
def _schema(data):
    """The properties of a JSON schema wherever it sits: bare, {"schema": ..}, a tool's "parameters" / "input_schema"."""
    if not isinstance(data, dict):
        return None
    if isinstance(data.get("properties"), dict):
        return data["properties"]
    for k in ("schema", "json_schema", "parameters", "input_schema", "function", "response_format"):
        found = _schema(data.get(k))
        if found:
            return found
    return None


def _field(out, name, f, path=""):
    if not isinstance(f, dict):
        return
    t = f.get("type")
    if isinstance(t, list):
        t = [x for x in t if x != "null"][0] if [x for x in t if x != "null"] else None
    desc = sentence(f.get("description") or "") or sentence((path + name).replace("_", " "))
    enum = [x for x in (f.get("enum") or []) if x is not None]
    if enum and all(isinstance(x, bool) for x in enum):
        t, enum = "boolean", []
    if enum:
        _put(out, slug(path + name), _choice(desc, [str(x) for x in enum]))
    elif t == "boolean":
        _put(out, slug(path + name), _noul(desc))
    elif t in ("integer", "number") and isinstance(f.get("minimum"), (int, float)) and isinstance(f.get("maximum"), (int, float)) \
            and 1 <= f["maximum"] - f["minimum"]:
        lo, hi = f["minimum"], f["maximum"]
        if t == "number" and lo == 0 and hi == 1:
            _put(out, slug(path + name), _noul(desc))
            out["notes"].append("%s was a number from 0 to 1. It is now a yes/no question: its probability is the number." % name)
        elif hi - lo <= 9:
            _put(out, slug(path + name), {"type": "score", "instructions": desc, "criteria": [""] * int(hi - lo + 1)})
            out["notes"].append("%s: describe each of the %d levels, lowest first. Jev answers with 0 for the first, so add %d if your code expects %d to %d." % (
                name, int(hi - lo + 1), lo, lo, hi) if lo else "%s: describe each of the %d levels, lowest first." % (name, int(hi + 1)))
        else:
            out["left"].append((name, "A scale of more than 10 steps. Use 3 to 5 levels you can describe."))
    elif t == "array" and isinstance(f.get("items"), dict) and f["items"].get("enum"):
        for x in f["items"]["enum"][:12]:
            _put(out, slug(name + "_" + "_".join(re.findall("[A-Za-z0-9]+", str(x)))), _noul("%s: does \"%s\" apply?" % (desc, x)))
        out["notes"].append("%s could hold several values, so it became one yes/no question per value." % name)
    elif t == "object" and isinstance(f.get("properties"), dict):
        for k, v in f["properties"].items():
            _field(out, k, v, name + "_")
    elif t in ("integer", "number"):
        out["left"].append((name, "A free number. Find the numbers with a pattern and let a choice question pick one."))
    else:
        low = name.lower() + " " + desc.lower()
        out["left"].append((name, "Written text. Jev can't write it: keep a language model for this field, or drop it."
                            if any(w in low for w in TEXT_WORDS) or t == "string" else "Not a pick, a yes/no or a grade."))


# ------------------------------------------------------------------ a written prompt
LIST_RE = re.compile(r"(?:one of|either|as|into|categories|category|labels?|options?|classes|between|from)(?: the)?(?: following)?(?: categories| labels| options| classes)?\s*:?\s+"
                     r"((?:[\"'`]?[A-Za-z0-9][A-Za-z0-9 _\-/]{0,38}[\"'`]?\s*,\s*)+(?:(?:or|and)\s+)?[\"'`]?[A-Za-z0-9][A-Za-z0-9 _\-/]{0,38}[\"'`]?|"
                     r"[\"'`]?[A-Za-z0-9][A-Za-z0-9_\-]{0,38}[\"'`]?\s+or\s+[\"'`]?[A-Za-z0-9][A-Za-z0-9_\-]{0,38}[\"'`]?)", re.I)
SCALE_RE = re.compile(r"(?:from |scale of |scale from |between )?(\d{1,2})\s*(?:-|to|and|–)\s*(\d{1,3})(?![\d%])", re.I)
SCALE_HINT = re.compile(r"\b(score|rate|rating|scale|grade|level|how)\b", re.I)
BOOL_RE = re.compile(r"\b(yes\s*(?:/|or)\s*no|true\s*(?:/|or)\s*false|whether|is it|does it|decide if|check if|determine if|tell me if|detect if)\b", re.I)
BULLET_RE = re.compile(r"^\s*(?:[-*•]|\d{1,2}[.)])\s+(.*)$")
OPTION_RE = re.compile(r"^[\"'`*]*([A-Za-z0-9][A-Za-z0-9 _\-/]{0,38}?)[\"'`*]*\s*(?:[:=]|\s-\s|\s–\s|\()\s*(.+?)\)?$")


def _split_list(text):
    parts = re.split(r"\s*,\s*(?:or\s+|and\s+)?|\s+or\s+", text.strip())
    return [p.strip(" \"'`.") for p in parts if p.strip(" \"'`.")]


def _prompt(out, text):
    lines = text.replace("\r", "").split("\n")
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line:
            continue
        # a heading line ("Classify the ticket:") followed by a bullet list of options
        if line.endswith(":") and not BULLET_RE.match(lines[i - 1]):
            opts, desc, j = [], {}, i
            while j < len(lines) and (BULLET_RE.match(lines[j]) or (not lines[j].strip() and j + 1 < len(lines) and BULLET_RE.match(lines[j + 1]))):
                b = BULLET_RE.match(lines[j])
                if b:
                    m = OPTION_RE.match(b.group(1).strip())
                    name = m.group(1).strip() if m else b.group(1).strip(" \"'`.")
                    opts.append(name)
                    if m:
                        desc[name] = sentence(m.group(2))
                j += 1
            short = [o for o in opts if len(o) <= 38 and len(o.split()) <= 4]
            if len(opts) >= 2 and len(short) == len(opts) and not any(BOOL_RE.search(o) or SCALE_HINT.search(o) for o in opts):
                _put(out, slug(line), _choice(sentence(line.rstrip(":")), opts, desc))
                i = j
                continue
        body = BULLET_RE.match(line)
        for s in re.split(r"(?<=[.;?!])\s+", body.group(1) if body else line):
            _sentence(out, s.strip())


def _sentence(out, s):
    if len(s) < 4:
        return
    low = s.lower()
    key = re.match(r"^[\"'`]?([A-Za-z][A-Za-z0-9_]{1,30})[\"'`]?\s*:\s*(.+)$", s)
    name_of = key.group(1) if key else None
    rest = key.group(2) if key else s
    said = sentence(rest.rstrip(".;:"))
    if BOOL_RE.search(rest) or (rest.rstrip().endswith("?") and re.match(r"^(is|are|does|do|has|have|can|should|will|was)\b", rest.lower())):
        q = re.sub(r"\s*[\(\[]?\b(yes|true)\s*(/|or)\s*(no|false)\b[\)\]]?[.,:]?\s*", " ", rest, flags=re.I)
        q = re.sub(r"^\s*(please\s+)?(and\s+)?(answer|say|return|respond|reply|output|decide|check|determine|detect|tell me)?\s*(with\s+)?(whether|if)\s+", "", q, flags=re.I)
        q = sentence(q.strip(" .:;")) or sentence((name_of or "").replace("_", " "))
        if q:
            _put(out, slug(name_of or q), _noul(q))
            return
    scale = SCALE_RE.search(rest)
    if scale and SCALE_HINT.search(low):
        lo, hi = int(scale.group(1)), int(scale.group(2))
        if 1 <= hi - lo <= 9:
            q = sentence(re.sub(r"\s*(on a )?(scale )?(of |from |between )?$", "", rest[:scale.start()].strip(" (,:")) or rest[scale.end():].strip(" ).,:"))
            _put(out, slug(name_of or q), {"type": "score", "instructions": q, "criteria": [""] * (hi - lo + 1)})
            out["notes"].append("%s: describe each of the %d levels, lowest first. The first level is answer 0." % (slug(name_of or q), hi - lo + 1))
            return
        out["left"].append((said[:90], "A scale of more than 10 steps. Use 3 to 5 levels you can describe."))
        return
    m = LIST_RE.search(rest)
    if m and not scale:
        opts = _split_list(m.group(1))
        if len(opts) >= 2 and all(len(o.split()) <= 4 for o in opts):
            q = sentence(rest[:m.start()].strip(" ,:")) or said
            _put(out, slug(name_of or q), _choice(q, opts))
            return
    if re.search(r"\b(json|markdown|format|valid|do not|don't|never|only output|no other text|double quotes)\b", low):
        out["left"].append((said[:90], "Not needed: Jev's reply already has a fixed shape."))
    elif any(re.search(r"\b%s" % w, low) for w in TEXT_WORDS):
        out["left"].append((said[:90], "Asks for written text. Keep a language model for this part, or drop it."))
    elif not re.match(r"^(you are|you're|act as|the following|here is|here's|below)", low) and len(s.split()) > 3:
        out["left"].append((said[:90], "No question found here. If it matters, put it in an option's description."))
    elif len(s.split()) > 3:
        out["left"].append((said[:90], "Not needed: Jev has no role to play."))


def convert(text):
    out: dict = {"questions": {}, "left": [], "notes": [], "kind": "prompt"}
    raw = (text or "").strip()
    if raw[:1] == "{":
        try:
            data = json.loads(raw)
        except ValueError as e:
            data = None
            out["notes"].append("This looks like JSON but can't be read (%s), so it was read as a prompt." % str(e)[:80])
        props = _schema(data)
        if props:
            out["kind"] = "schema"
            for k, v in props.items():
                _field(out, k, v)
            return out
    _prompt(out, raw[:20000])
    return out
