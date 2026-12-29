# From paired measurements to a joint normal law

This unreleased example merges two batches of two measurements. The four
rows have zero mean and population covariance `[[1, 1], [1, 2]]`. Run it
from the Statistics checkout with a local copy of
[Linear Algebra](https://github.com/alexvresearch/rattle-linear-algebra/tree/76855ed7baf02e1182f51e366c855270e6f026d5).

```sh
sh examples/linear-algebra/run.sh ../rattle-linear-algebra
```

[The example](main.rt) fills a row-major matrix by asking for each covariance
with `ddof = 0`. Use 1 for sample covariance and handle `Ok(None)` when the
count does not exceed the divisor. Both index orders read one stored value.
That symmetry matters because Linear Algebra reads only the lower triangle.
For an arbitrary input matrix, use `MultivariateNormal::new` to check both
halves before factoring.

The same Cholesky factor solves a linear system and supplies the rows for
`MultivariateNormal::from_cholesky`. The example checks a joint log density
at [1, 2] and a correlated draw against two seeded standard normals.
This is a runtime integration check. The Statistics contracts for the
supplied factor start with its entries.
