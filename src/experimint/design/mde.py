"""Minimum-detectable-effect solvers given a fixed sample size."""

from __future__ import annotations

import math

from scipy.optimize import brentq

from .power import Alternative, _z_alpha, _z_beta, power_proportions


def mde_means(
    std: float, n: int, alpha: float = 0.05, power: float = 0.80,
    alternative: Alternative = "two-sided",
) -> float:
    """Smallest mean difference detectable with ``n`` per group (closed form)."""
    za, zb = _z_alpha(alpha, alternative), _z_beta(power)
    return (za + zb) * math.sqrt(2 * std**2 / n)


def mde_proportions(
    baseline: float, n: int, alpha: float = 0.05, power: float = 0.80,
    alternative: Alternative = "two-sided",
) -> float:
    """Smallest absolute lift over ``baseline`` detectable with ``n`` per group.

    Solved numerically: find the lift ``d`` such that ``power_proportions`` equals
    the target power.
    """

    def f(d: float) -> float:
        return power_proportions(baseline, baseline + d, n, alpha, alternative) - power

    hi = min(1 - baseline - 1e-9, 0.99)
    lo = 1e-6
    if f(hi) < 0:  # even the largest lift can't reach target power
        return hi
    return float(brentq(f, lo, hi, xtol=1e-6))
