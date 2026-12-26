"""A LangGraph router: the decision model picks the branch, low confidence goes to a person."""
import sys
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from main import route


class Ticket(TypedDict, total=False):
    message: str
    queue: str
    why: str
    reply: str


def decide(state: Ticket) -> Ticket:
    queue, why = route(state["message"])
    return {"queue": queue, "why": why}


def billing(state: Ticket) -> Ticket:
    return {"reply": "Billing has your message."}              # your billing agent or LLM goes here


def tech(state: Ticket) -> Ticket:
    return {"reply": "Our technicians have your message."}


def human(state: Ticket) -> Ticket:
    return {"reply": f"A person will read this ({state['why']})."}


builder = StateGraph(Ticket)
for node in (decide, billing, tech, human):
    builder.add_node(node.__name__, node)
builder.add_edge(START, "decide")
builder.add_conditional_edges("decide", lambda s: s["queue"], {"billing": "billing", "tech": "tech", "human": "human"})
for name in ("billing", "tech", "human"):
    builder.add_edge(name, END)
graph = builder.compile()

if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) or "I was charged twice last week"
    print(graph.invoke({"message": text}))
