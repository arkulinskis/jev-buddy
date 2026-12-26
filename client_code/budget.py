"""Budget planner (#tools/budget): the maths. Pure Python, checked in tools/testing/test_client_logic.py.

    plan(day, tokens, cap, atonce, retries, price) -> what a normal day costs, when the cap stops you, what a stop can't catch
    The cap itself is code the reader copies: tools/starters/python/budget.py and javascript/budget.mjs.
"""


def plan(per_day, tokens, cap, at_once, runaway_per_s, price_per_m):
    call = tokens * price_per_m / 1e6
    day = per_day * call
    allowed = int(cap / call + 1e-9) if call > 0 else 0
    out = {"call": call, "day": day, "month": day * 30, "allowed": allowed,
           "used": day / cap if cap > 0 else 0.0,
           "alarms": [(p, cap * p / 100.0, int(allowed * p / 100.0)) for p in (50, 80, 100)],
           # A cap that only looks at the bill lets everything already running go through as well.
           "over": at_once * call,
           "runaway_day": runaway_per_s * 86400 * call,
           "runaway_stop_s": allowed / runaway_per_s if runaway_per_s > 0 else 0.0,
           "fits": cap >= day}
    out["suggest"] = round_up(day * 2) if day > 0 else 0.0
    return out


def round_up(x):
    """To 1, 2 or 5 times a power of ten: 0.63 -> 1, 13 -> 20."""
    step = 0.01
    while True:
        for m in (1, 2, 5):
            if step * m >= x - 1e-12:
                return round(step * m, 2)
        step *= 10


def duration(seconds):
    s = max(0.0, seconds)
    if s < 90:
        return "%d seconds" % max(1, int(s + 0.5))
    if s < 5400:
        return "%d minutes" % int(s / 60 + 0.5)
    if s < 172800:
        return "%d hours" % int(s / 3600 + 0.5)
    return "%d days" % int(s / 86400 + 0.5)
