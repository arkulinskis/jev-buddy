from anvil import *

from ._anvil_designer import ErrorHitTemplate
from ... import jb

RETRY = {"yes": "Try again, with a pause", "no": "Don't retry: fix it first", "wait": "Wait, then try again"}


class ErrorHit(ErrorHitTemplate):
    """#errors: one problem with its cause and fix. item = {e: an entry of JB.KB.ERRORS, why: [what matched]}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        e, why, d = self.item["e"], self.item.get("why") or [], self.dom_nodes
        d["code"].textContent = " / ".join(e["codes"]) or "Code"
        d["retry"].textContent = RETRY[e["retry"]]
        d["retry"].classList.add("r-" + e["retry"])
        d["title"].textContent = e["title"]
        d["why"].textContent = "Your message: " + ", ".join(why) + "." if why else ""
        d["why"].hidden = not why
        d["cause"].textContent = e["cause"]
        d["fix"].textContent = e["fix"]
        d["more"].setAttribute("href", "#" + e["go"])
        d["src"].innerHTML = jb.sources(e["src"])
