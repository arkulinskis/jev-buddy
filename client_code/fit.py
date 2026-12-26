"""Should I use Jev? (#fit): five questions, one honest answer. Pure Python, the rules are all here.

    QUESTIONS                    [{id, q, hint, options: [(key, label)]}]
    decide(answers) -> {kind, title, text, why: [..], next: [(route, label)]}   answers = {question id: option key}
    pack(answers) / unpack(text) the share address: #fit/<five letters>

kind: "yes", "rule" (a simple rule is enough), "no". An open-source model and "with a person" are flavours of yes.
"""

QUESTIONS = [
    {"id": "out", "q": "What do you need back?", "hint": "Jev never writes a sentence.",
     "options": [("pick", "One option from a list I know"), ("yesno", "Yes or no"), ("grade", "A grade on a scale"),
                 ("value", "A value copied from the text, such as a date"), ("text", "Written text, a plan or an explanation")]},
    {"id": "rule", "q": "Could you write the rule down in a few lines?", "hint": "Such as: total over 500, or the subject contains \"invoice\".",
     "options": [("yes", "Yes, and it would rarely be wrong"), ("some", "For some cases, the rest needs reading"), ("no", "No, somebody has to read it")]},
    {"id": "many", "q": "How many decisions a day?", "hint": "A rough guess is fine.",
     "options": [("few", "Under 20"), ("mid", "20 to 1,000"), ("lots", "More than 1,000")]},
    {"id": "wrong", "q": "What happens when one is wrong?", "hint": "Every model is wrong sometimes, also when it says 0.95.",
     "options": [("small", "Nothing much, we fix it later"), ("cost", "It costs money or annoys a customer"),
                 ("harm", "Someone can be harmed, or lose a right")]},
    {"id": "where", "q": "Where may the text go?", "hint": "Think of names, health and contracts.",
     "options": [("out", "To an outside provider"), ("own", "Only to our own machines")]},
]
KINDS = {"yes": "Yes", "rule": "A simple rule is enough", "no": "No"}


def complete(a):
    return all(any(a.get(q["id"]) == k for k, _ in q["options"]) for q in QUESTIONS)


def pack(a):
    out = ""
    for q in QUESTIONS:
        keys = [k for k, _ in q["options"]]
        out += "abcde"[keys.index(a[q["id"]])] if a.get(q["id"]) in keys else "-"
    return out


def unpack(text):
    a = {}
    if len(text or "") != len(QUESTIONS):
        return a
    for q, ch in zip(QUESTIONS, text):
        i = "abcde".find(ch)
        if 0 <= i < len(q["options"]):
            a[q["id"]] = q["options"][i][0]
    return a


def _result(kind, title, text, why, steps):
    return {"kind": kind, "title": title, "text": text, "why": why, "next": steps}


def decide(a):
    out, rule, many, wrong, where = [a[q["id"]] for q in QUESTIONS]
    if out == "text":
        return _result("no", "No: you need a model that writes",
                       "Jev only returns picks, probabilities and grades. Use a language model for the writing.",
                       ["You need written text back."],
                       [("learn/patterns/cascade", "Jev in front of a language model: skip the calls you don't need"),
                        ("learn/what-is-jev/vs-llm", "Jev and language models compared")])
    if rule == "yes":
        return _result("rule", "A simple rule is enough",
                       "A few lines of code are free, instant, the same every time, and easy to explain. Keep them until they are wrong too often.",
                       ["You can write the rule down, and it would rarely be wrong."]
                       + (["Your text stays on your machines, too."] if where == "own" else []),
                       [("migrate/rules", "Later: move only the hard cases to a model"),
                        ("learn/extraction/pair", "Pull values out with a pattern, then let a model pick")])
    if wrong == "harm":
        return _result("no", "No, not as the one who decides",
                       "When somebody can be harmed or lose a right, a person has to decide. A model may sort the pile or point at things to read first, if your legal rules allow it.",
                       ["A wrong answer can harm someone. No threshold removes that risk.",
                        "Decisions like these are often regulated. Ask someone who knows the law where you work."],
                       [("learn/confidence/risk", "What a confidence number can't promise"),
                        ("learn/production/privacy", "What happens to the text you send")])
    if many == "few":
        return _result("no", "Not yet: a person is quicker",
                       "Under 20 a day, building and testing it costs more time than it saves. Let a person decide, and write down each answer: that is your test set if the number grows.",
                       ["Fewer than 20 decisions a day."],
                       [("tools/thresholds/mine", "What to do with those answers later"), ("tools/cost", "What it would cost at your volume")])
    why = {"pick": "You need one option from a list: a choice question.", "yesno": "You need yes or no: a noul question.",
           "grade": "You need a grade: a score question.",
           "value": "Find the candidates with a pattern first, then let Jev pick the right one."}
    reasons = [why[out], "Somebody has to read the text, so a rule won't do." if rule == "no" else "Keep your rules for the easy cases, and send only the rest."]
    if wrong == "cost":
        reasons.append("Mistakes cost money, so start with a person checking everything under a high threshold.")
    steps = [("migrate/rules", "Keep the easy rules, move the rest")] if rule == "some" else []
    if out == "value":
        steps.append(("learn/extraction", "Copying values out of text"))
    if where == "own":
        return _result("yes", "Yes, with an open-source model on your own machine",
                       "The same kinds of question run on your own computer, so the text never leaves. Compare the models on your own examples first: they are not equal.",
                       reasons + ["Your text has to stay on your own machines."],
                       steps + [("opensource/laya", "Start with Laya"), ("migrate/own", "Point your code at your own server"),
                                ("tools/thresholds/mine", "Check it on your own examples")])
    title = "Yes, with a person for the unsure ones" if wrong == "cost" else "Yes, this fits Jev"
    if wrong == "cost":
        steps.append(("tools/thresholds", "Find the threshold that costs least"))
    return _result("yes", title,
                   "Try it on 200 examples you have already answered before you build anything around it.",
                   reasons + (["At that volume, set a daily spending cap on day one."] if many == "lots" else []),
                   steps + [("run/first-call", "Try the code here, no key needed"), ("starters", "Take a starter project")]
                   + ([("tools/budget", "Cap the spending")] if many == "lots" else []))
