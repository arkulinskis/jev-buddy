from anvil import *

from ._anvil_designer import LinkRowTemplate


class LinkRow(LinkRowTemplate):
    """A plain link in a list. item = {text, href}; other sites open in a new tab."""

    def __init__(self, **properties):
        super().__init__(**properties)
        a, href = self.dom_nodes["link"], self.item["href"]
        a.textContent = self.item["text"]
        a.setAttribute("href", href)
        if href.startswith("http"):
            a.setAttribute("target", "_blank")
            a.setAttribute("rel", "noopener")
