# The Computational Limits of Cooperation: State Complexity and the Folk Theorem

Tohid Atashbar. Version 1.0, 16 December 2026. Not yet peer reviewed.
DOI: https://doi.org/10.5281/zenodo.25264146 (all versions). Version 1.0: https://doi.org/10.5281/zenodo.25264147

## What this is

A paper (`paper/state_complexity_folk_theorem.pdf`, with its LaTeX source), the programs behind its exact checks
(`code/`), and their saved outputs (`results/`).

## Summary

How many internal states must each player's strategy have to implement a feasible payoff vector in a repeated
game? The complexity of a strategy is measured by the number of states of a finite machine that carries it out,
not by computing time. Each player uses one machine, which may randomize privately in its actions and its
transitions; all players observe the action profile and a public signal with r equally likely values.

- **Order of the state requirement.** For games with a pure stage Nash equilibrium that gives every player at
  least 1/4 less than the target, and with action sets that may grow with N, the worst-case number of states per
  player needed for a subgame-perfect equilibrium within epsilon of the target is between (1 + ln N/(r
  epsilon^2))/1026 and 2.08 (1 + ln N/(r epsilon^2)), where N is the number of players. This is proved for
  accuracies d^(-1/10) <= epsilon <= 1/32 with d = N - 2, a range that is nonempty exactly when N >= 2^50 + 2;
  the upper bound needs patience 1 - delta <= epsilon/(2L), where L is the number of phases of the schedule.
- **Lower bound by coordination.** The lower bound holds for every discount factor and for every machine
  profile, equilibrium or not. In a game where two coordinators must agree on one of many labels, each
  coordinator's most likely label in each state and signal yields a lottery with at most (states x r) labels
  that approximates the target; a random zero-one payoff matrix defeats all such short lotteries. This needs one
  machine per player with all its states counted: if a player could privately draw one of several machines
  before play and only the size of each were counted, fewer states could suffice for the same accuracy (in an
  example, four per coordinator instead of sixteen).
- **Upper bound by a schedule.** A schedule of sampled pure profiles, indexed by phase and signal and enforced
  by permanent stage Nash punishment, gives an exact subgame-perfect equilibrium of deterministic machines.
- **A finite example.** In a game with 254 players and no public signal (r = 1), any machine profile within
  0.015 of the target needs at least ten states per coordinator, for every discount factor; at discount factor
  0.99 ten states for each coordinator and two for each beneficiary give a subgame-perfect equilibrium, so the
  least number of states per player is exactly ten.
- **Binary actions.** If the label is controlled by pairs of players with two actions each, two states per
  player suffice for patient players.
- **Enforcement.** If the target is close to the average of a deterministic cycle of length K, the standard
  cycle with reversion to the stage equilibrium gives an exact subgame-perfect equilibrium with K + 1 states per
  player.

Limits. The measure is the number of states; computing time and the size of output and transition tables are not
counted. The class requires a common pure stage Nash punishment with margin 1/4, a stronger requirement than
individual rationality. Each player uses one machine and all its states are counted; if machines could be drawn
privately before play and only their individual sizes counted, the lower bound would fail in the example of the
paper (Remark 2). The lower bound uses games whose action sets grow with N, needs very many players (N >= 2^50 +
2) and holds for a range of accuracies; the matrix behind it is shown to exist by a probabilistic argument. The
constants 1/1026 and 2.08 differ by a large factor. The number of states is a cap, not a cost. With binary
actions the worst case is not determined. The lower bound is a constraint on coordination; no lower bound caused
by incentives alone is established. Monitoring is perfect and the players' current private draws are independent
given the past. The paper has a section on its limits, and its last section lists which statements are proved,
which are also checked by exact computation and which are taken from the literature.

## How to run

Python 3.11.0, standard library only (`requirements.txt`). From the repository folder (or from any folder, with
the full paths of the programs):

    python3 -I code/cycle_example.py
    python3 -I code/finite_checks.py
    python3 -I code/spe_checks.py
    python3 -I code/constants.py

(On Windows `py -3 -I` may be used in place of `python3 -I`.) The programs write their outputs to `results/` and
together take about six minutes. `code/README.md` gives the output files, the run time and the statement of the
paper that each program supports. To rebuild the paper: `pdflatex state_complexity_folk_theorem.tex`, three
times, in `paper/`; the reference list is written out in the source, so no bibliography program is needed.

## How this work was carried out

The modeling work in this paper was carried out by the author with the use of two AI systems, Astra 6.3 (OpenAI)
and Claude Fable 5.2 (Anthropic), under the author's direction and step-by-step guidance; see the section of
that name in the paper. The author has read the statements of the results and followed the overall structure of
the proofs, but has not checked every argument line by line. The line-by-line verification was delegated to a
second AI system, Claude Fable 5.2, which checked the arguments separately and corrected them where needed. The
author is responsible for the content and for any errors.

The views expressed are those of the author and do not necessarily represent the views of the IMF, its Executive
Board, or IMF management.

## Licence

Paper, saved outputs and text: CC BY 4.0. Programs: MIT License. See `LICENSE`.

> This repository is part of my **experiments** with [my AI Studio](https://github.com/tatashbar/Economic-Modeling-Studio), using different AI models ([summary of all repositories](https://github.com/tatashbar/tatashbar/blob/main/REPOSITORIES.md)). I choose each problem, suggest how to attack it, and guide the work step by step. I follow the main reasoning, and accept it, reject it, or suggest another way. I usually do not read every line of the texts or the code, except in specific cases. So if you ask me later about a specific line, I will most probably need to go back and read it to refresh my memory. Any errors are mine. The results are not yet peer reviewed.
