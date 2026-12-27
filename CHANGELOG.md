# Changelog

## Unreleased on main

- Adjust a family of p-values with `ranks::bonferroni`, `ranks::holm` or
  `ranks::benjamini_hochberg`. Results stay in input order.

## 0.1.0

The first release.

- 14 continuous distributions and 5 of counts, with densities, tails, quantiles,
  moments and draws.
- The gamma, beta and error functions behind them.
- A random generator with a seed, permutations, choices and resamples.
- Tests of means, variances, correlations, ranks, whole distributions and counts.
- Intervals for means, differences, variances, proportions and correlations.
- Shapes, robust means, histograms and smooth densities.
- Every function has a proved contract, and is proved to end.

What was on `main` before is still there and works the same. `Error` has three
new cases.
