"""A daily spending cap that also holds when many requests run at the same time.

Before each request the worst case is reserved; afterwards it is replaced by the real cost. The numbers live in one
SQLite file, so threads and separate processes on this computer share the same cap.

What it can't stop: another program using the same key, a second computer with its own file, or a price rise you
haven't put in PRICE. Set a limit on the API key at your provider as well.
"""
import datetime
import os
import sqlite3

PRICE = float(os.environ.get("JEV_PRICE_PER_M", "0.042"))     # US dollars per million input tokens
ALARMS = (0.5, 0.8, 1.0)


class BudgetReached(Exception):
    pass


class Budget:
    def __init__(self, daily_usd, path="jev_budget.sqlite3", alarm=print):
        self.cap, self.path, self.alarm = float(daily_usd), path, alarm
        with self._db() as db:
            db.execute("CREATE TABLE IF NOT EXISTS spend (id INTEGER PRIMARY KEY, day TEXT, usd REAL, open INTEGER)")
            db.execute("CREATE TABLE IF NOT EXISTS alarms (day TEXT, level REAL, PRIMARY KEY (day, level))")

    def _db(self):
        return _Locked(self.path)

    @staticmethod
    def _today():
        return datetime.datetime.now(datetime.timezone.utc).date().isoformat()

    def used(self):
        with self._db() as db:
            return db.execute("SELECT COALESCE(SUM(usd), 0) FROM spend WHERE day = ?", (self._today(),)).fetchone()[0]

    def reserve(self, body_bytes):
        """Hold the worst case: a token is at least one byte, plus room for what the provider adds."""
        worst, day = (body_bytes + 1000) * PRICE / 1e6, self._today()
        with self._db() as db:                                 # one writer at a time: check and hold in one step
            used = db.execute("SELECT COALESCE(SUM(usd), 0) FROM spend WHERE day = ?", (day,)).fetchone()[0]
            full = used + worst > self.cap
            ticket = None if full else db.execute("INSERT INTO spend (day, usd, open) VALUES (?, ?, 1)", (day, worst)).lastrowid
        if full:
            self._alarm(1.0, used)
            raise BudgetReached(f"${used:.4f} of ${self.cap:.2f} is used or on hold today")
        return ticket

    def settle(self, ticket, usd=None):
        """Replace the hold by the real cost. No cost given (a timeout, a 5xx): keep the worst case."""
        day = self._today()
        with self._db() as db:
            if usd is None:
                db.execute("UPDATE spend SET open = 0 WHERE id = ?", (ticket,))
            else:
                db.execute("UPDATE spend SET usd = ?, open = 0 WHERE id = ?", (float(usd), ticket))
            used = db.execute("SELECT COALESCE(SUM(usd), 0) FROM spend WHERE day = ? AND open = 0", (day,)).fetchone()[0]
        for level in ALARMS:
            if used >= self.cap * level:
                self._alarm(level, used)

    def _alarm(self, level, used):
        """Each level rings once a day, even with many processes."""
        with self._db() as db:
            first = db.execute("INSERT OR IGNORE INTO alarms VALUES (?, ?)", (self._today(), level)).rowcount
        if first:
            self.alarm(f"Jev budget: {level:.0%} of ${self.cap:.2f} reached today (${used:.4f} used)")


class _Locked:
    """One SQLite transaction that takes the write lock at the start, so a check and its write can't interleave."""

    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=30, isolation_level=None)

    def __enter__(self):
        self.db.execute("BEGIN IMMEDIATE")
        return self.db

    def __exit__(self, kind, *_):
        self.db.execute("ROLLBACK" if kind else "COMMIT")
        self.db.close()
