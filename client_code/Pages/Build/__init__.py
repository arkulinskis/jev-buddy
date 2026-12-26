from anvil import *

from ._anvil_designer import BuildTemplate
from ... import jb


class Build(BuildTemplate):
    """#build: the index of everything for building with Jev, in the order people need it."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)

        def row(go, title, sub):
            return {"go": go, "title": title, "sub": sub}

        self.before.items = [
            row("fit", "Should I use Jev?", "Five questions. The answer can be yes, no, or a simple rule."),
            row("run", "Try the code", "Change it and run it in the page. No key needed."),
            row("migrate", "Move from what you have", "From rules, a chat model, an older Jev, or to your own server.")]
        self.during.items = [
            row("starters", "Starter projects", "Python, JavaScript, FastAPI, Express, LangGraph and n8n, with errors handled."),
            row("errors", "Look up an error", "Paste the message, get the cause and the fix."),
            row("tools/budget", "Cap your spending", "Plan a daily limit and copy the code that keeps to it."),
            row("answers", "Common questions", "%d short answers with their sources." % len(jb.kb("ANSWERS")))]
        self.after.items = [
            row("checklist", "Production checklist", "Limits, logs, fallbacks and tests to tick off."),
            row("tools/thresholds", "Set your thresholds", "What to automate and what a person should see, from your own examples."),
            row("changes", "What changed", "New versions, and what breaks. Follow it by RSS.")]
        c = jb.important_change()
        self.notice.visible = c is not None
        if c:
            self.dom_nodes["notice_text"].textContent = c["title"]
