# Screening A/B experiments

[Latest comparison · Beta probabilities in Welch tests](workload-tuning.md)

[Previous comparison · Welch tests across experiment panels](workload-followup.md)

[First optimization and replay instructions](workload-optimization.md).
The measurements below describe the [earlier implementation](https://github.com/alexvresearch/rattle-statistics/tree/cd0eed2ba6298e12806a15e6b90f1da8dd3804d7).

A product team reviews 24 independent experiments with 192 standardized
metrics each. The screen flags changes in either direction. Each experiment
is its own family of hypotheses, so the screen makes no claim about the
false discovery rate across all 24 experiments together.

Each metric has 128 variant and 96 control observations. NumPy generates
1,032,192 independent noise draws with seed 7019. Controls are standard
normal. Each variant metric has a standard deviation drawn uniformly from
0.75 to 1.5 and a mean of −0.65, 0 or +0.65 with probabilities 10%, 80%
and 10%. Both sides read the same little-endian binary64 file. This
synthetic task omits missing data, correlated metrics and repeated looks.

For each metric, Rattle computes sample moments and a two-sided Welch
test (variant minus control). SciPy uses a single vectorized
[`ttest_ind`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html)
with unequal variances on the observation axis. Rattle applies
`benjamini_hochberg` per experiment and SciPy applies
[`false_discovery_control`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.false_discovery_control.html)
with `method="bh"` on the metric axis. Both flag adjusted p ≤ 0.05.

The timer measures nanoseconds for the entire screen, from loaded samples
through all 4,608 decisions, after one untimed screen. It excludes fixture
generation, loading, serialization and checking. The checker compares
every t statistic, degree of freedom, raw p and adjusted p in input order.
A relative tolerance of 1e-9 plus an absolute 1e-14 allows for differences
in floating-point reductions and Student tail evaluation near zero. All
values must be finite, probabilities must lie in [0, 1] and decisions must
agree exactly.

## Local measurements

| Implementation | Median (ms) | Min–max (ms) |
| --- | ---: | ---: |
| Rattle | 19.222 | 18.902–19.648 |
| SciPy 1.18.1 | 7.158 | 6.417–7.790 |

Both approaches flagged the same 962 metrics after the correction.

[All seven pairs and source hashes](workload.json) · [Rattle program](workload.rt) · [Reference and checks](workload.py) · [Timing driver](measure.py)

Measured on 27 December 2026 using [library revision 4d60af9](https://github.com/alexvresearch/rattle-statistics/tree/4d60af93fffc040cae65f6731f774d6b526d1d7d).
An Apple M4 Pro ran Linux x86-64 containers under translation in an eight-vCPU
ARM Linux VM. These timings describe this workload and environment. Native
hardware, other inputs and different compiler settings can change the result.

The driver checks a preliminary pair and rejects missing, extra and malformed
output. It then runs seven pairs in fresh processes with one warm-up per side,
alternating which side goes first. Every pair must pass the output checks.
The library proof build ran separately. The timed program uses `-O3` and
`--unproved`. The timing harness and comparison are runtime checks.

## Reproduce the comparison

Use a Linux x86-64 environment with Python 3.12 and the repository’s usual build prerequisites. From the repository root run

```sh
set -e
mkdir -p .work/bench
python3.12 -m venv .work/bench/venv
.work/bench/venv/bin/python -m pip install numpy==2.5.5 scipy==1.18.1
./run build-workload > .work/bench/workload
chmod +x .work/bench/workload
.work/bench/venv/bin/python -B benches/measure.py .work/bench/workload
```

Append `--smoke` to the last command for a single correctness check.
