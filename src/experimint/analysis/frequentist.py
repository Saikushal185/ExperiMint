"""Frequentist two-sample tests and multiple-comparison corrections."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

import numpy as np
from scipy import stats

Alternative = Literal["two-sided", "larger", "smaller"]


@dataclass
class TestResult:
    statistic: float
    p_value: float
    effect: float          # difference (b - a)
    effect_size: float     # Cohen's h (proportions) or d (means)
    ci_low: float
    ci_high: float


def _two_sided_p(z: float) -> float:
    return float(2 * stats.norm.sf(abs(z)))


def _p_from_z(z: float, alternative: Alternative) -> float:
    if alternative == "two-sided":
        return _two_sided_p(z)
    if alternative == "larger":
        return float(stats.norm.sf(z))
    return float(stats.norm.cdf(z))


def two_proportion_ztest(
    conv_a: int, n_a: int, conv_b: int, n_b: int,
    alpha: float = 0.05, alternative: Alternative = "two-sided",
) -> TestResult:
    pa, pb = conv_a / n_a, conv_b / n_b
    p_pool = (conv_a + conv_b) / (n_a + n_b)
    se_pool = math.sqrt(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b))
    z = (pb - pa) / se_pool if se_pool > 0 else 0.0
    p = _p_from_z(z, alternative)

    se_unpooled = math.sqrt(pa * (1 - pa) / n_a + pb * (1 - pb) / n_b)
    zc = stats.norm.ppf(1 - alpha / 2)
    diff = pb - pa
    # Cohen's h
    h = 2 * math.asin(math.sqrt(pb)) - 2 * math.asin(math.sqrt(pa))
    return TestResult(z, p, diff, h, diff - zc * se_unpooled, diff + zc * se_unpooled)


def welch_ttest(
    a: np.ndarray, b: np.ndarray, alpha: float = 0.05, alternative: Alternative = "two-sided",
) -> TestResult:
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    scipy_alt = {"two-sided": "two-sided", "larger": "greater", "smaller": "less"}[alternative]
    t, p = stats.ttest_ind(b, a, equal_var=False, alternative=scipy_alt)

    na, nb = len(a), len(b)
    va, vb = a.var(ddof=1), b.var(ddof=1)
    se = math.sqrt(va / na + vb / nb)
    df = (va / na + vb / nb) ** 2 / (
        (va / na) ** 2 / (na - 1) + (vb / nb) ** 2 / (nb - 1)
    )
    tc = stats.t.ppf(1 - alpha / 2, df)
    diff = b.mean() - a.mean()
    pooled_sd = math.sqrt(((na - 1) * va + (nb - 1) * vb) / (na + nb - 2))
    d = diff / pooled_sd if pooled_sd > 0 else 0.0
    return TestResult(float(t), float(p), float(diff), float(d),
                      float(diff - tc * se), float(diff + tc * se))


def adjust_pvalues(pvals: list[float], method: Literal["holm", "bh", "none"] = "holm") -> list[float]:
    """Holm (FWER) or Benjamini-Hochberg (FDR) adjusted p-values."""
    p = np.asarray(pvals, dtype=float)
    m = len(p)
    if m == 0 or method == "none":
        return list(p)
    order = np.argsort(p)
    ranked = p[order]
    adj = np.empty(m)

    if method == "holm":
        running = 0.0
        for i in range(m):
            val = (m - i) * ranked[i]
            running = max(running, val)
            adj[i] = min(running, 1.0)
    elif method == "bh":
        prev = 1.0
        for i in range(m - 1, -1, -1):
            val = ranked[i] * m / (i + 1)
            prev = min(prev, val)
            adj[i] = min(prev, 1.0)
    else:  # pragma: no cover
        raise ValueError(method)

    out = np.empty(m)
    out[order] = adj
    return list(out)
