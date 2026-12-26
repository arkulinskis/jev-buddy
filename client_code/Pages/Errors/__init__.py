from anvil import *

from ._anvil_designer import ErrorsTemplate
from ... import errmatch, jb, router, state

SAMPLES = [("429", "429 Client Error: Too Many Requests"), ("402", '{"error":{"code":402,"message":"Insufficient credits"}}'),
           ("KeyError", "KeyError: 'OPENROUTER_API_KEY'"), ("not a chat model", '{"error":{"code":400,"message":"typesafe/jev-1.16 is not a chat model"}}'),
           ("CORS", "Access to fetch has been blocked by CORS policy"), ("timed out", "requests.exceptions.ReadTimeout: Read timed out.")]


class Errors(ErrorsTemplate):
    """#errors: paste an error message, get the cause and the fix (client_code/errmatch.py over JB.KB.ERRORS).
    #errors/<id or status>: one known error, for links and search. The pasted text never leaves the browser."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.list = jb.kb("ERRORS")
        state.set_control_attr(self.box, "aria-label", "Error message")
        state.set_control_attr(self.box, "spellcheck", "false")
        state.set_control_attr(self.box, "data-no-keep", "1")  # session_guard never copies it anywhere
        self.samples.items = [{"key": t, "text": name, "on": False} for name, t in SAMPLES]
        self.samples.add_event_handler("x-pick", self._sample)
        self.all.items = [{"go": "errors/" + e["id"], "title": e["title"], "meta": " / ".join(e["codes"])} for e in self.list]
        self._show([])
        if args:
            one = [e for e in self.list if e["id"] == args[0]]
            if one:
                self._show([{"e": one[0], "why": []}])
                router.title(one[0]["title"])
            else:
                self.box.text = args[0]
                self._look()

    def _show(self, hits, searched=False):
        self.hits.items = hits
        n = self.dom_nodes["none"]
        n.hidden = bool(hits) or not searched
        n.innerHTML = ('Nothing here matches that. Is there a number from 400 to 599 in it? Try only that. If it is a new one, '
                       '<a href="https://prepsto.com/#f/ntbztc7" target="_blank" rel="noopener" data-prepsto-open>tell us</a> and we add it.')

    def _look(self):
        text = self.box.text or ""
        clean = errmatch.hide_keys(text)
        if clean != text:
            self.box.text = clean
            state.toast("That text had an API key in it. We hid it here; if you pasted it anywhere else, make a new key.", "error")
        self._show(errmatch.find(clean, self.list), searched=bool(clean.strip()))

    @handle("box", "change")
    def box_change(self, **event_args):
        self._look()

    def _sample(self, key, **event_args):
        self.box.text = key
        self._look()
