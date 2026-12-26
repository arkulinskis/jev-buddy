import json

from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import GateTemplate
from ... import calib, jb


class Gate(GateTemplate):
    """The decision gate (3D: theme/assets/jb-gate.js). Every block is one labelled decision at its confidence.
    load(rows, act, confirm)   rows = [(confidence, correct)], as calib.py makes them; more than 600 are sampled evenly
    lines(act, confirm)        move the gates
    start_sample()             the landing page: the simulator's own sample data with one line and the numbers
    All numbers come from calib.sim(), the same function the threshold simulator uses."""

    def __init__(self, **properties):
        self._controls, self.g, self.i, self.w = True, None, -1, -1
        self.blocks: list = []
        self.act, self.confirm = 0.8, 0.8
        super().__init__(**properties)
        self._set_controls()

    @property
    def controls(self):
        return self._controls

    @controls.setter
    def controls(self, value):
        self._controls = bool(value)
        if getattr(self, "blocks", None) is not None and hasattr(self, "panel"):
            self._set_controls()

    def _set_controls(self):
        self.panel.visible = self._controls
        self.key.visible = not self._controls

    def start_sample(self):
        self.rows = calib.synthetic()
        self.prep = calib.prefix(self.rows)
        saved = jb.store_get("thr", {}) or {}
        act = min(0.99, max(0.5, float(saved.get("auto") or 0.8)))
        r = self.dom_nodes["line"]
        r.value = str(act)
        r.addEventListener("input", anvil.js.report_exceptions(self._slide))
        self.dom_nodes["note"].innerHTML = ('600 made-up decisions, the same ones as in the <a href="#tools/thresholds">threshold simulator</a>. '
                                            '<a href="#tools/thresholds/mine">Use your own examples</a>')
        self.load(self.rows, act, act)
        self._numbers()

    def _slide(self, event):
        v = float(self.dom_nodes["line"].value)
        saved = jb.store_get("thr", {}) or {}
        saved["auto"] = v
        jb.store_set("thr", saved)  # the simulator opens with the same line
        self.lines(v, v)
        self._numbers()

    def _numbers(self):
        s, d = calib.sim(self.prep, self.act, self.act), self.dom_nodes
        d["line_out"].textContent = "%.2f" % self.act
        d["n_auto"].textContent = str(s["auto"])
        d["n_human"].textContent = str(s["confirm"] + s["human"])
        d["n_wrong"].textContent = str(s["wrong"])

    def load(self, rows, act, confirm):
        self.blocks = calib.blocks(rows)
        self.act, self.confirm, self.i, self.w = act, min(confirm, act), -1, -1
        if self.g:
            self.g.dispose()
        d = self.dom_nodes
        self.g = window.JB.gate(d["stage"], json.dumps({"blocks": self.blocks, "act": calib.step(act), "confirm": calib.step(self.confirm)}))
        d["say"].textContent = ""
        if len(rows) > len(self.blocks):
            d["note"].textContent = "The picture shows %d of your %s rows, picked evenly. The numbers use all of them." % (len(self.blocks), jb.thousands(len(rows)))
        elif not self._controls:
            d["note"].textContent = ""
        self._label()

    def lines(self, act, confirm):
        self.act, self.confirm = act, min(confirm, act)
        if self.g:
            self.g.set(calib.step(act), calib.step(self.confirm))
        self._label()

    def _label(self):
        self.dom_nodes["stage"].setAttribute("aria-label", "%d decisions as blocks, placed by how sure the model was. The gate stands at %.2f." % (
            len(self.blocks), self.act))

    def _where(self, b):
        if b[0] >= calib.step(self.act):
            return "automatic. It was right." if b[1] else "automatic, and it was wrong. Nobody saw it."
        said = "someone confirms." if b[0] >= calib.step(self.confirm) else "a person decides."
        return said + (" The model was right." if b[1] else " Good: the model was wrong.")

    def _drop(self, i):
        b = self.blocks[i]
        if self.g:
            self.g.drop(i)
        self.dom_nodes["say"].textContent = "Decision %d, %.2f sure: %s" % (i + 1, b[0] / 100.0, self._where(b))

    def next_click(self, event):
        if self.blocks:
            self.i = (self.i + 1) % len(self.blocks)
            self._drop(self.i)

    def wrong_click(self, event):
        k = calib.step(self.act)
        wrong = [i for i, b in enumerate(self.blocks) if b[0] >= k and not b[1]]
        if not wrong:
            self.dom_nodes["say"].textContent = "No wrong ones get past this line."
            return
        later = [i for i in wrong if i > self.w]
        self.w = (later or wrong)[0]
        self._drop(self.w)
