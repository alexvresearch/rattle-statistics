# Welch tests across experiment panels

[Latest comparison · Beta probabilities in Welch tests](workload-tuning.md)

The median time for the [same workload](workload.md) fell **9.2%**
from the [first change](workload-optimization.md). A second comparison with
the original version measured a **62.2%** reduction in total.
Each row is a separate seven-round run with its own peer measurements.
Values show the median and range. Compare within a row.

| Baseline | Baseline (ms) | Current (ms) | SciPy (ms) |
| --- | ---: | ---: | ---: |
| [First change](https://github.com/alexvresearch/rattle-statistics/tree/2392d414bbd0ba114d473999b320fe5a227016f7) | 7.906 (7.813–8.100) | 7.176 (7.013–7.854) | 6.488 (6.376–7.582) |
| [Original](https://github.com/alexvresearch/rattle-statistics/tree/cd0eed2ba6298e12806a15e6b90f1da8dd3804d7) | 19.183 (18.956–19.623) | 7.245 (7.145–7.435) | 6.863 (6.593–8.590) |

[Samples, executable hashes and checks](workload-followup.json) · [Driver](revisions.py)

## What changed

The Welch test reaches the beta function through the Student distribution.
Inlining that path lets the compiler specialize the constant half parameter
and remove calls. The formulas, number of tests and multiple-testing
adjustment are unchanged. The workload binary grew from 205,816 to
209,752 bytes on this build.

All 4,608 results matched the reference checks, including the same 962
discoveries. The two Rattle builds printed identical output in every round.
The [regression tests](../tests/hypotheses.rt) also check that exchanging
the samples changes the sign of the statistic while preserving degrees of
freedom and the two-sided probability. Comparing a sample to itself gives
a probability of one.

The new version took less time than the first change in each of the seven
paired rounds, although the two full timing ranges overlap. The SciPy
range also overlaps the new Rattle range in that comparison. These local
numbers do not establish a consistent advantage over SciPy.

## Reproduce

Follow the [first comparison](workload-optimization.md#how-to-repeat-the-run)
from this checkout. For the first row, use `git archive 2392d414bbd0ba114d473999b320fe5a227016f7`
in place of the previous archive command. The second row uses that earlier
command unchanged. In both cases build the current binary here. The driver
rotates each version and the peer in fresh processes, excludes one preliminary
round and warms up every program. Both Rattle versions must produce identical
results, and the original peer checks must pass in every round.

Measured on 27 December 2026 in translated x86-64 Linux containers on an
Apple M4 Pro with eight virtual CPUs. The library proofs ran separately
from the `-O3 --unproved` benchmark builds. These are local results.
