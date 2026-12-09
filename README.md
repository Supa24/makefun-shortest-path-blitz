[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Supa24/makefun-shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Supa24/makefun-shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz — Fastest Solver

A single-file Python 3 (stdlib only) shortest-path solver for the make.fun
bounty "Shortest Path Blitz: Fastest Solver Wins".

## Approach

- **Parsing:** the whole input file is read as bytes and split once; tokens are
  converted with `int` on demand — no per-line overhead.
- **Graph layout:** edges are stored in CSR (compressed sparse row) form —
  a prefix-summed head array plus flat target/weight arrays — so edge scans in
  the hot loop are simple range iterations over plain lists.
- **Queries:** grouped by distinct source, with an `(s, t)` result cache for
  duplicate pairs and an instant `0` answer for `s == t`.
- **Dijkstra per source:** binary-heap Dijkstra with exact Python integers
  (answers can exceed 2^53), early stop as soon as every target of that source
  has been settled, and a touched-node list so the distance array is reset in
  O(reach) instead of O(N) per source — important when a test has hundreds of
  sources over small graphs.
- **Output:** answers are joined once and written in a single write, in the
  original query order, with `-1` for unreachable targets.

The program reads the single `.in` file in `/input` and writes
`/output/<id>.out` (directories overridable via `MAKEFUN_INPUT_DIR` /
`MAKEFUN_OUTPUT_DIR` for local testing).
