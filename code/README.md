# Programs for "The Computational Limits of Cooperation"

Python 3.11.0, standard library only. Each program runs from any folder in isolated mode
(`python3 -I <path>/<name>.py`) and writes to the folder `results/` next to `code/`. Assertions must be enabled
(do not use `python -O`): the programs stop if a checked statement fails. No data are read, and no random numbers
or numerical tolerances are used; the illustrative values of k and L in `constants.py` are computed in floating point. Run times are wall times of one run on a desktop computer.

Sections, theorems and tables are those of the paper (theorems, propositions and lemmas are numbered separately).

| Program | Time | Output | What it gives |
|---|---|---|---|
| `cycle_example.py` | 6 s | `results/cycle_example.out` (printed output), `results/cycle_example.csv`, `results/cycle_table.tex` | exact check, in rational arithmetic, of the cyclic equilibrium of Proposition 2(b) for n = 4, 6, 8, 10, 12 labels and discount factors 0.99 and 0.999: the recursion of Lemma 5, the incentive inequality W_S(t) >= 1 - delta and the closed forms of the smallest and largest continuation values, in 28,624 pairs of beneficiary and phase (Table 1); the numerical instance of Section 7 (N = 254, epsilon = 0.015: lower bound 10, cycle error 0.0125603 at delta = 0.99) |
| `spe_checks.py` | 5 min | `results/spe_checks.out` (printed output) | exact subgame-perfection test of the machine profiles of Proposition 2(b) (n = 4, 6, 8, 10, 12 at delta = 0.99; n = 4, 6 at delta = 0.9; includes the 254-player game) and Proposition 3 (b = 2, 3 at delta = 0.99 and 0.9): all joint states reached by some public history, exact values, every one-shot deviation of every player; the number of states of each machine; profitable deviations found at delta = 1/2 as a check of the test |
| `finite_checks.py` | 5 s | `results/finite_checks.out` (printed output) | the two inequalities of Lemma 2 for all pairs of output laws on four labels with probabilities in multiples of 1/6 and every modal label (8,736 inequalities); a run of the two-state machines of Proposition 3 for b = 2, ..., 10 bit pairs: the path, every single-bit deviation, joint deviations of a pair and every grab at every phase, and the number of states (57,349 checks); the exact value of the private-draw example of Remark 2 (error 3/320, against 16 states required by Proposition 2(a)) |
| `constants.py` | 1 s | `results/constants.out` (printed output) | the arithmetic behind the constants of Lemma 4 and Theorem 1 at the threshold d = 2^50 (the bound 33, exponents 207/256 and 15/256, the comparisons in Step 5, constants 1/1026 and 2.08) and illustrative values of k and L |

## Notes

- The programs check examples and arithmetic. The lower bound of Theorem 1 for general N rests on the proofs of
  Lemmas 3 and 4 in the paper; the matrix of Lemma 4 is shown to exist by a probabilistic argument, not computed.
- `results/cycle_table.tex` holds the rows of Table 1 as written by `cycle_example.py`; the paper contains the
  same rows.
