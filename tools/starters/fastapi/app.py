"""POST /triage {"message": "..."} -> {"queue": "billing", "why": "..."}. Run: uvicorn app:app"""
import os

from fastapi import FastAPI
from pydantic import BaseModel, Field

from budget import Budget
from main import route

app = FastAPI()
budget = Budget(daily_usd=float(os.environ.get("JEV_DAILY_USD", "1.00")))


class Ticket(BaseModel):
    message: str = Field(min_length=1, max_length=8000)       # a hard size limit is also a cost limit


@app.post("/triage")
def triage(ticket: Ticket):                                   # plain def: FastAPI runs it in a worker thread
    queue, why = route(ticket.message, budget)
    return {"queue": queue, "why": why if queue != "human" else "a person decides"}


@app.get("/health")
def health():
    return {"ok": True, "spent_today_usd": round(budget.used(), 6), "cap_usd": budget.cap}
