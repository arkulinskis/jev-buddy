# Jev starter: Python

Sorts a support message with a decision model, and sends anything uncertain to a person.

    python -m venv .venv
    .venv/bin/pip install -r requirements.txt        (Windows: .venv\Scripts\pip)
    export OPENROUTER_API_KEY=...                    (PowerShell: $env:OPENROUTER_API_KEY="...")
    python main.py "I was charged twice last week"

- `jev.py`: the client. Retries what can clear by itself (429, 5xx, timeouts), stops at once on the rest.
- `budget.py`: a daily cap that holds under parallel requests.
- `main.py`: your questions and your routing. Change this one.
- `evaluate.py`: accuracy per threshold on your own labelled examples, or two versions side by side.

Your own open-source server instead of hosted Jev: set `DECISIONS_URL` to its `/v1/systemone` address.

From Jev Buddy (jevbuddy.yourupskill.com), an independent guide, not made by TypeSafe or OpenRouter.
