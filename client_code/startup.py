"""The app starts here (anvil.yaml: startup module). One server call to learn who is signed in (Anvil's loading
spinner shows meanwhile), the Privacy & Terms kit, then the page for the address in the browser bar."""
import json

import anvil.server
from anvil.js import window

from . import legal, router, state
from . import session_guard

session_guard.start()  # an expired server session reloads quietly instead of "Session expired, refresh now"

LEGAL_THEME = {"accent": "#E30613"}  # colours for the Privacy & Terms page (match --c-brand in app.css)

legal.setup(LEGAL_THEME)
window.JB_TOAST = state.toast  # the JavaScript engine (jb.js: "Copied to the clipboard") shows toasts through Python
state.set_me(anvil.server.call("get_me"))
if state.me():
    legal.refresh_soon()
from . import lifetime  # one-time unlock: free until the App Secret stripe_secret_key is set
lifetime.handle_return()
router.start()
_runs = state.call_quiet("snippet_status")  # when examples were really run; the labels under code fill in
if _runs:
    window.JB.setStatus(json.dumps(_runs))
