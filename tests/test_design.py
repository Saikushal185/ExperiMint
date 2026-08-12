"""Power / sample-size / MDE: closed-form and round-trip checks."""

import math

from experimint.design.mde import mde_means, mde_proportions
from experimint.design.power import (
    power_means,
    power_proportions,
    sample_size_means,
    sample_size_proportions,
)


def test_sample_size_means_closed_form():
    # delta=2, sd=20, alpha=0.05 two-sided, power=0.80
    # n = (1.959964 + 0.841621)^2 * 2*400 / 4 = 1569.78 -> 1570
    assert sample_size_means(2.0, 20.0, 0.05, 0.80) == 1570


def test_power_means_round_trip():
    n = sample_size_means(2.0, 20.0, 0.05, 0.80)
    assert power_means(2.0, 20.0, n, 0.05) >= 0.80


def test_mde_means_inverse_consistency():
    n = 1570
    d = mde_means(20.0, n, 0.05, 0.80)
    # plugging this MDE back into the sample-size formula recovers ~n
    assert abs(sample_size_means(d, 20.0, 0.05, 0.80) - n) <= 1


def test_proportions_power_at_computed_n():
    n = sample_size_proportions(0.10, 0.12, 0.05, 0.80)
    assert power_proportions(0.10, 0.12, n, 0.05) >= 0.80


def test_mde_proportions_reaches_target_power():
    n = 4000
    d = mde_proportions(0.10, n, 0.05, 0.80)
    assert abs(power_proportions(0.10, 0.10 + d, n, 0.05) - 0.80) < 1e-3


def test_one_sided_needs_fewer_than_two_sided():
    n_two = sample_size_means(2.0, 20.0, 0.05, 0.80, "two-sided")
    n_one = sample_size_means(2.0, 20.0, 0.05, 0.80, "larger")
    assert n_one < n_two
