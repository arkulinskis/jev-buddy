from anvil import *
from anvil.js import window

from ._anvil_designer import FitTemplate
from ... import fit, jb, router, state


class Fit(FitTemplate):
    """#fit[/abcde]: "Should I use Jev?" in five questions (rules in client_code/fit.py). The answers are in the
    address, so a link opens the same result."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.a: dict = fit.unpack(args[0]) if args else {}
        self.questions.add_event_handler("x-pick", self._pick)
        self._draw()

    def _draw(self, focus=None):
        self.questions.items = [dict(q, n=i + 1, on=self.a.get(q["id"])) for i, q in enumerate(fit.QUESTIONS)]
        d = self.dom_nodes
        done = fit.complete(self.a)
        d["verdict"].className = "nx-verdict"
        self.after.visible = done
        d["why"].innerHTML = ""
        if not done:
            left = len(fit.QUESTIONS) - len(self.a)
            d["kind"].textContent = "%d of %d" % (len(self.a), len(fit.QUESTIONS))
            d["title"].textContent = "Your answer appears here"
            d["text"].textContent = "%s to go." % state.plural(left, "question")
        else:
            r = fit.decide(self.a)
            d["verdict"].classList.add("done")
            d["verdict"].classList.add("v-" + r["kind"])
            d["kind"].textContent = {"yes": "Yes", "no": "No", "rule": "Rule"}[r["kind"]]
            d["title"].textContent = r["title"]
            d["text"].textContent = r["text"]
            d["why"].innerHTML = "".join("<li>%s</li>" % jb.esc(w) for w in r["why"])
            self.next.items = [{"text": t, "href": "#" + go} for go, t in r["next"]]
        if focus:
            state.refocus(self.questions, focus)

    def _pick(self, key, id, **event_args):
        was = fit.complete(self.a)
        self.a[id] = key
        router.replace("fit", fit.pack(self.a))
        self._draw("%s:%s" % (id, key))
        if fit.complete(self.a) and not was:
            node = self.dom_nodes["verdict"]
            if node.getBoundingClientRect().top > window.innerHeight * 0.8:  # phones: the answer is below the questions
                node.scrollIntoView(jb.to_js({"block": "start"}))

    @handle("share_button", "click")
    def share_button_click(self, **event_args):
        window.JB.copy(str(window.location.href).split("#")[0] + "#fit/" + fit.pack(self.a))

    @handle("reset_button", "click")
    def reset_button_click(self, **event_args):
        self.a = {}
        router.replace("fit")
        self._draw()
        window.scrollTo(0, 0)
