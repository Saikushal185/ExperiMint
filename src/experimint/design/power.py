"""Power and sample-size calculations for proportions and means.

All formulas use the normal approximation. For a two-sided test at level ``alpha``
the critical value uses ``alpha/2``; one-sided tests use ``alpha``.
"""

from __future__ import annotations

import math
from typing import Literal

from scipy.stats import norm

Alternative = Literal["two-sided", "larger", "smaller"]


def _z_alpha(alpha: float, alternative: Alternative) -> float:
    a = alpha / 2 if alternative == "two-sided" else alpha
    return norm.ppf(1 - a)


def _z_beta(power: float) -> float:
    return norm.ppf(power)


# --- proportions ---------------------------------------------------------
def sample_size_proportions(
    p1: float, p2: float, alpha: float = 0.05, power: float = 0.80,
    alternative: Alternative = "two-sided",
) -> int:
    """Required sample size *per group* to detect p1 vs p2."""
    if p1 == p2:
        raise ValueError("p1 and p2 must differ.")
    pbar = (p1 + p2) / 2
    za, zb = _z_alpha(alpha, alternative), _z_beta(power)
    num = za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    n = (num**2) / ((p2 - p1) ** 2)
    return math.ceil(n)


def power_proportions(
    p1: float, p2: float, n: int, alpha: float = 0.05, alternative: Alternative = "two-sided",
) -> float:
    """Achieved power for ``n`` per group."""
    pbar = (p1 + p2) / 2
    za = _z_alpha(alpha, alternative)
    se_pooled = math.sqrt(2 * pbar * (1 - pbar) / n)
    se_unpooled = math.sqrt((p1 * (1 - p1) + p2 * (1 - p2)) / n)
    return float(norm.cdf((abs(p2 - p1) - za * se_pooled) / se_unpooled))


# --- means ---------------------------------------------------------------
def sample_size_means(
    delta: float, std: float, alpha: float = 0.05, power: float = 0.80,
    alternative: Alternative = "two-sided",
) -> int:
    """Required sample size *per group* to detect a mean difference ``delta``."""
    if delta == 0:
        raise ValueError("delta must be non-zero.")
    za, zb = _z_alpha(alpha, alternative), _z_beta(power)
    n = ((za + zb) ** 2) * 2 * std**2 / (delta**2)
    return math.ceil(n)


def power_means(
    delta: float, std: float, n: int, alpha: float = 0.05, alternative: Alternative = "two-sided",
) -> float:
    za = _z_alpha(alpha, alternative)
    se = math.sqrt(2 * std**2 / n)
    return float(norm.cdf(abs(delta) / se - za))
