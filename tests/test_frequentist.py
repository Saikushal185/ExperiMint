"""Frequentist tests validated against scipy / statsmodels."""

import math

import numpy as np
import pytest
from scipy import stats

from experimint.analysis.frequentist import (
    adjust_pvalues,
    two_proportion_ztest,
    welch_ttest,
)


def test_two_proportion_ztest_matches_manual():
    ca, na, cb, nb = 200, 1000, 240, 1000
    res = two_proportion_ztest(ca, na, cb, nb)
    pa, pb = ca / na, cb / nb
    p_pool = (ca + cb) / (na + nb)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / na + 1 / nb))
    z = (pb - pa) / se
    assert abs(res.statistic - z) < 1e-9
    assert abs(res.p_value - 2 * stats.norm.sf(abs(z))) < 1e-12


def test_welch_matches_scipy():
    rng = np.random.default_rng(0)
    a = rng.normal(100, 20, 500)
    b = rng.normal(103, 22, 480)
    res = welch_ttest(a, b)
    t, p = stats.ttest_ind(b, a, equal_var=False)
    assert abs(res.statistic - t) < 1e-9
    assert abs(res.p_value - p) < 1e-12


def test_holm_matches_statsmodels():
    sm = pytest.importorskip("statsmodels.stats.multitest")
    pvals = [0.001, 0.04, 0.03, 0.2, 0.009]
    mine = adjust_pvalues(pvals, "holm")
    _, ref, _, _ = sm.multipletests(pvals, method="holm")
    assert np.allclose(mine, ref, atol=1e-12)


def test_bh_matches_statsmodels():
    sm = pytest.importorskip("statsmodels.stats.multitest")
    pvals = [0.001, 0.04, 0.03, 0.2, 0.009]
    mine = adjust_pvalues(pvals, "bh")
    _, ref, _, _ = sm.multipletests(pvals, method="fdr_bh")
    assert np.allclose(mine, ref, atol=1e-12)


def test_none_correction_passthrough():
    pvals = [0.01, 0.5]
    assert adjust_pvalues(pvals, "none") == pvals
