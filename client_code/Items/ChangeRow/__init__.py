from anvil import *
from anvil.js import window

from ._anvil_designer import ChangeRowTemplate
from ... import jb

KINDS = {"breaks": "Can break your code", "check": "Check this", "new": "New"}


class ChangeRow(ChangeRowTemplate):
    """#changes: one change with what to do about it. item = an entry of JB.KB.CHANGES + {fresh, future}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        c, d = self.item, self.dom_nodes
        d["root"].classList.add("k-" + c["kind"])
        d["root"].id = "chg-" + c["id"]
        d["date"].textContent = ("From " if c.get("future") else "") + str(window.JB.day(c["date"]))
        d["kind"].textContent = KINDS[c["kind"]]
        d["new"].hidden = not c.get("fresh")
        d["title"].textContent = c["title"]
        d["title"].setAttribute("href", "#changes/" + c["id"])
        d["what"].textContent = c["what"]
        d["act"].textContent = c["act"]
        d["src"].innerHTML = jb.sources(c["src"])
