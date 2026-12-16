#!/usr/bin/env python3
"""Finite checks for "The Computational Limits of Cooperation: State Complexity and the
Folk Theorem".

Part 1 (Lemma 2, the modal-label inequality). For two independent output laws b, c on
four labels with probabilities in multiples of 1/6, and every label a that is most
likely under b (ties included), check in exact integer arithmetic
    sum_{j != a} b_j c_j  <=  b_a (1 - c_a)  <=  1 - sum_j b_j c_j .

Part 2 (Proposition 3, the two-state bit machines). For b = 2, ..., 10 bit pairs
(n = 2^b labels) the program runs the machines of Proposition 3 (each bit player stores
its current bit and moves to its bit of j + 1, where j is the label formed by the bits of
the first members of the pairs; beneficiaries grab forever after any grab) and checks:
  (i)   on the path the labels are 0, 1, ..., n-1 in a cycle;
  (ii)  after a unilateral change of one bit, at every phase, the pair disagrees, the
        two members of every pair again hold the same bit, and play continues as the cycle
        from the phase that follows the label j formed by the first members;
  (iii) after both members of a pair change their bit, play continues as the cycle from
        the phase after the new label;
  (iv)  a grab, at every phase, sends every beneficiary to the grabbing state, which is
        absorbing;
  (v)   every player uses two states.
The beneficiaries are represented by whether some beneficiary grabs, which is all the
machines observe of them.

Part 3 (Remark 2, private draws of machines). With n = 16 labels (a 4 x 4 grid) and
delta = 99/100, each coordinator privately draws one of four machines with four states;
the program computes the exact value of every player in the half-set game and compares
the error with the bound of Proposition 2(a).

Standard library only; no data, no random numbers, no tolerance.
Run from any folder:  python3 -I finite_checks.py   (about one minute)
Writes results/finite_checks.out (the printed output).
"""
import math
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"


def modal_check():
    laws = [x for x in product(range(7), repeat=4) if sum(x) == 6]
    count = 0
    for b, c in product(laws, repeat=2):
        same = sum(x * y for x, y in zip(b, c))           # in units of 1/36
        for a in range(4):
            if b[a] == max(b):
                away = same - b[a] * c[a]
                assert away <= b[a] * (6 - c[a]) <= 36 - same
                count += 1
    return len(laws), count


def bits_of(j, b):
    return [(j >> i) & 1 for i in range(b)]


def first_label(acts, b):
    """Label formed by the bits of the first members of the pairs."""
    return sum(acts[(i, 0)] << i for i in range(b))


def step(states, b, acts, grab):
    """One date: every machine updates from its own state and the observed profile."""
    n = 2**b
    nxt = bits_of((first_label(acts, b) + 1) % n, b)
    new = {(i, s): nxt[i] for i in range(b) for s in (0, 1)}
    new["ben"] = "P" if (states["ben"] == "P" or grab) else "C"
    return new


def outputs(states, b):
    acts = {(i, s): states[(i, s)] for i in range(b) for s in (0, 1)}
    return acts, states["ben"] == "P"


def phase_state(j, b, ben="C"):
    st = {(i, s): x for i, x in enumerate(bits_of(j, b)) for s in (0, 1)}
    st["ben"] = ben
    return st


def binary_check():
    count = 0
    for b in range(2, 11):
        n = 2**b
        seen = {}
        states = phase_state(0, b)
        for t in range(n):                                      # (i)
            assert states == phase_state(t, b)
            acts, grab = outputs(states, b)
            assert not grab and all(acts[(i, 0)] == acts[(i, 1)] for i in range(b))
            assert first_label(acts, b) == t
            for k, q in states.items():
                seen.setdefault(k, set()).add(q)
            states = step(states, b, acts, False)
        assert states == phase_state(0, b)
        count += 1
        for t in range(n):
            st = phase_state(t, b)
            acts, _ = outputs(st, b)
            for i in range(b):                                  # (ii)
                for s in (0, 1):
                    dev = dict(acts)
                    dev[(i, s)] ^= 1
                    assert dev[(i, 0)] != dev[(i, 1)]           # failure this period
                    new = step(st, b, dev, False)
                    j = first_label(dev, b)
                    assert new == phase_state((j + 1) % n, b)
                    count += 1
            for i in range(b):                                  # (iii)
                dev = dict(acts)
                dev[(i, 0)] ^= 1
                dev[(i, 1)] ^= 1
                new = step(st, b, dev, False)
                assert new == phase_state(((t ^ (1 << i)) + 1) % n, b)
                count += 1
            new = step(st, b, acts, True)                       # (iv)
            assert new["ben"] == "P"
            for k, q in new.items():
                seen.setdefault(k, set()).add(q)
            again = step(new, b, acts, False)
            assert again["ben"] == "P"
            count += 1
        assert all(len(v) == 2 for v in seen.values())          # (v)
    return count


def private_draw_example(K=4, delta=F(99, 100)):
    """Coordinator 1 draws x and plays (x, c) in state c, moving to the second coordinate of
    coordinator 2's label; coordinator 2 draws y and plays (c, y), moving to the first
    coordinate of coordinator 1's label; both start in state 0; beneficiaries participate."""
    n = K * K
    succ = {}                                   # discounted success probability per label
    coord = F(0)
    for x, y in product(range(K), repeat=2):
        q1, q2 = 0, 0
        # date 0, then dates 1, 2, ... are identical (both play (x, y)); sum them in closed form
        l1, l2 = (x, q1), (q2, y)
        p = F(1, K * K)
        if l1 == l2:
            succ[l1] = succ.get(l1, 0) + p * (1 - delta)
            coord += p * (1 - delta)
        q1, q2 = l2[1], l1[0]                   # updates
        l1, l2 = (x, q1), (q2, y)
        assert l1 == l2 == (x, y)
        nq1, nq2 = l2[1], l1[0]
        assert (nq1, nq2) == (q1, q2)           # absorbing from date 1 on
        succ[l1] = succ.get(l1, 0) + p * delta
        coord += p * delta
    labels = list(product(range(K), repeat=2))
    err = abs(coord - 1)
    for S in combinations(labels, n // 2):
        VS = sum(succ.get(c, 0) for c in S)
        err = max(err, abs(VS - F(1, 2)))
    bound = math.ceil(n * (1 - err) / (1 + 4 * err))
    return n, err, bound


def main():
    if not __debug__:
        raise SystemExit("Assertions must be enabled (do not use python -O).")
    RESULTS.mkdir(exist_ok=True)
    nlaws, nmodal = modal_check()
    nbin = binary_check()
    n, err, bound = private_draw_example()
    assert err == F(3, 320) and bound == 16
    lines = [
        "Part 1 (Lemma 2): modal-label inequality, four labels, probabilities in multiples of 1/6",
        f"  output laws: {nlaws}; ordered pairs: {nlaws * nlaws}; inequalities checked "
        f"(one per modal label, ties included): {nmodal}",
        "Part 2 (Proposition 3): two-state bit machines, b = 2, ..., 10 pairs (4 to 1024 labels)",
        f"  checks (cycle, single-bit deviations, joint deviations of a pair, grabs): {nbin}",
        "  every player uses 2 states: checked",
        "Part 3 (Remark 2): private draw of one of four 4-state machines, n = 16 labels, delta = 99/100",
        f"  sup error of the value: {err} = {float(err):.6f}; Proposition 2(a) at this accuracy "
        f"requires ceil(n(1-eps)/(1+4eps)) = {bound} states per coordinator",
        "All checks passed.",
    ]
    text = "\n".join(lines) + "\n"
    print(text, end="")
    (RESULTS / "finite_checks.out").write_text(text, newline="\n")


if __name__ == "__main__":
    main()
