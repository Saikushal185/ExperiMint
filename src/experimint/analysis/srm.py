"""Sample-ratio-mismatch (SRM) check via chi-square goodness of fit."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats


@dataclass
class SRMResult:
    chi2: float
    p_value: float
    mismatch: bool          # True if allocation is suspiciously off (p < threshold)
    observed: dict[str, int]
    expected: dict[str, float]


def srm_check(
    counts: dict[str, int],
    expected_ratios: dict[str, float] | None = None,
    threshold: float = 0.001,
) -> SRMResult:
    """Chi-square test that observed arm counts match the intended allocation.

    ``expected_ratios`` default to an equal split. The SRM threshold is
    deliberately strict (default 0.001) since a true mismatch indicates a broken
    experiment, not a small effect.
    """
    labels = list(counts.keys())
    observed = np.array([counts[k] for k in labels], dtype=float)
    total = observed.sum()
    if expected_ratios is None:
        ratios = np.full(len(labels), 1 / len(labels))
    else:
        ratios = np.array([expected_ratios[k] for k in labels], dtype=float)
        ratios = ratios / ratios.sum()
    expected = ratios * total
    chi2, p = stats.chisquare(observed, expected)
    return SRMResult(
        chi2=float(chi2), p_value=float(p), mismatch=bool(p < threshold),
        observed={k: int(counts[k]) for k in labels},
        expected={k: float(e) for k, e in zip(labels, expected)},
    )
