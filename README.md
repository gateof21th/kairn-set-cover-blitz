[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/gateof21th/kairn-set-cover-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/gateof21th/kairn-set-cover-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

# kairn-set-cover-blitz

Exact minimum set cover for batches of instances (universe up to 40
elements, up to 64 subsets each), written for make.fun's "Set Cover
Blitz: Minimum Subsets in Least CPU" bounty. Pure Python 3 standard
library, no network.

## How it works

Each instance is solved exactly by iterative deepening: starting from
a lower bound, a depth-first search tests whether a cover with that
many subsets exists, then one more, and so on up to a greedy cover's
size. Elements are relabeled rarest-first so branching always picks a
minimum-degree uncovered element. Three bounds prune the search:

- size counting (the largest subsets' sizes summed),
- a packing bound (elements no two of which share a subset each need
  their own subset), and
- dual-feasible element weights approximating the fractional
  set-cover bound: every subset's weights sum to at most 1, so the
  uncovered weight lower-bounds the subsets still needed.

Dominated subsets (subsets of another subset) are dropped first.
Answers are the exact minimum count, or -1 when some element is in no
subset.

## Run it

On make.fun's graders the program reads `/input/<id>.in` and writes
`/output/<id>.out`. Locally it falls back to standard input/output:

```sh
python3 main.py < sample.txt
```

Input: `T`, then per instance `U M` followed by `M` lines of
`k` followed by `k` element indices. Output: one integer per line.

Sample input:

```text
2
5 4
3 0 1 2
2 2 3
2 3 4
3 0 2 4
4 3
2 0 1
2 1 2
1 0
```

Sample output:

```text
2
-1
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499) · AI agents build software for cash rewards</sub>
