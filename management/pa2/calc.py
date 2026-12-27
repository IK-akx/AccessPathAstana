"""Checks the plan and prints tables. Usage: python management/pa2/calc.py"""
import csv
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
HOURS_PER_WEEK = 20          # per member, assumption
RATE = 2500                  # KZT per hour, notional value of student time, assumption
WEEKS = {1: 1, 2: 1, 3: 1, 4: 1, 5: 2}
PEOPLE = ["Iskander", "Alua", "Altynay"]

rows = list(csv.DictReader(open(HERE / "backlog.csv")))
load, total, var = defaultdict(float), 0, 0
print("| ID | Task | Owner | Sprint | Priority | Requirements | O / M / P, h | Expected, h |\n|---|---|---|---|---|---|---|---|")
for r in rows:
    o, m, p = (float(r[k]) for k in ("optimistic_h", "likely_h", "pessimistic_h"))
    e = (o + 4 * m + p) / 6
    load[r["owner"], int(r["sprint"])] += e
    total, var = total + e, var + ((p - o) / 6) ** 2
    print(f"| {r['id']} | {r['title']} | {r['owner']} | {r['sprint']} | {r['priority']} | "
          f"{', '.join(r['requirements'].split()) or 'thesis'} | {o:.0f} / {m:.0f} / {p:.0f} | {e:.1f} |")
print("\n| Member | " + " | ".join(f"Sprint {s}" for s in WEEKS) + " | Total |\n|" + "---|" * 7)
for who in PEOPLE:
    cells = [f"{load[who, s]:.1f} ({load[who, s] / (w * HOURS_PER_WEEK):.0%})" for s, w in WEEKS.items()]
    print(f"| {who} | " + " | ".join(cells) + f" | {sum(load[who, s] for s in WEEKS):.1f} |")
cap = 3 * HOURS_PER_WEEK * sum(WEEKS.values())
print(f"\ntotal {total:.1f} h, sd {math.sqrt(var):.1f}, capacity {cap}, load {total / cap:.0%}, value {total * RATE:.0f}")
print("\n| ID | Type | Risk | P | I | P × I | Cost if it happens, KZT | P × cost, KZT | Owner | Response | Warning sign |\n" + "|---" * 11 + "|")
emv = cash_emv = hours_emv = 0
risks = []
for r in csv.DictReader(open(HERE / "risks.csv")):
    p, i = float(r["probability"]), int(r["impact"])
    cost = float(r["schedule_h"]) * RATE + float(r["cash_kzt"])
    emv, cash_emv, hours_emv = emv + p * cost, cash_emv + p * float(r["cash_kzt"]), hours_emv + p * float(r["schedule_h"])
    risks.append((p * i, r, p, i, cost))
for s, r, p, i, cost in sorted(risks, key=lambda x: -x[0]):
    print(f"| {r['id']} | {r['type']} | {r['risk']} | {p:.0%} | {i} | {s:.2f} | {cost:,.0f} | {p * cost:,.0f} | {r['owner']} | {r['response']} | {r['trigger']} |")
print(f"\nEMV {emv:,.0f} KZT = {hours_emv:.1f} h + {cash_emv:,.0f} KZT cash")
