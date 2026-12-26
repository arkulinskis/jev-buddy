from anvil import *

from ._anvil_designer import FitQuestionTemplate


class FitQuestion(FitQuestionTemplate):
    """#fit: one question with its options. item = {n, id, q, hint, options: [(key, label)], on}; passes x-pick upwards."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        self.dom_nodes["n"].textContent = str(it["n"])
        self.dom_nodes["q"].textContent = it["q"]
        self.dom_nodes["hint"].textContent = it["hint"]
        self.dom_nodes["group"].setAttribute("aria-label", it["q"])
        self.options.add_event_handler("x-pick", self._pick)
        self.options.items = [{"key": k, "text": t, "on": it.get("on") == k, "id": it["id"]} for k, t in it["options"]]

    def _pick(self, key, id, **event_args):
        if self.parent is not None:
            self.parent.raise_event("x-pick", key=key, id=id)
