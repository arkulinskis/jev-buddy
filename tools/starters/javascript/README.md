# Jev starter: JavaScript

Sorts a support message with a decision model, and sends anything uncertain to a person. No packages to install.

    export OPENROUTER_API_KEY=...            (PowerShell: $env:OPENROUTER_API_KEY="...")
    node main.mjs "I was charged twice last week"

- `jev.mjs`: the client. Retries what can clear by itself (429, 5xx, timeouts), stops at once on the rest.
- `budget.mjs`: a daily cap that holds under parallel requests (uses the SQLite built into Node.js 22.13+).
- `route.mjs`: your questions and your routing. Change this one.

Server only: a key in browser code can be read and spent by anyone.
Your own open-source server instead of hosted Jev: set `DECISIONS_URL` to its `/v1/systemone` address.

From Jev Buddy (jevbuddy.yourupskill.com), an independent guide, not made by TypeSafe or OpenRouter.
