// POST /triage {"message": "..."} -> {"queue": "billing", "why": "..."}. Run: node server.mjs
import express from "express";
import { Budget } from "./budget.mjs";
import { route } from "./route.mjs";

const app = express();
const budget = new Budget(Number(process.env.JEV_DAILY_USD ?? 1));
app.use(express.json({ limit: "32kb" })); // a hard size limit is also a cost limit

app.post("/triage", async (req, res) => {
  const message = req.body?.message;
  if (typeof message !== "string" || !message.trim() || message.length > 8000) {
    return res.status(400).json({ error: "Send a message of 1 to 8000 characters." });
  }
  const { queue, why } = await route(message, budget);
  if (queue === "human") console.warn("to a person:", why); // the reason stays in your log
  res.json({ queue, why: queue === "human" ? "a person decides" : why });
});

app.get("/health", (req, res) => res.json({ ok: true, spent_today_usd: budget.used(), cap_usd: budget.cap }));

const port = process.env.PORT ?? 3000;
app.listen(port, () => console.log(`http://localhost:${port}/triage`));
