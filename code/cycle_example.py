#!/usr/bin/env python3
"""Exact checks of the cyclic equilibrium of Proposition 2 of
"The Computational Limits of Cooperation: State Complexity and the Folk Theorem".

Game: n labels (n even); one beneficiary for each half-sized subset S of the labels,
with A[S][j] = 1 if j is in S. The equilibrium plays the labels 0, 1, ..., n-1 in a
cycle; after any failure every beneficiary grabs forever.

For n = 4, 6, 8, 10, 12 and discount factors 99/100 and 999/1000 the program
computes, in exact rational arithmetic, the continuation value of every beneficiary
at the start of every phase and checks
  (a) the recursion  W_S(t) = (1 - delta) 1{t in S} + delta W_S(t+1);
  (b) the incentive inequality  W_S(t) >= 1 - delta  (value of a sole grab);
  (c) the closed forms  min = delta^(n/2) / (1 + delta^(n/2)),  max = 1 - min.
It then evaluates the numerical instance of Section 7 (n = 10, epsilon = 3/200,
delta = 99/100): the lower bound ceil(n (1 - epsilon) / (1 + 4 epsilon)), the number
of players and the error of the cycle.

Standard library only; no data, no random numbers, no tolerance.
Run from any folder:  python3 -I cycle_example.py   (a few seconds)
Writes results/cycle_example.csv, results/cycle_table.tex and
results/cycle_example.out (the printed output).
"""
import csv
import math
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"


def cycle(n, delta):
    """Exact continuation values of all beneficiaries at all phases of the n-label cycle."""
    total = sum(delta**j for j in range(n))
    w = [delta**j / total for j in range(n)]
    lo, hi, count = F(1), F(0), 0
    for S in combinations(range(n), n // 2):
        vals = [sum(w[(j - t) % n] for j in S) for t in range(n)]
        for t in range(n):
            assert vals[t] == (1 - delta) * (t in S) + delta * vals[(t + 1) % n]   # (a)
            assert vals[t] >= 1 - delta                                          # (b)
            count += 1
            lo, hi = min(lo, vals[t]), max(hi, vals[t])
    h = delta ** (n // 2)
    assert lo == h / (1 + h) and hi == 1 / (1 + h) and lo + hi == 1          # (c)
    return {"labels": n, "discount": delta, "beneficiaries": math.comb(n, n // 2),
            "tests": count, "min": lo, "error": hi - F(1, 2)}


def dec(x, places=6):
    """Decimal string of a fraction, rounded half up to the given number of places."""
    scaled = x * 10**places
    q = (scaled.numerator * 2 + scaled.denominator) // (2 * scaled.denominator)
    s = str(q).rjust(places + 1, "0")
    return s[:-places] + "." + s[-places:]


def main():
    if not __debug__:
        raise SystemExit("Assertions must be enabled (do not use python -O).")
    RESULTS.mkdir(exist_ok=True)
    lines = []
    rows = [cycle(n, d) for n in (4, 6, 8, 10, 12) for d in (F(99, 100), F(999, 1000))]

    with (RESULTS / "cycle_example.csv").open("w", newline="") as out:
        wr = csv.writer(out, lineterminator="\n")
        wr.writerow(["labels", "discount", "beneficiaries", "tests",
                     "min_exact", "error_exact", "min_6dp", "error_6dp"])
        for r in rows:
            wr.writerow([r["labels"], r["discount"], r["beneficiaries"], r["tests"],
                         r["min"], r["error"], dec(r["min"]), dec(r["error"])])

    with (RESULTS / "cycle_table.tex").open("w", newline="\n") as out:
        for r in rows:
            out.write(f"{r['labels']} & {r['beneficiaries']:,} & {dec(r['discount'], 3)} & "
                      f"{dec(r['min'])} & {dec(r['error'])} & {r['tests']:,}\\\\\n")

    lines.append("Proposition 2, cyclic equilibrium (exact rational arithmetic)")
    lines.append("labels  discount  beneficiaries  phase tests  min continuation  max error")
    for r in rows:
        lines.append(f"{r['labels']:>6}  {dec(r['discount'], 3):>8}  {r['beneficiaries']:>13}  "
                     f"{r['tests']:>11}  {dec(r['min']):>16}  {dec(r['error']):>9}")
    lines.append(f"Total phase tests (recursion, incentive inequality): {sum(r['tests'] for r in rows)}")
    lines.append("Closed forms min = h/(1+h), max = 1/(1+h), h = delta^(n/2): checked for all rows.")

    eps = F(3, 200)
    n = 10
    bound = math.ceil(n * (1 - eps) / (1 + 4 * eps))
    r10 = [r for r in rows if r["labels"] == 10 and r["discount"] == F(99, 100)][0]
    assert bound == 10 and r10["error"] < eps and r10["min"] >= F(1, 100)
    lines.append("")
    lines.append("Numerical instance (Section 7): n = 10, epsilon = 3/200, delta = 99/100")
    lines.append(f"  players N = 2 + C(10,5) = {2 + math.comb(10, 5)}")
    lines.append(f"  lower bound n(1-eps)/(1+4eps) = {n * (1 - eps) / (1 + 4 * eps)} "
                 f"= {dec(n * (1 - eps) / (1 + 4 * eps), 4)}, ceiling {bound}")
    lines.append(f"  cycle error {r10['error']} = {dec(r10['error'], 7)} < epsilon = 0.015")
    lines.append(f"  smallest continuation {dec(r10['min'])} >= 1 - delta = 0.01 (incentive)")
    lines.append("  states used by the profile of Proposition 2(b): 10 per coordinator, 2 per beneficiary")
    over = [r for r in rows if r["error"] > eps]
    for r in over:
        lines.append(f"  note: n = {r['labels']}, delta = {dec(r['discount'], 3)}: "
                     f"error {dec(r['error'])} exceeds 0.015 (incentives hold)")
    lines.append("All checks passed.")
    text = "\n".join(lines) + "\n"
    print(text, end="")
    (RESULTS / "cycle_example.out").write_text(text, newline="\n")


if __name__ == "__main__":
    main()
