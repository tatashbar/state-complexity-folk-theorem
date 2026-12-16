#!/usr/bin/env python3
"""Exact subgame-perfection checks for the machine profiles of Propositions 2(b) and 3 of
"The Computational Limits of Cooperation: State Complexity and the Folk Theorem".

All machines are deterministic, so the joint state after a public history is a function of
that history, the profile is a profile of public pure strategies, and by the one-shot
deviation principle (Lemma 6) it is a subgame-perfect equilibrium if and only if no player
gains from a one-shot deviation at any joint state that some public history reaches. The
program
  1. computes every joint state reachable under arbitrary action profiles (any players,
     any number of times); the machines observe the labels of the coordinators or the bits
     of the bit players, and only whether some beneficiary grabbed, so it suffices to try
     every label or bit profile combined with no grab, one grab and all grabs;
  2. solves the value equations exactly (rational Gaussian elimination);
  3. checks every one-shot deviation of every player, to every other action, at every
     reachable joint state, and checks that the deviation leads to a reachable joint state;
  4. reports the number of states each machine uses and the error of the initial value.
As a check of the checker, the same profiles are tested at delta = 1/2, where violations
must appear.

Standard library only; no data, no random numbers, no tolerance.
Run from any folder:  python3 -I spe_checks.py   (about five minutes)
Writes results/spe_checks.out (the printed output).
"""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"


def solve(states, nxt, pay, delta, nplayers):
    """Values V(j) = (1 - delta) pay(j) + delta V(nxt(j)), exact."""
    n = len(states)
    idx = {j: a for a, j in enumerate(states)}
    A = [[F(0)] * n for _ in range(n)]
    B = [[(1 - delta) * F(x) for x in pay[j]] for j in states]
    for a, j in enumerate(states):
        A[a][a] += 1
        A[a][idx[nxt[j]]] -= delta
    for c in range(n):
        p = next(row for row in range(c, n) if A[row][c] != 0)
        A[c], A[p] = A[p], A[c]
        B[c], B[p] = B[p], B[c]
        inv = 1 / A[c][c]
        A[c] = [x * inv for x in A[c]]
        B[c] = [x * inv for x in B[c]]
        for row in range(n):
            if row != c and A[row][c] != 0:
                f = A[row][c]
                A[row] = [x - f * y for x, y in zip(A[row], A[c])]
                B[row] = [x - f * y for x, y in zip(B[row], B[c])]
    return {states[a]: B[a] for a in range(n)}


def check(machines, actions, payoff, delta, probes):
    """machines: list of (initial state, output(state), update(state, profile))."""
    N = len(machines)
    init = tuple(m[0] for m in machines)

    def prescribed(j):
        return tuple(machines[i][1](j[i]) for i in range(N))

    def step(j, prof):
        return tuple(machines[i][2](j[i], prof) for i in range(N))

    seen, stack = {init}, [init]
    while stack:
        j = stack.pop()
        for prof in probes(prescribed(j)):
            k = step(j, prof)
            if k not in seen:
                seen.add(k)
                stack.append(k)
    states = sorted(seen, key=repr)
    nxt = {j: step(j, prescribed(j)) for j in states}
    pay = {j: payoff(prescribed(j)) for j in states}
    V = solve(states, nxt, pay, delta, N)
    violations, worst, count = 0, None, 0
    for j in states:
        a = prescribed(j)
        for i in range(N):
            base = (1 - delta) * pay[j][i] + delta * V[nxt[j]][i]
            for b in actions[i]:
                if b == a[i]:
                    continue
                prof = a[:i] + (b,) + a[i + 1:]
                k = step(j, prof)
                assert k in V, "deviation leads outside the reachable set"
                gain = (1 - delta) * payoff(prof)[i] + delta * V[k][i] - base
                worst = gain if worst is None or gain > worst else worst
                violations += gain > 0
                count += 1
    nstates = max(len({j[i] for j in states}) for i in range(N))
    return {"joint": len(states), "values": V[init], "violations": violations,
            "max_gain": worst, "deviations": count, "states_per_player": nstates,
            "states_by_player": [len({j[i] for j in states}) for i in range(N)]}


def halfsets(n):
    return [frozenset(S) for S in combinations(range(n), n // 2)]


def payoff_factory(rows, k, label_of):
    """First k players control the label; then one beneficiary per row (action 1 = grab)."""
    d = len(rows)

    def payoff(prof):
        grabs = [i for i in range(d) if prof[k + i] == 1]
        u = [0] * (k + d)
        if not grabs:
            lab = label_of(prof)
            if lab is not None:
                for c in range(k):
                    u[c] = 1
                for i, S in enumerate(rows):
                    u[k + i] = int(lab in S)
        elif len(grabs) == 1:
            u[k + grabs[0]] = 1
        return tuple(u)
    return payoff


def probes_factory(label_profiles, d):
    patterns = [(0,) * d, (1,) + (0,) * (d - 1), (1,) * d]

    def probes(_):
        for lab in label_profiles:
            for pat in patterns:
                yield tuple(lab) + pat
    return probes


def prop2(n, delta):
    rows = halfsets(n)
    d = len(rows)
    payoff = payoff_factory(rows, 2, lambda p: p[0] if p[0] == p[1] else None)
    coord = (0, lambda q: q, lambda q, prof: (q + 1) % n)        # advance whatever happens
    ben = ("C", lambda q: 1 if q == "P" else 0,
           lambda q, prof: "P" if q == "P" or any(prof[2:]) else "C")
    machines = [coord, coord] + [ben] * d
    actions = [list(range(n))] * 2 + [[0, 1]] * d
    res = check(machines, actions, payoff, delta,
                probes_factory(list(product(range(n), repeat=2)), d))
    V = res["values"]
    res["error"] = max([abs(V[0] - 1), abs(V[1] - 1)] + [abs(x - F(1, 2)) for x in V[2:]])
    res["coord_states"] = max(res["states_by_player"][:2])
    res["ben_states"] = max(res["states_by_player"][2:])
    return res


def prop3(b, delta):
    n = 2**b
    rows = halfsets(n)
    d = len(rows)
    k = 2 * b                                   # bit players 2p and 2p+1 form pair p

    def label_of(p):
        if any(p[2 * q] != p[2 * q + 1] for q in range(b)):
            return None
        return sum(p[2 * q] << q for q in range(b))

    payoff = payoff_factory(rows, k, label_of)

    def bit_machine(pair):
        def upd(q, prof):
            lab = sum(prof[2 * r] << r for r in range(b))   # bits of the first members
            return ((lab + 1) % n >> pair) & 1
        return (0, lambda q: q, upd)

    ben = ("C", lambda q: 1 if q == "P" else 0,
           lambda q, prof: "P" if q == "P" or any(prof[k:]) else "C")
    machines = [bit_machine(p) for p in range(b) for _ in range(2)] + [ben] * d
    actions = [[0, 1]] * (k + d)
    res = check(machines, actions, payoff, delta,
                probes_factory(list(product((0, 1), repeat=k)), d))
    V = res["values"]
    res["error"] = max([abs(x - 1) for x in V[:k]] + [abs(x - F(1, 2)) for x in V[k:]])
    return res


def main():
    if not __debug__:
        raise SystemExit("Assertions must be enabled (do not use python -O).")
    out = ["Exact subgame-perfection checks (one-shot deviations at every reachable joint state)", ""]
    out.append("Proposition 2(b): coordinators with n phase states, beneficiaries with two states")
    for n, delta in [(4, F(99, 100)), (6, F(99, 100)), (8, F(99, 100)), (10, F(99, 100)),
                     (12, F(99, 100)), (4, F(9, 10)), (6, F(9, 10))]:
        r = prop2(n, delta)
        h = delta ** (n // 2)
        assert r["violations"] == 0 and r["max_gain"] <= 0
        assert r["coord_states"] == n and r["ben_states"] == 2
        assert r["error"] == (1 - h) / (2 * (1 + h))
        out.append(f"  n = {n:2d}, delta = {delta}: joint states {r['joint']}, one-shot deviations "
                   f"checked {r['deviations']}, violations 0, largest gain {r['max_gain']}, states: "
                   f"coordinators {r['coord_states']}, beneficiaries {r['ben_states']}, "
                   f"initial error {float(r['error']):.7f}")
    r = prop2(10, F(99, 100))
    assert r["error"] < F(3, 200)
    out.append("  n = 10 (N = 254), delta = 0.99: initial error below 0.015, so ten states suffice")
    r = prop2(4, F(1, 2))
    assert r["violations"] > 0
    out.append(f"  check of the checker: n = 4, delta = 1/2: {r['violations']} violations found, "
               f"largest gain {r['max_gain']}")
    out.append("")
    out.append("Proposition 3: two-state bit machines and two-state beneficiaries")
    for b, delta in [(2, F(99, 100)), (3, F(99, 100)), (2, F(9, 10)), (3, F(9, 10))]:
        r = prop3(b, delta)
        h = delta ** (2**b // 2)
        assert r["violations"] == 0 and r["states_per_player"] == 2
        assert r["error"] == (1 - h) / (2 * (1 + h))
        out.append(f"  b = {b} (n = {2**b}), delta = {delta}: joint states {r['joint']}, one-shot "
                   f"deviations checked {r['deviations']}, violations 0, largest gain {r['max_gain']}, "
                   f"states per player {r['states_per_player']}, initial error {float(r['error']):.7f}")
    r = prop3(2, F(1, 2))
    assert r["violations"] > 0
    out.append(f"  check of the checker: b = 2, delta = 1/2: {r['violations']} violations found")
    out.append("All checks passed.")
    text = "\n".join(out) + "\n"
    print(text, end="")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "spe_checks.out").write_text(text, newline="\n")


if __name__ == "__main__":
    main()
