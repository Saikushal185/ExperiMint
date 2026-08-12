"""Bayesian analysis: MC vs analytic, symmetry, and Normal closed form."""

import numpy as np
from scipy import stats

from experimint.analysis.bayesian import (
    beta_binomial,
    normal_model,
    prob_b_beats_a_analytic,
)


def test_symmetric_case_is_half():
    p = prob_b_beats_a_analytic(50, 100, 50, 100)
    assert abs(p - 0.5) < 1e-6


def test_mc_matches_analytic():
    ca, na, cb, nb = 120, 1000, 150, 1000
    analytic = prob_b_beats_a_analytic(ca, na, cb, nb)
    mc = beta_binomial(ca, na, cb, nb, samples=400_000, seed=1).prob_b_beats_a
    assert abs(mc - analytic) < 0.01


def test_clear_winner_high_probability():
    p = prob_b_beats_a_analytic(100, 1000, 200, 1000)
    assert p > 0.999


def test_expected_loss_nonnegative():
    res = beta_binomial(120, 1000, 150, 1000, samples=100_000, seed=2)
    assert res.expected_loss_choosing_a >= 0
    assert res.expected_loss_choosing_b >= 0


def test_normal_model_closed_form():
    rng = np.random.default_rng(3)
    a = rng.normal(100, 20, 2000)
    b = rng.normal(104, 20, 2000)
    res = normal_model(a, b)
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    expected = stats.norm.cdf((b.mean() - a.mean()) / se)
    assert abs(res.prob_b_beats_a - expected) < 1e-9
    assert res.prob_b_beats_a > 0.99
