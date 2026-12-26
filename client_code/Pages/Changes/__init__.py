import json

from anvil import *
from anvil.js import window

from ._anvil_designer import ChangesTemplate
from ... import jb, router, state


class Changes(ChangesTemplate):
    """#changes[/<id>]: the changelog (JB.KB.CHANGES), what matters first, with a filter for the version you run and the
    feeds (server_code/AnswerPages.py). #changes/checks: when every page and example was checked, and run."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        checks = bool(args) and args[0] == "checks"
        self.log_part.visible, self.checks_part.visible = not checks, checks
        self.tab_log.classes["on"], self.tab_checks.classes["on"] = not checks, checks
        self.target = args[0] if args and not checks else None
        if checks:
            router.title("When each page was checked")
            self._checks()
            return
        seen = jb.store_get("changes_seen", None)
        self.seen = seen if isinstance(seen, list) else None
        jb.mark_changes()
        self.all = self.target is not None and not any(c["id"] == self.target and c["matters"] for c in jb.kb("CHANGES"))
        self.version_box.items = [("Choose your version", "")] + [(v["name"], v["id"]) for v in jb.kb("VERSIONS")]
        self.version_box.selected_value = jb.store_get("version", "") or ""
        state.set_control_attr(self.version_box, "aria-label", "The Jev version you run")
        base = "" if "yourupskill.com" in str(window.location.hostname) else "/_/api"
        self.dom_nodes["rss"].setAttribute("href", base + "/changes.xml")
        self.dom_nodes["jsonf"].setAttribute("href", base + "/changes.json")
        self._draw()

    def _draw(self):
        self.f_matter.classes["on"], self.f_all.classes["on"] = not self.all, self.all
        today = str(window.JB.today())
        mine = [v for v in jb.kb("VERSIONS") if v["id"] == self.version_box.selected_value]
        rows = [c for c in jb.kb("CHANGES") if self.all or c["matters"]]
        advice = ""
        if mine:
            v = mine[0]
            rows = [c for c in rows if c["date"] > v["date"]]
            newer = [x["name"] for x in jb.kb("VERSIONS") if x["date"] > v["date"]]
            advice = ("%s: %s " % (v["name"], v["note"])) + (
                "Newer: %s. Below is what changed since yours came out." % ", ".join(newer) if newer else "Below is what changed since it came out.")
        self.dom_nodes["advice"].textContent = advice
        self.dom_nodes["advice"].hidden = not advice
        self.rows.items = [dict(c, fresh=self.seen is not None and c["id"] not in self.seen, future=c["date"] > today) for c in rows]

    def matter_click(self, event):
        self.all = False
        self._draw()

    def all_click(self, event):
        self.all = True
        self._draw()

    @handle("version_box", "change")
    def version_box_change(self, **event_args):
        jb.store_set("version", self.version_box.selected_value or "")
        self._draw()

    def start(self):
        if self.target:
            node = window.document.getElementById("chg-" + self.target)
            if node:
                node.scrollIntoView()

    def _checks(self):
        rows = json.loads(str(window.JB.allChecks()))
        out = []
        for r in rows:
            i = r["info"]
            run = i.get("run")
            out.append(['<a href="#%s">%s</a>' % (r["go"], jb.esc(r["title"])),
                        jb.day(i["checked"]) + (' <b class="nx-old">May be out of date: %s</b>' % jb.esc(i["why"]) if i["old"] else ""),
                        "%s, %s%s" % (jb.esc(run["model"]), jb.day(run["at"]), " (older version)" if run["old"] else "") if run else "Not run by us yet"])
        self.checks.content = jb.table(["Page or example", "Checked against the docs", "Really run"], out)
