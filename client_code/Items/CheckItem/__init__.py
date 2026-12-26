from anvil import *

from ._anvil_designer import CheckItemTemplate


class CheckItem(CheckItemTemplate):
    """#checklist: one thing to tick off, why it matters, and where the help is. Raises x-tick(id, on)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, d = self.item, self.dom_nodes
        d["t"].textContent, d["why"].textContent = i["t"], i["why"]
        d["box"].checked = bool(i["on"])
        go, text = i["help"]
        out = go.startswith("http")
        d["help"].textContent = text + (" (AI Expert, from the same maker)" if i.get("same") else "")
        d["help"].setAttribute("href", go if out else "#" + go)
        if out:
            d["help"].setAttribute("target", "_blank")
            d["help"].setAttribute("rel", "noopener")

    def change(self, event):
        self.item["on"] = bool(self.dom_nodes["box"].checked)
        if self.parent is not None:
            self.parent.raise_event("x-tick", id=self.item["id"], on=self.item["on"])
