"""Independent forecasts using SciPy's standardized triangular distribution."""
from scipy.stats import triang

for mode in [2, 4, 10]:
    law = triang((mode-2)/8, loc=2, scale=8)
    print(mode, law.mean(), law.var(), law.pdf(mode))
    for x in [3, 7]:
        print(x, law.pdf(x), law.cdf(x), law.sf(x))
    print(law.ppf(.1), law.isf(.1))
