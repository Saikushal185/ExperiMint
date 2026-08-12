"""Sequential testing via a mixture SPRT (always-valid p-values).

For a stream of mean-zero-under-null observations ``z_i ~ N(mu, sigma^2)`` we test
H0: mu = 0 against a normal mixture alternative ``mu ~ N(0, tau^2)``. The mixture
likelihood ratio after ``n`` observations is

    Lambda_n = sqrt(sigma^2 / (sigma^2 + n*tau^2))
               * exp( tau^2 * S_n^2 / (2*sigma^2*(sigma^2 + n*tau^2)) )

with ``S_n = sum z_i``. The always-valid p-value is ``min(1, 1/Lambda_n)`` taken as
a running minimum; by Ville's inequality ``P(inf_n p_n <= alpha) <= alpha`` under
H0, so it is safe to peek/stop at any time.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def always_valid_pvalues(z: np.ndarray, sigma2: float, tau2: float) -> np.ndarray:
    """Running-minimum always-valid p-values for testing E[z] = 0."""
    z = np.asarray(z, dtype=float)
    n = np.arange(1, len(z) + 1)
    s = np.cumsum(z)
    denom = sigma2 + n * tau2
    log_lambda = 0.5 * np.log(sigma2 / denom) + tau2 * s**2 / (2 * sigma2 * denom)
    p = np.minimum(1.0, np.exp(-log_lambda))
    return np.minimum.accumulate(p)


@dataclass
class SequentialResult:
    p_values: np.ndarray          # running-min always-valid p-value path
    reject: bool
    stopping_step: int | None     # first index (1-based) where p <= alpha, else None
    final_p: float


def sequential_test_ab(
    values_a: np.ndarray, values_b: np.ndarray, tau: float = 0.05, alpha: float = 0.05,
) -> SequentialResult:
    """Always-valid test of mean(B) - mean(A) = 0 by pairing the two streams."""
    a = np.asarray(values_a, dtype=float)
    b = np.asarray(values_b, dtype=float)
    m = min(len(a), len(b))
    z = b[:m] - a[:m]
    sigma2 = a.var(ddof=1) + b.var(ddof=1)
    sigma2 = max(sigma2, 1e-12)
    p = always_valid_pvalues(z, sigma2, tau**2)
    crossings = np.where(p <= alpha)[0]
    stop = int(crossings[0] + 1) if len(crossings) else None
    return SequentialResult(p_values=p, reject=stop is not None, stopping_step=stop,
                            final_p=float(p[-1]))
