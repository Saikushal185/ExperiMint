"""CUPED variance reduction using a pre-experiment covariate.

Y_adj = Y - theta * (X - mean(X)), with theta = Cov(Y, X) / Var(X). This leaves
E[Y_adj] = E[Y] unbiased while reducing variance: Var(Y_adj) = Var(Y)(1 - rho^2),
so the fractional variance reduction equals the squared Y-X correlation.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class CupedResult:
    theta: float
    variance_reduction: float       # 1 - Var(Y_adj)/Var(Y)
    y_adj: np.ndarray


def cuped_theta(y: np.ndarray, x: np.ndarray) -> float:
    y = np.asarray(y, dtype=float)
    x = np.asarray(x, dtype=float)
    var_x = x.var(ddof=1)
    if var_x == 0:
        return 0.0
    cov = np.cov(y, x, ddof=1)[0, 1]
    return float(cov / var_x)


def cuped_adjust(y: np.ndarray, x: np.ndarray, theta: float | None = None) -> CupedResult:
    y = np.asarray(y, dtype=float)
    x = np.asarray(x, dtype=float)
    if theta is None:
        theta = cuped_theta(y, x)
    y_adj = y - theta * (x - x.mean())
    vr = 1.0 - (y_adj.var(ddof=1) / y.var(ddof=1)) if y.var(ddof=1) > 0 else 0.0
    return CupedResult(theta=theta, variance_reduction=float(vr), y_adj=y_adj)


def cuped_compare(
    y_a: np.ndarray, x_a: np.ndarray, y_b: np.ndarray, x_b: np.ndarray
) -> dict:
    """Apply CUPED with a pooled theta, then report adjusted lift and variance reduction."""
    y = np.concatenate([y_a, y_b])
    x = np.concatenate([x_a, x_b])
    theta = cuped_theta(y, x)
    xbar = x.mean()
    ya = np.asarray(y_a, float) - theta * (np.asarray(x_a, float) - xbar)
    yb = np.asarray(y_b, float) - theta * (np.asarray(x_b, float) - xbar)
    raw_var = y.var(ddof=1)
    adj_var = np.concatenate([ya, yb]).var(ddof=1)
    return {
        "theta": theta,
        "variance_reduction": float(1 - adj_var / raw_var) if raw_var > 0 else 0.0,
        "raw_lift": float(np.mean(y_b) - np.mean(y_a)),
        "adjusted_lift": float(yb.mean() - ya.mean()),
        "y_adj_a": ya,
        "y_adj_b": yb,
    }
