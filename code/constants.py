#!/usr/bin/env python3
"""Arithmetic behind the constants of Lemma 4 and Theorem 1 of "The Computational Limits
of Cooperation: State Complexity and the Folk Theorem".

The proofs in the paper are analytic; this program recomputes the numbers they use, at the
threshold d = 2^50 (lambda = ln d = 50 ln 2), where the range of accuracies
d^(-1/10) <= eps <= 1/32 first becomes nonempty. Exact rational arithmetic is used wherever
the statement is rational; comparisons that involve ln 2 use the rational bounds
69/100 < ln 2 < 7/10, and powers of two are compared through exact integer inequalities.

Run from any folder:  python3 -I constants.py   (under one second)
Writes results/constants.out (the printed output).
"""
import math
from fractions import Fraction as F
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"
LN2_LO, LN2_HI = F(69, 100), F(7, 10)


def main():
    if not __debug__:
        raise SystemExit("Assertions must be enabled (do not use python -O).")
    assert LN2_LO < math.log(2) < LN2_HI
    out = []
    lam_lo, lam_hi = 50 * LN2_LO, 50 * LN2_HI          # bounds on lambda at d = 2^50

    # Range of accuracies.
    assert 32**10 == 2**50
    out.append(f"Range: [d^(-1/10), 1/32] is nonempty iff d >= 32^10 = 2^50 = {2**50:,}; "
               f"there lambda = 50 ln 2 lies in ({float(lam_lo)}, {float(lam_hi)})")

    # Step 1: k >= 1/eps needs lambda >= 1024 (eps + eps^2), at most 33 for eps <= 1/32.
    eps = F(1, 32)
    assert 1024 * (eps + eps**2) == 33 and lam_lo > 33
    out.append("Step 1 of Lemma 4: 1024 (eps + eps^2) <= 33 < 50 ln 2, so k >= 1/eps")

    # Step 2: D(z||1/2) <= 4 (7 eps)^2 = 196 eps^2.
    assert 4 * 7**2 == 196
    out.append("Step 2: D(z||1/2) <= 4 (z - 1/2)^2 <= 196 eps^2")

    # Step 3: mu >= 512 d^(207/256 - 1/5) / lambda >= d^(11/20) since 512 d^(15/256) >= lambda.
    e = 1 - F(196, 1024)
    assert e == F(207, 256)
    assert e - F(1, 5) - F(11, 20) == F(15, 256)
    assert 512 * F(15, 256) >= 1                       # 512 e^(15 l/256) >= 30 l >= l
    out.append(f"Step 3: 1 - 196/1024 = {e}; {e} - 1/5 - 11/20 = 15/256; "
               f"512 e^(15 lambda/256) >= 512 (15/256) lambda = 30 lambda >= lambda for all lambda >= 0")

    # Step 5: lambda^2/256 <= e^(3 lambda/20) at lambda = 50 ln 2; e^(3*50 ln2/20) = 2^7.5 > 181.
    assert 2**15 > 181**2                               # 2^7.5 > 181
    assert lam_hi**2 / 256 < 181
    assert F(3, 20) * lam_lo > 2                        # ratio e^(3l/20)/l^2 increasing for l > 40/3
    # lambda + 1 <= d^(7/20)/4: d^(7/20) = 2^17.5 > 185000 at d = 2^50.
    assert 2**35 > 185000**2 and 4 * (lam_hi + 1) < 185000
    out.append(f"Step 5: at d = 2^50, e^(3 lambda/20) = 2^7.5 > 181 > lambda^2/256 "
               f"(< {float(lam_hi**2 / 256):.2f}); d^(7/20) = 2^17.5 > 185000 > 4 (lambda + 1); "
               f"the failure probability of the union bound is at most exp(-d^(7/20)/2)")

    # Step 6: 2 d exp(-2 d^(4/5)) at d = 2^50 (natural logarithm of the bound).
    l0 = 50 * math.log(2)
    out.append(f"Step 6: ln(2 d exp(-2 d^(4/5))) at d = 2^50 is about "
               f"{math.log(2) + l0 - 2 * math.exp(0.8 * l0):.3e}")

    # Theorem 1(c): ln d >= (1024/1025) ln N and ln 4 <= 0.04 ln N for N >= 2^50 + 2.
    assert F(2, 2**50) < 34 * F(1, 1025)                # 2/d <= ln N / 1025
    assert F(2, 50) == F(4, 100)                        # ln 4 / ln N <= 2 ln 2/(50 ln 2)
    out.append("Theorem 1(c): ln N - ln d <= 2/d <= ln N/1025, so k + 1 > ln N/(1025 eps^2) and "
               "M >= max(1, y/1025) >= (1 + y)/1026, y = ln N/(r eps^2)")
    out.append("              L + 1 < 2 + 2y + 2 ln 4/(r eps^2) <= 2 + 2.08 y <= 2.08 (1 + y), "
               "since ln 4 <= 0.04 ln N for N >= 2^50")
    for N, eps, r in [(2**50 + 2, F(1, 32), 1), (2**50 + 2, F(1, 32), 10**6),
                      (2**100, F(1, 32), 1), (2**100, F(1, 64), 1)]:
        d = N - 2
        lam = math.log(d)
        assert d * eps**10 >= 1                        # d^(-1/10) <= eps
        k = math.floor(lam / (1024 * float(eps) ** 2))
        L = math.ceil(2 * math.log(4 * N) / (r * float(eps) ** 2))
        lower = max(1, -(-(k + 1) // r))
        y = math.log(N) / (r * float(eps) ** 2)
        assert (1 + y) / 1026 <= lower and L + 1 <= 2.08 * (1 + y)
        out.append(f"  N = 2^{math.log2(N):.0f}{' + 2' if N % 2**10 == 2 else ''}, eps = {eps}, "
                   f"r = {r}: k = {k}, lower bound max(1, ceil((k+1)/r)) = {lower}, L = {L}, "
                   f"upper bound L + 1 = {L + 1}, patience 1 - delta <= eps/(2L) = {float(eps) / (2 * L):.3e}")
    out.append("All checks passed.")
    text = "\n".join(out) + "\n"
    print(text, end="")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "constants.out").write_text(text, newline="\n")


if __name__ == "__main__":
    main()
