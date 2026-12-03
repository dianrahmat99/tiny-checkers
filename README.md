# Tiny Checkers — 4,028-byte Python checkers engine: alpha-beta + transposition table + killers + history, iterative deepening to a fixed 14,000-node budget, capture quiescence, house-style piece-square eval, quiet-draw aware

[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/dianrahmat99/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/dianrahmat99/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

Entry for the [make.fun bounty](https://make.fun/bounty/tiny-checkers-01-run-20261201)
"The strongest checkers engine in 4 KB of Python" (`tiny-checkers-01-run-20261201`).

## What is inside

- `main.py` (4,028 bytes) — the whole engine, Python 3.13 standard library only.
  Bitboard move generation (compulsory captures, multi-jumps, crowning ends the
  move), negamax alpha-beta with iterative deepening under a fixed 14,000-node
  budget per move, transposition table, killer moves, history heuristic,
  capture quiescence past the search depth, and an evaluation of material
  (man 100, king 150) plus piece-square terms and a trade bonus as pieces come
  off. It tracks the 40-ply no-capture draw and scores it 0 inside the search.
- No clock is read anywhere: every move is a fixed node budget, so a replay
  plays the same game. No model calls, no other files read.
- It talks to the trial env at `MAKEFUN_ENV_URL` only (`/game`, `/move`).

## Tests run before submitting

- Move generation checked against the kit referee's own perft from the start
  position: 7, 49, 302, 1469, 7361, 36768 for depths 1–6 — exact match.
- Self-play: king 150 vs king 130 (same search) won 1, drew 9, lost 0 in
  10 games; king 160 the same 1/9/0. Fixed-depth-6 proxy of the house search:
  2 wins, 3 draws, 1 loss in 6 games, about 165 ms a move.
- Graded locally with the kit (`grade-local --driver process`): mean Elo 1198
  over practice trials 0–2 (1241, 1194, 1158; 90% interval 1127–1268),
  about 3.7 wins / 15.7 draws / 4.7 losses per 24-game trial, every trial
  finished and its replay matched byte for byte (deterministic). Trial-0
  alone scored Elo 1221 (2 wins, 18 draws, 4 losses, 645 plies to spare) in
  263.9 s of the 360 s clock. The earlier 12,000-node build scored Elo 1183
  on the same trial.

## License

MIT — see [LICENSE](LICENSE).
