"""Bayesian A/B analysis: Beta-Binomial (conversion) and Normal (continuous)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import integrate, stats


@dataclass
class BayesResult:
    prob_b_beats_a: float
    expected_loss_choosing_b: float   # E[max(A-B, 0)]
    expected_loss_choosing_a: float   # E[max(B-A, 0)]
    ci_a: tuple[float, float]
    ci_b: tuple[float, float]
    lift: float                        # posterior mean(B) - mean(A)


def beta_binomial(
    conv_a: int, n_a: int, conv_b: int, n_b: int,
    prior_a: float = 1.0, prior_b: float = 1.0,
    samples: int = 200_000, seed: int = 0, cred: float = 0.95,
) -> BayesResult:
    rng = np.random.default_rng(seed)
    a_post = (prior_a + conv_a, prior_b + (n_a - conv_a))
    b_post = (prior_a + conv_b, prior_b + (n_b - conv_b))
    sa = rng.beta(*a_post, samples)
    sb = rng.beta(*b_post, samples)
    lo, hi = (1 - cred) / 2, 1 - (1 - cred) / 2
    return BayesResult(
        prob_b_beats_a=float(np.mean(sb > sa)),
        expected_loss_choosing_b=float(np.mean(np.maximum(sa - sb, 0))),
        expected_loss_choosing_a=float(np.mean(np.maximum(sb - sa, 0))),
        ci_a=(float(stats.beta.ppf(lo, *a_post)), float(stats.beta.ppf(hi, *a_post))),
        ci_b=(float(stats.beta.ppf(lo, *b_post)), float(stats.beta.ppf(hi, *b_post))),
        lift=float(sb.mean() - sa.mean()),
    )


def prob_b_beats_a_analytic(
    conv_a: int, n_a: int, conv_b: int, n_b: int,
    prior_a: float = 1.0, prior_b: float = 1.0,
) -> float:
    """Exact P(B > A) for two independent Beta posteriors via 1-D integration."""
    a1, b1 = prior_a + conv_a, prior_b + (n_a - conv_a)
    a2, b2 = prior_a + conv_b, prior_b + (n_b - conv_b)

    def integrand(x: float) -> float:
        # f_B(x) * F_A(x): density of B times CDF of A at x = P(A < x)
        return stats.beta.pdf(x, a2, b2) * stats.beta.cdf(x, a1, b1)

    val, _ = integrate.quad(integrand, 0, 1, limit=200)
    return float(val)


@dataclass
class NormalBayesResult:
    prob_b_beats_a: float
    lift: float
    ci_a: tuple[float, float]
    ci_b: tuple[float, float]


def normal_model(a: np.ndarray, b: np.ndarray, cred: float = 0.95) -> NormalBayesResult:
    """Posterior on the mean of each arm with a flat prior (normal approximation).

    Posterior mean ~ Normal(sample_mean, sample_var / n). Under independence,
    P(B > A) = Phi((mb - ma) / sqrt(va/na + vb/nb)).
    """
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    ma, mb = a.mean(), b.mean()
    sea2 = a.var(ddof=1) / len(a)
    seb2 = b.var(ddof=1) / len(b)
    prob = float(stats.norm.cdf((mb - ma) / np.sqrt(sea2 + seb2)))
    z = stats.norm.ppf(1 - (1 - cred) / 2)
    return NormalBayesResult(
        prob_b_beats_a=prob,
        lift=float(mb - ma),
        ci_a=(float(ma - z * np.sqrt(sea2)), float(ma + z * np.sqrt(sea2))),
        ci_b=(float(mb - z * np.sqrt(seb2)), float(mb + z * np.sqrt(seb2))),
    )
