"""Practice data of the Python Foundations internship, Level 2 Explorer (CareerByteCode). Plain Python 3, nothing to install,
offline. Level 1 built an expense tracker for one month. Level 2 runs the SAME shop for a whole quarter (Oct to Dec 2026):
sales with cash, UPI and card, the expenses, the bank's SMS lines (three date styles, some junk) and a supplier list.
You turn it into a small real app: classes, dates, regex, JSON, SQLite, a command line, tests and an HTML report."""
import datetime as dt
import random

SHOPS = ["Anna Bakery", "Kumar Mobiles", "Green Leaf Cafe", "Sri Textiles", "Book Nook", "Fresh Mart", "Spark Electricals",
         "Glow Salon", "Fit Zone", "Paws Pet Store", "Toy Planet", "Sweet Spot", "Print Hub", "Cycle World", "Herbal Care",
         "Pizza Corner", "Shoe Box", "Craft Studio", "Tech Fix", "Flower Bay"]
CITIES = ["Chennai", "Madurai", "Bengaluru", "Coimbatore", "Pune", "Hyderabad", "Kochi", "Mumbai", "Delhi", "Jaipur",
          "Lucknow", "Kolkata", "Ahmedabad", "Mysuru", "Trichy", "Chandigarh", "Indore", "Goa", "Vizag", "Puducherry"]
CATS = {"tea": (10, 80), "travel": (20, 300), "stock": (150, 1500), "bills": (40, 900), "repair": (60, 700)}
START, DAYS = dt.date(2026, 10, 1), 92            # 1 Oct to 31 Dec 2026
MODES = ["cash", "upi", "card"]


def shop(s):
    s = max(1, min(20, int(s)))
    return {"set": s, "biz": SHOPS[s - 1], "city": CITIES[s - 1], "kind": "small shop running its money for a quarter"}


def day(i):
    return START + dt.timedelta(days=i)


def sales(s):
    """About 600 sales: dicts with id, date (YYYY-MM-DD), mode, rupees, and ref (UPI reference, only for upi). Sundays sell more."""
    r = random.Random(8100 + int(s)); out = []
    for i in range(DAYS):
        d = day(i); n = r.randint(4, 9) + (3 if d.weekday() == 6 else 0)
        for _ in range(n):
            m = r.choices(MODES, [4, 5, 2])[0]
            out.append({"id": len(out) + 1, "date": d.isoformat(), "mode": m, "rupees": r.randint(8, 120) * 10,
                        "ref": f"UPI{r.randint(10**9, 10**10 - 1)}" if m == "upi" else ""})
    return out


def expenses(s):
    r = random.Random(8200 + int(s)); out = []
    for i in range(DAYS):
        for _ in range(r.randint(1, 3)):
            c = r.choice(sorted(CATS)); lo, hi = CATS[c]
            out.append({"date": day(i).isoformat(), "cat": c, "rupees": r.randint(lo // 5, hi // 5) * 5})
    return out


def bank_sms(s):
    """The bank's SMS lines for the UPI sales, in three date styles (2026-10-05, 05/10/2026, 05-Oct-26). 2 UPI sales never
    reached the bank, 1 came twice, and 3 lines are not payments at all (OTP, offer, balance)."""
    r = random.Random(8300 + int(s)); upi = [x for x in sales(s) if x["mode"] == "upi"]
    lost = set(r.sample(range(len(upi)), 2)); out = []
    for k, x in enumerate(upi):
        if k in lost: continue
        d = dt.date.fromisoformat(x["date"]); st = k % 3
        ds = d.isoformat() if st == 0 else (d.strftime("%d/%m/%Y") if st == 1 else d.strftime("%d-%b-%y"))
        out.append(f"Rs.{x['rupees']}.00 credited to a/c XX4021 on {ds} by UPI Ref {x['ref'][3:]}. Bal avl.")
    out.insert(r.randint(0, len(out)), out[r.randint(0, len(out) - 1)])                       # one SMS came twice
    for junk in ["Your OTP for login is 482913. Do not share it.", "Get 10% cashback on your next bill, T&C apply.", "Balance in a/c XX4021 is Rs.18,240.50 on 30/11/2026."]:
        out.insert(r.randint(0, len(out)), junk)
    return out


def suppliers(s):
    r = random.Random(8400 + int(s)); names = ["Ravi Traders", "Meena Agencies", "Star Wholesale", "City Packers", "Daily Supplies"]
    return [{"name": n, "phone": "9" + "".join(str(r.randint(0, 9)) for _ in range(9)), "owed": r.randint(0, 60) * 100} for n in names]


def write_files(s, folder="data"):
    """Writes data/sales.csv, data/expenses.csv, data/bank_sms.txt and data/suppliers.json the first time."""
    import csv, json, os
    os.makedirs(folder, exist_ok=True)
    with open(f"{folder}/sales.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["id", "date", "mode", "rupees", "ref"]); w.writeheader(); w.writerows(sales(s))
    with open(f"{folder}/expenses.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["date", "cat", "rupees"]); w.writeheader(); w.writerows(expenses(s))
    open(f"{folder}/bank_sms.txt", "w", encoding="utf-8").write("\n".join(bank_sms(s)) + "\n")
    json.dump(suppliers(s), open(f"{folder}/suppliers.json", "w", encoding="utf-8"), indent=1)
