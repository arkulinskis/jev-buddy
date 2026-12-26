# Jev starter: Express

    npm install
    export OPENROUTER_API_KEY=...
    node server.mjs
    curl -s localhost:3000/triage -H "Content-Type: application/json" -d '{"message": "I was charged twice"}'

`server.mjs` is the web part. `jev.mjs`, `budget.mjs` and `route.mjs` are the same files as in the JavaScript starter.
Anyone who can reach `/triage` spends your budget: put your own sign-in in front of it.
