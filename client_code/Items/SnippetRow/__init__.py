from anvil import *
from anvil.js import window

from ._anvil_designer import SnippetRowTemplate
from ... import jb, state


class SnippetRow(SnippetRowTemplate):
    """Admin -> Snippets: one example, when it was really run, and Run / Forget. item from admin_snippets + {ready}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        self.dom_nodes["title"].textContent = it["title"]
        self.dom_nodes["title"].setAttribute("href", "#run/" + it["id"])
        r = it.get("run")
        self.dom_nodes["info"].textContent = ("Run on %s, %s (%d ms, %s)" % (r["model"], window.JB.day(r["at"]), r["ms"], jb.money(r["cost"] or 0))
                                              if r else "Never run")
        self.run_button.enabled = bool(it["ready"])
        self.forget_button.visible = bool(r)
        state.set_control_attr(self.run_button, "aria-label", "Run " + it["title"])
        state.set_control_attr(self.forget_button, "aria-label", "Forget the run of " + it["title"])

    @handle("run_button", "click")
    def run_button_click(self, **event_args):
        r = state.call("admin_run_snippet", self.item["id"])
        if r:
            state.toast("It ran on %s in %d ms. The label is updated." % (r["model"] or "your server", r["ms"]), "ok")
            self.parent.raise_event("x-changed")

    @handle("forget_button", "click")
    def forget_button_click(self, **event_args):
        if state.call("admin_forget_snippet", self.item["id"]):
            self.parent.raise_event("x-changed")
