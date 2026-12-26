"""Sort one support message: act when the model is sure, ask a person when it isn't."""
import sys

from budget import Budget, BudgetReached
from jev import JevError, ask

QUESTIONS = {
    "team": {
        "type": "choice",
        "instructions": "Which team should handle this customer message?",
        "criteria": {
            "billing": "Charges, invoices, refunds, plan prices",
            "tech": "Bugs, crashes, login and password problems",
            "other": "None of the above, or not enough information",
        },
    },
    "wants_refund": {"type": "noul", "instructions": "Is the customer asking for money back?"},
}


def route(message, budget=None):
    """Returns (queue, why). Every problem ends at a person, never at a guess."""
    try:
        answers, _ = ask(message, QUESTIONS, budget=budget)
    except BudgetReached as e:
        return "human", f"budget: {e}"
    except JevError as e:
        return "human", f"error {e}"
    team = answers["team"]
    if team is None or team["choice"] == "other" or (team.get("confidence") or 0) < 0.7:
        return "human", "not sure enough"
    return team["choice"], f"confidence {team['confidence']:.2f}"


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) or "Hi, I was charged twice last week. Can I get one of those payments back?"
    queue, why = route(text, Budget(daily_usd=1.00))
    print(f"{queue}  ({why})")
