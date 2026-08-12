"""SRM chi-square validated against scipy."""

from scipy import stats

from experimint.analysis.srm import srm_check


def test_matches_scipy_chisquare():
    counts = {"A": 5100, "B": 4900}
    res = srm_check(counts)
    chi2, p = stats.chisquare([5100, 4900], [5000, 5000])
    assert abs(res.chi2 - chi2) < 1e-9
    assert abs(res.p_value - p) < 1e-12


def test_balanced_allocation_not_flagged():
    res = srm_check({"A": 5000, "B": 5000})
    assert not res.mismatch


def test_severe_imbalance_flagged():
    res = srm_check({"A": 6000, "B": 4000})
    assert res.mismatch


def test_custom_expected_ratios():
    res = srm_check({"A": 7000, "B": 3000}, expected_ratios={"A": 0.7, "B": 0.3})
    assert not res.mismatch
