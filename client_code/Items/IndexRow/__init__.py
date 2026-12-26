from anvil import *

from ._anvil_designer import IndexRowTemplate


class IndexRow(IndexRowTemplate):
    """One line of a ruled index (Build, Errors, Starters, Answers, What changed).
    item = {title, sub, go ("errors/402"), meta?, on?}; the whole row is a normal link."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        a = self.dom_nodes["link"]
        a.setAttribute("href", "#" + it["go"])
        self.dom_nodes["title"].textContent = it["title"]
        self.dom_nodes["sub"].textContent = it.get("sub") or ""
        self.dom_nodes["meta"].textContent = it.get("meta") or ""
        if it.get("on"):
            a.classList.add("on")
            a.setAttribute("aria-current", "true")
