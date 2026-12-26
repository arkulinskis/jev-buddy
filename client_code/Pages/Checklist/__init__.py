from anvil import *
from anvil.js import window

from ._anvil_designer import ChecklistTemplate
from ... import jb, state


class Checklist(ChecklistTemplate):
    """#checklist: the production checklist (JB.KB.CHECKLIST: limits, logs, fallbacks, tests). Ticks live in this
    browser (store 'checklist'); "Copy as a task list" gives Markdown for an issue or a pull request."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        saved = jb.store_get("checklist", [])
        self.done = [str(x) for x in saved] if isinstance(saved, list) else []
        self.groups.add_event_handler("x-tick", self._tick)
        self._draw()

    def _draw(self):
        self.data = [{"group": g["group"], "items": [dict(i, on=i["id"] in self.done) for i in g["items"]]} for g in jb.kb("CHECKLIST")]
        self.groups.items = self.data
        self._count()

    def _count(self):
        every = [i["id"] for g in jb.kb("CHECKLIST") for i in g["items"]]
        n = len([i for i in every if i in self.done])
        self.dom_nodes["count"].textContent = "%d of %d" % (n, len(every))
        self.dom_nodes["left"].textContent = "Everything is ticked. Try the off switch once before launch." if n == len(every) else "done"

    def _tick(self, id, on, **event_args):
        self.done = [x for x in self.done if x != id] + ([id] if on else [])
        jb.store_set("checklist", self.done)
        self._count()

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        out = ["# Jev in production"]
        for g in jb.kb("CHECKLIST"):
            out.append("\n## " + g["group"])
            out += ["- [%s] %s: %s" % ("x" if i["id"] in self.done else " ", i["t"], i["why"]) for i in g["items"]]
        window.JB.copy("\n".join(out) + "\n")

    @handle("reset_button", "click")
    def reset_button_click(self, **event_args):
        before = list(self.done)
        if not before:
            return
        self.done = []
        jb.store_set("checklist", [])
        self._draw()
        state.toast("All ticks cleared.")
