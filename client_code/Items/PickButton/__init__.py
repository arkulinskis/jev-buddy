from anvil import *

from ._anvil_designer import PickButtonTemplate


class PickButton(PickButtonTemplate):
    """One choice out of several. item = {key, text, on, id?}; a click raises x-pick(key, id) on the panel around it."""

    def __init__(self, **properties):
        super().__init__(**properties)
        b = self.dom_nodes["b"]
        b.textContent = self.item["text"]
        b.setAttribute("aria-pressed", "true" if self.item.get("on") else "false")
        b.setAttribute("data-key", "%s:%s" % (self.item.get("id") or "", self.item["key"]))

    def pick(self, event):
        if self.parent is not None:
            self.parent.raise_event("x-pick", key=self.item["key"], id=self.item.get("id"))
