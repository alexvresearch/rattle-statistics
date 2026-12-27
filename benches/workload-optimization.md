# Screening A/B experiments

[Latest comparison · Beta probabilities in Welch tests](workload-tuning.md)

[Previous comparison · Welch tests across experiment panels](workload-followup.md)

Reducing work per observation cut median screening time by **57.9%** in this run.
The [workload](workload.md) and reference use the same inputs, timing boundaries
and accuracy checks as the [previous comparison](https://github.com/alexvresearch/rattle-statistics/tree/cd0eed2ba6298e12806a15e6b90f1da8dd3804d7/benches/workload.md).

| Implementation | Median (ms) | Range (ms) |
| --- | ---: | ---: |
| Rattle before | 18.856 | 18.497–19.075 |
| Rattle after | 7.937 | 7.711–8.063 |
| SciPy | 7.280 | 6.177–7.563 |

[Seven rounds and binary hashes](workload-optimization.json) · [Timing driver](revisions.py)

## What changed

The cost was in collecting the samples for each test. Inlining the merge
and pooling functions lets the compiler specialize them for a single
observation. Counts through 4,294,967,295 now take a shorter conversion
to floating point. Larger counts still use the full-width conversion.
The order of operations and the Welch and Benjamini–Hochberg algorithms
are unchanged.

Both versions produced identical output. The SciPy comparison checked
all 4,608 metrics and the same 962 discoveries. SciPy still finished
sooner. The Statistics proof passed, along with the six runtime suites,
including extreme scales, cancellation and counts through `usize::MAX`.

## How to repeat the run

Measured on 27 December 2026 on an Apple M4 Pro with eight virtual CPUs
in an ARM Linux VM running translated Linux x86-64 containers. Native
results may differ. The harness checks one preliminary round, then runs
seven rounds in fresh processes with a warm-up per program. It rotates
the order and reverses direction after each cycle. Each round must pass
the original peer checks and produce identical output across revisions,
excluding the timer. Only the application work inside each timer counts.
The Rattle programs use `-O3 --unproved`. Proof checks run separately.

From a checkout of this revision with the [usual prerequisites](workload.md#reproduce-the-comparison),
build [the previous version](https://github.com/alexvresearch/rattle-statistics/tree/cd0eed2ba6298e12806a15e6b90f1da8dd3804d7) in a temporary folder. The first
binary must match the previous benchmark's SHA-256 to reproduce this exact
build. Different compilers or build environments can change that hash.

```sh
set -e
mkdir -p .work/bench
python3.12 -m venv .work/bench/venv
.work/bench/venv/bin/python -m pip install numpy==2.5.5 scipy==1.18.1
before=$(mktemp -d)
git archive cd0eed2ba6298e12806a15e6b90f1da8dd3804d7 | tar -xf - -C "$before"
(cd "$before" && ./run build-workload) > .work/bench/before
./run build-workload > .work/bench/after
chmod +x .work/bench/before .work/bench/after
.work/bench/venv/bin/python -B benches/revisions.py .work/bench/before .work/bench/after
```
