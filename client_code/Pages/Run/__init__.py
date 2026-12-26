from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import RunTemplate
from ... import jb, router, state

FAILS = [("normally", ""), ("401: key refused", "401"), ("402: no credits", "402"), ("429 twice, then an answer", "429"),
         ("500 twice, then an answer", "500"), ("529: overloaded", "529"), ("never (timeout)", "timeout")]


class Run(RunTemplate):
    """#run[/<id>]: code you can edit and run in the page, without a key. ids: JB.KB.RUNS, the 12 use cases, or "draft"
    (the playground's request as code). The code runs only in the browser (theme/assets/jb-lab.js: a sandboxed frame and
    worker without network); replies are recorded, simulated or our own check, and say so."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        runs, cases = jb.kb("RUNS"), jb.examples()
        self.pick.items = ([(r["title"], r["id"]) for r in runs] + [("Use case: " + e["title"], e["slug"]) for e in cases])
        ids = [v for _, v in jb.loose(self.pick.items)]
        self.id = args[0] if args and args[0] in ids + ["draft"] else "first-call"
        self.fail.items = FAILS
        state.set_control_attr(self.pick, "aria-label", "Example")
        state.set_control_attr(self.fail, "aria-label", "The server answers")
        self.stop_button.visible = False
        self._keys = anvil.js.report_exceptions(self._keydown)
        self.recorded = None
        self.ex: dict = {}
        if self.id == "draft":
            d = jb.store_get("pg_draft") or {}
            if d.get("questions"):
                req = {"state": d.get("state") or "", "questions": d["questions"]}
                self.ex = {"id": "draft", "title": "Your playground request", "blurb": "The request you built, as code.", "tryit": [],
                           "req": req, "code": str(window.JB.lab.codeFor(jb.to_js(req)))}
                self.pick.items = [("Your playground request", "draft")] + list(self.pick.items)
            else:
                self.id = "first-call"
        if self.id != "draft":
            self.ex = jb.to_py(window.JB.lab.get(self.id))
            r = state.call_quiet("snippet_reply", self.id)
            self.recorded = r if isinstance(r, dict) else None
        self.pick.selected_value = self.id
        self.fail.selected_value = self.ex.get("fail") or ""
        d = jb.loose(self.dom_nodes)
        router.title(self.ex["title"])
        d["title"].textContent = self.ex["title"]
        d["blurb"].textContent = self.ex.get("blurb") or ""
        d["tryit"].innerHTML = "".join("<li>%s</li>" % jb.esc(t) for t in self.ex["tryit"])
        self.try_part.visible = bool(self.ex["tryit"])
        saved = jb.store_get("run_" + self.id) if self.id != "draft" else None
        self.ed = window.JB.lab.editor(d["editor"], saved or self.ex["code"], anvil.js.report_exceptions(self._typed))
        self.reset_button.visible = bool(saved)

    def _typed(self, text):
        changed = str(text) != self.ex["code"]
        self.reset_button.visible = changed
        if self.id != "draft":
            jb.store_set("run_" + self.id, str(text) if changed else None)

    @handle("pick", "change")
    def pick_change(self, **event_args):
        router.go("run", self.pick.selected_value)

    @handle("reset_button", "click")
    def reset_button_click(self, **event_args):
        self.ed.set(self.ex["code"])
        self._typed(self.ex["code"])
        self.fail.selected_value = self.ex.get("fail") or ""

    @handle("run_button", "click")
    def run_button_click(self, **event_args):
        self.run_button.enabled = False
        self.stop_button.visible = True
        self.idle.visible = False
        self.out.content = '<p class="nx-running">Running…</p>'
        # Anvil waits for the promise here; other clicks (Stop) keep working meanwhile
        self._done(window.JB.lab.run(self.ed.get(), jb.to_js({"example": self.ex, "recorded": self.recorded, "fail": self.fail.selected_value or ""})))

    def _done(self, result):
        self.run_button.enabled = True
        self.stop_button.visible = False
        self.out.content = str(window.JB.lab.report(result))
        box = self.dom_nodes["out_box"]
        if box.getBoundingClientRect().top > window.innerHeight * 0.75:  # phones: the result is below the code
            box.scrollIntoView(jb.to_js({"block": "start"}))

    @handle("stop_button", "click")
    def stop_button_click(self, **event_args):
        window.JB.lab.stop()

    def _keydown(self, event):
        if (getattr(event, "ctrlKey", False) or getattr(event, "metaKey", False)) and getattr(event, "key", None) == "Enter":
            event.preventDefault()
            if self.run_button.enabled:
                self.run_button_click()

    def start(self):
        window.document.addEventListener("keydown", self._keys)

    def leave(self):
        window.JB.lab.stop()
        window.document.removeEventListener("keydown", self._keys)
