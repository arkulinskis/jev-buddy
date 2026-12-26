from anvil import *

from ._anvil_designer import CheckGroupTemplate


class CheckGroup(CheckGroupTemplate):
    """#checklist: one of the four groups. item = {group, items: [{id, t, why, help, same?, on}]}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.dom_nodes["name"].textContent = self.item["group"]
        self.rows.add_event_handler("x-tick", self._tick)
        self.rows.items = self.item["items"]
        self._count()

    def _count(self):
        its = self.item["items"]
        self.dom_nodes["count"].textContent = "%d of %d" % (len([i for i in its if i["on"]]), len(its))

    def _tick(self, id, on, **event_args):
        self._count()
        if self.parent is not None:
            self.parent.raise_event("x-tick", id=id, on=on)
