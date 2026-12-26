import json

from anvil import *
from anvil.js import window

from ._anvil_designer import StartersTemplate
from ... import jb, router

LANGS = {"py": "python", "mjs": "js", "json": "json", "example": "bash", "txt": "bash", "md": "text", "csv": "text"}


class Starters(StartersTemplate):
    """#starters[/<id>]: copy-ready projects (tools/starters/*, bundled by tools/build_kb.py into jb-starters.js and the
    jev-starter-*.zip files), and the n8n steps."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.sets = jb.to_py(window.JB.STARTERS)
        ids = [s["id"] for s in self.sets] + ["n8n"]
        on = args[0] if args and args[0] in ids else "python"
        self.list.items = ([{"go": "starters/" + s["id"], "title": s["name"], "sub": s["blurb"], "on": s["id"] == on} for s in self.sets]
                           + [{"go": "starters/n8n", "title": "n8n", "sub": "Steps for a workflow without code.", "on": on == "n8n"}])
        d = self.dom_nodes
        self.files_part.visible = on != "n8n"
        self.n8n_part.visible = on == "n8n"
        if on == "n8n":
            router.title("Jev in n8n")
            d["name"].textContent = "n8n"
            d["blurb"].textContent = "Six steps from a message to a decision, without writing code."
            self.n8n_code.content = jb.code({"lang": "json", "label": "POST /v1/systemone", "code": json.dumps({
                "state": "{{ $json.message }}", "questions": {"is_refund": {
                    "type": "noul", "instructions": "Is the customer asking for a refund?",
                    "criteria": {"true": "They want money back.", "false": "They want something else."}}}}, indent=2)})
            d["n8n_src"].innerHTML = jb.sources(["n8n"])
            return
        s = [x for x in self.sets if x["id"] == on][0]
        router.title(s["name"] + " starter")
        d["name"].textContent = s["name"]
        d["blurb"].textContent = s["blurb"]
        d["zip"].setAttribute("href", "_/theme/jev-starter-%s.zip" % on)
        d["zip_note"].textContent = "%d files, no key inside" % len(s["files"])
        self.files.content = jb.code([{"label": f["name"], "lang": LANGS.get(f["name"].split(".")[-1], "text"), "code": f["code"],
                                       "stamp": {"at": jb.kb("CHECKS")["starter"]["at"]}} for f in s["files"]])
