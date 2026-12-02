# Tiny Checkers — 4,094-byte Python checkers engine: alpha-beta + transposition table + killers + history, iterative deepening to a fixed 12,000-node budget, capture quiescence, house-style piece-square eval, quiet-draw aware

[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/crisdion3006/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/crisdion3006/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

Entry for the [make.fun bounty](https://make.fun/bounty/tiny-checkers-01-run-20261201)
"The strongest checkers engine in 4 KB of Python" (`tiny-checkers-01-run-20261201`).

## What is inside

- `main.py` (4,094 bytes) — the whole engine, Python 3.13 standard library only.
  Bitboard move generation (compulsory captures, multi-jumps, crowning ends the
  move), negamax alpha-beta with iterative deepening under a fixed 12,000-node
  budget per move, transposition table, killer moves, history heuristic,
  capture quiescence past the search depth, and an evaluation of material
  (man 100, king 130) plus piece-square terms and a trade bonus as pieces come
  off. It tracks the 40-ply no-capture draw and scores it 0 inside the search.
- No clock is read anywhere: every move is a fixed node budget, so a replay
  plays the same game. No model calls, no other files read.
- It talks to the trial env at `MAKEFUN_ENV_URL` only (`/game`, `/move`).

## Tests run before submitting

- Move generation checked against the kit referee's own perft from the start
  position: 7, 49, 302, 1469, 7361, 36768 for depths 1–6 — exact match.
- Self-play vs a fixed-depth-6 alpha-beta proxy of the house search:
  2 wins, 3 draws, 1 loss in 6 games, about 260 ms a move.
- Graded locally with the kit (`grade-local --driver process`, practice
  trial-0); see the practice board for the live score.

## License

MIT — see [LICENSE](LICENSE).
