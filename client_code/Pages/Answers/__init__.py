from anvil import *

from ._anvil_designer import AnswersTemplate
from ... import jb, router

SITE = "https://jevbuddy.yourupskill.com"


class Answers(AnswersTemplate):
    """#answers[/<slug>]: the common questions inside the app. The same text is a real page without JavaScript at
    /answers/<slug> (server_code/AnswerPages.py), which is the address to share and the one search engines read."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        every = jb.kb("ANSWERS")
        one = [a for a in every if args and a["slug"] == args[0]]
        self.list_part.visible, self.one_part.visible = not one, bool(one)
        d = self.dom_nodes
        if not one:
            html = ""
            for key, name in jb.kb("TOPICS"):
                html += "<section><h2>%s</h2><ul>%s</ul></section>" % (jb.esc(name), "".join(
                    '<li><a href="#answers/%s">%s</a></li>' % (a["slug"], jb.esc(a["q"])) for a in every if a["topic"] == key))
            d["topics"].innerHTML = html
            return
        a = one[0]
        router.title(a["q"])
        d["crumb"].setAttribute("href", "#answers")
        d["crumb"].textContent = "All questions"
        d["q"].textContent, d["short"].textContent = a["q"], a["short"]
        self.body.content = a["body"]
        self.see.items = [{"href": "#" + go, "text": t} for go, t in a["see"]]
        d["src"].innerHTML = jb.sources(a["src"])
        d["page"].textContent = SITE.replace("https://", "") + "/answers/" + a["slug"]
        d["page"].setAttribute("href", SITE + "/answers/" + a["slug"])
