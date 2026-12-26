from anvil import *

from ._anvil_designer import MigrateTemplate
from ... import convert, jb, router, state

TABS = ["chat", "rules", "version", "own"]
PROMPT = """You are a support agent. Read the ticket and answer in JSON, no other text.
Classify the ticket as billing, technical or sales.
Is the customer asking for a refund?
Rate how angry the customer is from 1 to 5.
Write a one-sentence summary."""
SCHEMA = """{
  "type": "object",
  "properties": {
    "team": {"type": "string", "enum": ["billing", "technical", "sales"], "description": "Which team should answer"},
    "is_refund": {"type": "boolean", "description": "The customer wants money back"},
    "anger": {"type": "integer", "minimum": 1, "maximum": 5},
    "summary": {"type": "string"}
  }
}"""
RULES = '''def decide(message):
    # 1. Exact rules first. They are free and always the same.
    if message.amount > 500:
        return "person", "over the limit"
    if message.sender in BLOCKED:
        return "spam", "blocked sender"

    # 2. The model only sees what no rule could decide.
    if not USE_MODEL:                       # the off switch
        return old_keyword_rules(message), "keywords"
    try:
        answers, _ = ask(message.text, QUESTIONS)   # jev.py from the starter
    except JevError:
        return "person", "no answer"

    # 3. Sure enough to act, or a person.
    team = answers["team"]                  # None when the question was refused
    if team and team["confidence"] >= ACT_ABOVE:
        return team["choice"], "model"
    return "person", "not sure"'''
OWN = '''# .env, before
OPENROUTER_API_KEY=...

# .env, after
DECISIONS_URL=http://127.0.0.1:8000/v1/systemone
DECISIONS_API_KEY=the-key-you-gave-your-server'''


class Migrate(MigrateTemplate):
    """#migrate/chat|rules|version|own: step-by-step moves. The chat tab also turns a prompt or a JSON schema into
    questions (client_code/convert.py, in the browser) and opens them in the playground."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        on = args[0] if args and args[0] in TABS else "chat"
        for name, part, tab in (("chat", self.chat_part, self.tab_chat), ("rules", self.rules_part, self.tab_rules),
                                ("version", self.version_part, self.tab_version), ("own", self.own_part, self.tab_own)):
            part.visible = name == on
            tab.classes["on"] = name == on
        router.title({"chat": "From a chat model to Jev", "rules": "From rules to Jev", "version": "From an older Jev version", "own": "To your own server"}[on])
        self.res: dict = {}
        self.conv_out.visible = False
        if on == "chat":
            state.set_control_attr(self.prompt_box, "aria-label", "Your prompt or JSON schema")
            state.set_control_attr(self.prompt_box, "spellcheck", "false")
            state.set_control_attr(self.prompt_box, "data-no-keep", "1")
            self.prompt_box.text = PROMPT
            self._convert()
        elif on == "rules":
            self.rules_code.content = jb.code({"lang": "python", "label": "The shape of it (a sketch: the names are yours)", "code": RULES})
        elif on == "version":
            self.dom_nodes["version_src"].innerHTML = jb.sources(["changelog", "models", "requesty"])
        else:
            self.own_code.content = jb.code({"lang": "bash", "label": ".env", "code": OWN})

    def _convert(self):
        r = self.res = convert.convert(self.prompt_box.text or "")
        d, qs = self.dom_nodes, r["questions"]
        self.conv_out.visible = True
        self.open_button.visible = bool(qs)
        d["conv_title"].textContent = (state.plural(len(qs), "question") + " found") if qs else "No questions found"
        kinds = {"choice": "Pick one", "noul": "Yes or no", "score": "Grade"}

        def line(name, q):
            c = q.get("criteria") or {}
            sub = " / ".join(c) if q["type"] == "choice" else ("%d levels to describe" % len(c) if q["type"] == "score" else "Describe yes and no")
            return "<li><b>%s</b><span>%s</span><code>%s</code><small>%s</small></li>" % (jb.esc(q["instructions"]), kinds[q["type"]], jb.esc(name), jb.esc(sub))
        d["found"].innerHTML = "".join(line(k, q) for k, q in qs.items()) or "<li>Try a line such as \"Classify it as a, b or c\" or \"Is it urgent?\".</li>"
        d["left"].innerHTML = "".join("<li><b>%s</b> %s</li>" % (jb.esc(a), jb.esc(b)) for a, b in r["left"])
        d["left_box"].hidden = not r["left"]
        d["notes"].innerHTML = "".join("<li>%s</li>" % jb.esc(x) for x in r["notes"])

    @handle("convert_button", "click")
    def convert_button_click(self, **event_args):
        self._convert()

    @handle("sample_prompt", "click")
    def sample_prompt_click(self, **event_args):
        self.prompt_box.text = PROMPT
        self._convert()

    @handle("sample_schema", "click")
    def sample_schema_click(self, **event_args):
        self.prompt_box.text = SCHEMA
        self._convert()

    @handle("open_button", "click")
    def open_button_click(self, **event_args):
        old = jb.store_get("pg_draft")
        if old and old.get("questions"):
            jb.store_set("pg_prev", old)
        jb.store_set("pg_draft", {"state": "", "questions": dict(list(self.res["questions"].items())[:12]), "meta": {"title": "From my prompt"}})
        router.go("playground")
