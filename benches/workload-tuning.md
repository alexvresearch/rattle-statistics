# Beta probabilities in Welch tests

The two-sided Welch test uses the beta function to compute its p-value.
The continued fraction now keeps its intermediate results in `Number`.
This removes conversions at each arithmetic operation while preserving
rounding order, the guard near zero and the stopping rule.

Both runs use the [same workload](workload.md). Each row gives the median
and range of seven rounds. The last column shows the change in the Rattle
median from the [previous revision](https://github.com/alexvresearch/rattle-statistics/tree/d169fc945d3799d0b89fb6956ec8bf949563495c).

| Run | Before (ms) | After (ms) | SciPy (ms) | Reduction |
| --- | ---: | ---: | ---: | ---: |
| First | 7.194 (7.122–7.411) | 6.816 (6.782–7.337) | 7.492 (6.627–8.139) | 5.3% |
| Repeat | 7.245 (7.154–7.453) | 6.880 (6.859–6.964) | 7.018 (6.732–7.689) | 5.0% |

The revised build was faster than the previous one in 14 of 14 paired rounds.

[Samples, checks and binary hashes](workload-tuning.json) · [Driver](revisions.py)

The revised median was below SciPy 1.18.1 in both runs, but the timing
ranges overlap in both. These measurements give no clear winner against
SciPy. All 4,608 comparisons and the same 962 discoveries passed the
reference checks. The [beta tests](../tests/special.rt) cover an arcsine
probability and a tiny upper tail that stays positive when the lower
probability rounds to one. The proof checks the same specification.

## Reproduction

Follow the [build and replay instructions](workload-optimization.md#how-to-repeat-the-run)
in this checkout. Substitute `git archive d169fc945d3799d0b89fb6956ec8bf949563495c`
for the original archive command and build the second binary from this checkout.

On 27 December 2026 we ran translated x86-64 Linux containers on an Apple
M4 Pro with eight virtual CPUs. The driver rotates all three programs in
fresh processes, warms them up and excludes one preliminary round per run.
Each round checks both Rattle outputs for equality and checks the reference
result. The proofs ran separately from the `-O3 --unproved` timing builds.
These measurements describe this machine and workload.
