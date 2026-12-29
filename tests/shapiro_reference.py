"""Regenerate shapiro.rt fixtures using SciPy on unscaled representatives.

A positive scale, a reflection and a translation preserve W. Test extreme
magnitudes in Rattle against the corresponding ordinary SciPy samples.
"""
from scipy.stats import shapiro

samples = [
    [2, 0, 1], [4, 0, 1], [0, 1, 1],
    [4, 2, 1, 1], [1, 0, 0, 0, 0], [2, -1, 1, 0, -2, 4],
    [-2, -1, -.75, -.5, -.25, 0, .25, .5, .75, 1, 2],
    [*range(11), 21.04], [*range(11), 21.05], [*range(11), 25],
    [0]*12 + [1]*8, list(range(5000)),
]
for sample in samples:
    w, p = shapiro(sample)
    print(len(sample), float(w), float(p))
