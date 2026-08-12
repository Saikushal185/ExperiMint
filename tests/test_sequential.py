"""Sequential mSPRT: Type-I validity under continuous monitoring, and power."""

import numpy as np

from experimint.analysis.sequential import always_valid_pvalues, sequential_test_ab


def test_pvalues_are_running_minimum():
    rng = np.random.default_rng(0)
    z = rng.normal(0, 1, 200)
    p = always_valid_pvalues(z, sigma2=1.0, tau2=0.25)
    assert np.all(np.diff(p) <= 1e-12)  # non-increasing
    assert np.all((p >= 0) & (p <= 1))


def test_type_one_error_controlled_under_null():
    # Under H0 (mean 0), P(ever cross alpha) must be <= alpha (Ville's inequality).
    rng = np.random.default_rng(42)
    sims, steps, alpha = 3000, 400, 0.05
    crossed = 0
    for _ in range(sims):
        z = rng.normal(0.0, 1.0, steps)
        p = always_valid_pvalues(z, sigma2=1.0, tau2=0.25)
        if p.min() <= alpha:
            crossed += 1
    rate = crossed / sims
    assert rate <= alpha + 0.01  # generous margin; should be well below alpha


def test_detects_true_effect():
    rng = np.random.default_rng(7)
    a = rng.normal(0.0, 1.0, 4000)
    b = rng.normal(0.4, 1.0, 4000)
    res = sequential_test_ab(a, b, tau=0.3, alpha=0.05)
    assert res.reject
    assert res.stopping_step is not None
