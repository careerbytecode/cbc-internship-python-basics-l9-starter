"""The core of the spend check: what your shop usually spends on each kind of expense, learned from the quarter of
expenses in your Level 2 data (plain Python, so it runs on any free host). No web code here."""
import random

import money2_data as DD

from app.my_set import SET   # Day 1 writes app/my_set.py with your set number;      # your set number: the shop the check learns from
TITLE = "Spend check"
CATS = sorted(DD.CATS)
FIELDS = {"category": {"type": "choice", "choices": CATS}, "rupees": {"type": "int", "min": 1, "max": 100000}}
_M = {}            # what was learned, made once per run


def model():
    """Sort the amounts of each category once and keep the middle (median) and the 90th percentile."""
    if _M:
        return _M
    by = {c: [] for c in CATS}
    for e in DD.expenses(SET):
        by[e["cat"]].append(e["rupees"])
    for c, v in by.items():
        v.sort()
        _M[c] = {"n": len(v), "median": v[len(v) // 2], "p90": v[int(len(v) * 0.9)], "max": v[-1]}
    return _M


def predict(x):
    """x = category and rupees. Returns label, score (how far above the 90th percentile, 0 to 100) and the why."""
    m = model()[x["category"]]
    if x["rupees"] <= m["p90"]:
        label = "usual"
    elif x["rupees"] <= 2 * m["p90"]:
        label = "check it"
    else:
        label = "unusual"
    score = int(min(100, 100 * x["rupees"] / max(1, 2 * m["p90"])))
    why = [f"{x['category']} is usually about Rs {m['median']} (9 in 10 are Rs {m['p90']} or less)",
           f"learned from {m['n']} {x['category']} expenses this quarter"]
    if label != "usual":
        why.append(f"Rs {x['rupees']} is {x['rupees'] / max(1, m['p90']):.1f} times the 90th percentile")
    return {"label": label, "score": score, "why": why}


def sample(s, k):
    """A real-looking input for set s: a category and an amount, now and then a big one."""
    r = random.Random(5100 + 31 * s + k); c = r.choice(CATS); lo, hi = DD.CATS[c]
    return {"category": c, "rupees": r.randint(lo, hi) * (3 if k % 5 == 4 else 1)}


CASES = [   # 8 cases the shop owner checked: a tiny amount is always usual, a huge one never is
    ({"category": "tea", "rupees": 10}, "usual"), ({"category": "travel", "rupees": 20}, "usual"),
    ({"category": "stock", "rupees": 150}, "usual"), ({"category": "bills", "rupees": 40}, "usual"),
    ({"category": "tea", "rupees": 5000}, "unusual"), ({"category": "travel", "rupees": 9000}, "unusual"),
    ({"category": "stock", "rupees": 60000}, "unusual"), ({"category": "repair", "rupees": 20000}, "unusual"),
]
