# Changelog

## 0.2.1

- Fix understated p-values when equal mean differences round differently in
  `exact::permutation_mean` and `exact::sampled_permutation_mean`. Both tests
  now include ties within 100 times binary64 machine epsilon relative to
  the observed difference. Users of 0.2.0 should rerun these tests.
- Check every split of the regression data through eight observations
  against integer tail counts, including unequal group sizes.

## 0.2.0

- Compare small rectangular count tables with `exact::fisher_table`.
  It reports the number of feasible tables, checked integer weights and
  a two-sided probability. The search stops before enumeration if the
  table would require more than 65,536 candidate states.

- Test normality for 3 to 5000 observations with `normality::shapiro_wilk`
  and read the lower-tail probability alongside W.

- Test a fitted normal distribution with `normality::anderson_darling` and
  compare A² against five sample-size adjusted critical values.

- Evaluate blocks of joint density estimates with `GaussianKernel` and a
  supplied covariance bandwidth, reusing the factor across queries.

- Evaluate joint log densities and draw correlated vectors with
  `MultivariateNormal` from a covariance matrix or a Cholesky factor.

- Compare three groups on a binary outcome with `exact::fisher_2x3`.
  The result includes the number of feasible tables and the integer
  counts used to compute the two-sided p-value.

- Merge nullable batches by signed group key with `panel::merge_columns` and
  adjust correlation tests in request order with `panel::holm_correlations`.

- Merge complete rows with `Covariance` and query either half of the sample
  or population covariance matrix by variable index.

- Use a normal law between two limits with `Distribution::truncated_normal`,
  angles with `Distribution::von_mises` and yearly maxima with
  `Distribution::gumbel`.
- Test a difference of means or a paired mean on samples of any size with
  `exact::sampled_permutation_mean` and `exact::sampled_sign_flip_mean`.
- Test Kendall's tau-b on tied or longer rankings with `ranks::kendall_test`.

- Forecast bounded values with `Distribution::triangular(low, mode, high)`,
  including endpoint modes, inverse tails and seeded samples.
- Measure rank agreement with `ranks::kendall_tau_b`, including ties.
  Use `exact::kendall` for two to eight untied rows.
- Test the difference of two means with `exact::permutation_mean`. Keep
  the original group sizes and count every tied observation separately.
- Compare all pairs after one-way ANOVA with `hypothesis::contrasts` and
  `holm_contrasts`. Each pair uses the same pooled residual variance.
- Fit a zero-location gamma law with `fit::gamma`. The result includes shape,
  scale, a signed score and the fitted distribution.
- Plan a two-sided z test with `planning::MeanTest`. Compute power and find
  the smallest equal arm sizes given a known common variance and a cap.
- Fit a zero-location Weibull law to positive lifetimes with `fit::weibull`.
  Inspect the fitted shape, scale and signed score residual.

- Run `exact::sign_flip_mean` on up to 16 paired differences. Every sign
  assignment counts, including those that give identical means.

- Use `intervals::bootstrap_by` for a statistic of a finite sample or
  `intervals::bootstrap_rows` to resample complete rows of a copyable type.

- Compare two independent samples with `exact::mann_whitney` when all values
  are distinct and the two samples together have at most 16 observations.
  `ranks::rank_sum_test` keeps its approximation.
- Use `exact::wilcoxon` for 1 to 16 finite, nonzero paired differences with
  distinct magnitudes. `ranks::signed_rank_test` keeps its approximation.

- Resample whole pairs and supply a statistic to `intervals::paired_bootstrap`.
  A failed statistic stops the run after that sample.
- Pass three nullable columns directly to `panel::column_pairs`. Group keys
  remain signed integers and unequal lengths return `Error::LengthMismatch`.
- Summarize matching rows with `panel::pairs`. Choose whether to reject
  incomplete measurements or omit both coordinates.
- Fit normal, exponential and Poisson laws by maximum likelihood with
  `fit::normal`, `fit::exponential` and `fit::poisson`.

- Keep intermediate values in the beta continued fraction in the same
  floating-point type. This reduces conversions during Welch tests.

- Adjust a family of p-values with `ranks::bonferroni`, `ranks::holm` or
  `ranks::benjamini_hochberg`. Results stay in input order.
- Inline the merge and pooling steps in `describe::moments` so the compiler
  can specialize them for one observation at a time. Use a narrower conversion
  for counts that fit in 32 bits. Rounding order and count limits are unchanged.
- Inline the Welch test and its probability calculations so the compiler
  can specialize the beta function for Student's fixed half parameter.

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
