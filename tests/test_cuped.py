"""CUPED: theta closed form, variance reduction == rho^2, unbiasedness."""

import numpy as np

from experimint.analysis.cuped import cuped_adjust, cuped_compare, cuped_theta


def test_theta_closed_form():
    rng = np.random.default_rng(0)
    x = rng.normal(0, 1, 5000)
    y = 3 + 2 * x + rng.normal(0, 1, 5000)
    # theta = Cov(y,x)/Var(x); with y = 2x + noise, theta ~ 2
    assert abs(cuped_theta(y, x) - 2.0) < 0.1


def test_variance_reduction_equals_rho_squared():
    rng = np.random.default_rng(1)
    n = 200_000
    x = rng.normal(0, 1, n)
    noise = rng.normal(0, 1, n)
    y = x + noise  # corr(y,x) = 1/sqrt(2) -> rho^2 = 0.5
    res = cuped_adjust(y, x)
    assert abs(res.variance_reduction - 0.5) < 0.01


def test_cuped_is_mean_unbiased():
    rng = np.random.default_rng(2)
    x = rng.normal(10, 3, 10000)
    y = 5 + 1.5 * x + rng.normal(0, 2, 10000)
    res = cuped_adjust(y, x)
    assert abs(res.y_adj.mean() - y.mean()) < 1e-9


def test_cuped_compare_preserves_lift_in_expectation():
    rng = np.random.default_rng(3)
    xa = rng.normal(50, 10, 8000); ya = 2 * xa + rng.normal(0, 5, 8000)
    xb = rng.normal(50, 10, 8000); yb = 2 * xb + 3.0 + rng.normal(0, 5, 8000)
    out = cuped_compare(ya, xa, yb, xb)
    assert out["variance_reduction"] > 0.5
    assert abs(out["adjusted_lift"] - 3.0) < 0.5
