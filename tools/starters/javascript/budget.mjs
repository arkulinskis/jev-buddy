// A daily spending cap that also holds when many requests run at the same time.
// Before each request the worst case is reserved; afterwards it is replaced by the real cost. The numbers live in one
// SQLite file (built into Node.js 22.13+), so several processes on this computer share the same cap.
//
// What it can't stop: another program using the same key, a second computer with its own file, or a price rise you
// haven't put in PRICE. Set a limit on the API key at your provider as well.
import { DatabaseSync } from "node:sqlite";

const PRICE = Number(process.env.JEV_PRICE_PER_M ?? 0.042); // US dollars per million input tokens
const ALARMS = [0.5, 0.8, 1];
const today = () => new Date().toISOString().slice(0, 10); // UTC day

export class BudgetReached extends Error {}

export class Budget {
  constructor(dailyUsd, path = "jev_budget.sqlite3", alarm = console.warn) {
    this.cap = dailyUsd;
    this.alarm = alarm;
    this.db = new DatabaseSync(path);
    this.db.exec("PRAGMA busy_timeout = 30000");
    this.db.exec("CREATE TABLE IF NOT EXISTS spend (id INTEGER PRIMARY KEY, day TEXT, usd REAL, open INTEGER)");
    this.db.exec("CREATE TABLE IF NOT EXISTS alarms (day TEXT, level REAL, PRIMARY KEY (day, level))");
  }

  used(settledOnly = false) {
    const only = settledOnly ? " AND open = 0" : "";
    return this.db.prepare(`SELECT COALESCE(SUM(usd), 0) AS n FROM spend WHERE day = ?${only}`).get(today()).n;
  }

  /** Hold the worst case: a token is at least one byte, plus room for what the provider adds. */
  reserve(bodyBytes) {
    const worst = ((bodyBytes + 1000) * PRICE) / 1e6;
    this.db.exec("BEGIN IMMEDIATE"); // one writer at a time: check and hold in one step
    let used, id;
    try {
      used = this.used();
      if (used + worst <= this.cap) {
        id = this.db.prepare("INSERT INTO spend (day, usd, open) VALUES (?, ?, 1)").run(today(), worst).lastInsertRowid;
      }
    } finally {
      this.db.exec("COMMIT");
    }
    if (id === undefined) {
      this.#ring(1, used);
      throw new BudgetReached(`$${used.toFixed(4)} of $${this.cap.toFixed(2)} is used or on hold today`);
    }
    return id;
  }

  /** Replace the hold by the real cost. No cost given (a timeout, a 5xx): keep the worst case. */
  settle(id, usd) {
    if (usd == null) this.db.prepare("UPDATE spend SET open = 0 WHERE id = ?").run(id);
    else this.db.prepare("UPDATE spend SET usd = ?, open = 0 WHERE id = ?").run(Number(usd), id);
    const used = this.used(true);
    for (const level of ALARMS) if (used >= this.cap * level) this.#ring(level, used);
  }

  #ring(level, used) { // each level rings once a day, even with many processes
    if (this.db.prepare("INSERT OR IGNORE INTO alarms VALUES (?, ?)").run(today(), level).changes) {
      this.alarm(`Jev budget: ${level * 100}% of $${this.cap.toFixed(2)} reached today ($${used.toFixed(4)} used)`);
    }
  }
}
