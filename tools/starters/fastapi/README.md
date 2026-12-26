# Jev starter: FastAPI

    pip install -r requirements.txt
    export OPENROUTER_API_KEY=...
    uvicorn app:app
    curl -s localhost:8000/triage -H "Content-Type: application/json" -d '{"message": "I was charged twice"}'

`app.py` is the web part. `jev.py`, `budget.py` and `main.py` are the same files as in the plain Python starter.
Anyone who can reach `/triage` spends your budget: put your own sign-in in front of it.
Running your own model server too? It also likes port 8000, so start this one with `--port 8080`.
