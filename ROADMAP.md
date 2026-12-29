# Roadmap

[scipy.stats](https://docs.scipy.org/doc/scipy/reference/stats.html) is the
reference for what a statistics library covers.

## Available today

| Area | Supported | Limits |
| --- | --- | --- |
| Continuous distributions | Normal, log-normal, uniform, exponential, gamma, chi-squared, beta, Student, F, Weibull, Pareto, Cauchy, logistic and Laplace. Unreleased on main: triangular, truncated normal, von Mises and Gumbel | SciPy has about a hundred. Shapes go up to 1e9 |
| Counts | Binomial, Poisson, geometric, negative binomial, hypergeometric | Means up to 1e9 |
| Maximum likelihood fits (unreleased on main) | Normal, exponential, Poisson, gamma and Weibull | Independent observations, equal exposure for counts, fixed zero location for waits and lifetimes |
| Paired observations by group (unreleased on main) | Reject or omit incomplete pairs in rows or nullable columns | One scan per integer group key |
| Summaries | Mean, variance, covariance, correlation, a fitted line, all mergeable | One explaining variable |
| Covariance matrices (unreleased on main) | Stream complete rows, merge batches and query either triangle | Quadratic storage in the number of variables |
| Multivariate normal (unreleased on main) | Log density and seeded draws from covariance or a supplied Cholesky factor | Complete rows, nonsingular models |
| Shape | Quantiles, skewness, kurtosis, trimmed, weighted, geometric and harmonic means, median deviation, histograms | |
| Planning (unreleased on main) | Power and minimum sample size for a two-sided z test | Two independent normal arms of equal size, known common variance |
| Pairwise contrasts (unreleased on main) | Pooled t tests, Holm probabilities and Bonferroni intervals | Independent normal groups with a common variance |
| Tests of means and variances | t for one sample, pairs and two samples, F, analysis of variance | |
| Exact Mann-Whitney (unreleased on main) | All assignments with fixed group sizes, inclusive tails | Up to 16 distinct values across two nonempty samples |
| Independent label permutations (unreleased on main) | Exact difference of means with fixed group sizes and ties | Two nonempty groups, up to 16 observations total |
| Sampled assignments (unreleased on main) | Seeded label permutations and sign flips with a corrected probability | Difference of means and paired mean |
| Paired sign flips (unreleased on main) | Exact one-sided and two-sided tests of the mean, including zeros and ties | Up to 16 finite differences |
| Exact signed ranks (unreleased on main) | All sign assignments, inclusive tails | 1 to 16 nonzero differences without tied magnitudes |
| Kendall tau-b (unreleased on main) | Coefficient with ties, exact untied inference and a normal approximation with ties | Quadratic pair counting, exact test for 2 to 8 rows |
| Shapiro–Wilk (unreleased on main) | W and a lower-tail probability | 3 to 5000 observations, approximate above 3 |
| Anderson–Darling (unreleased on main) | Fitted normal with five approximate critical values | 20 to 1024 observations |
| Tests of order | Ranks, Spearman, Mann-Whitney, Wilcoxon, Kruskal-Wallis, Kolmogorov-Smirnov | Probabilities are approximations for larger samples |
| Tests of counts | Chi-squared for fit and independence, binomial, Poisson, Fisher, signs | Fisher supports 2 × 2 tables. Unreleased main also supports [2 × 3 and 3 × 2](examples/fisher_2x3.rt) with checked integer weights. [Small rectangular tables](API.md#fisher-test-for-small-rectangular-tables-unreleased-on-main) allow 2 to 16 rows and columns, up to 255 observations per row and 65,536 candidate states. |
| Multiple tests (unreleased on main) | Bonferroni, Holm and Benjamini-Hochberg adjusted p-values | One family at a time |
| Bootstrap callbacks (unreleased on main) | Percentile intervals for measurements, pairs and typed rows | Rows must be copyable and scores finite |
| Intervals | Mean, difference, variance, proportion, correlation, bootstrap of the mean | |
| Density | Scalar smoothing and, on unreleased main, multivariate Gaussian kernels on query blocks | Supply the bandwidth covariance for vector data |
| Random numbers | Every distribution, permutations, choices, resamples | Not for secrets |

## Next

1. Exact rank tests with tied values.
2. Sample sizes for tests with estimated variances.
3. Dense covariance export and further matrix adapters, with [Linear Algebra](https://github.com/alexvresearch/rattle-linear-algebra).
4. Multivariate and noncentral distributions, for power and joint samples.
5. A comparison with SciPy's speed.
