"""Analysis orchestrator: run the full battery for an experiment DataFrame."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from .analysis import bayesian, cuped, frequentist, sequential, srm
from .config import AppConfig


@dataclass
class VariantComparison:
    label: str
    frequentist: frequentist.TestResult
    bayes: Any
    p_adjusted: float | None = None


@dataclass
class AnalysisReport:
    metric_type: str
    control_label: str
    summary: dict[str, Any]
    comparisons: list[VariantComparison]
    srm: srm.SRMResult
    cuped: dict | None
    sequential: sequential.SequentialResult | None
    decision: str
    extras: dict = field(default_factory=dict)


def run_analysis(df: pd.DataFrame, cfg: AppConfig) -> AnalysisReport:
    a = cfg.analysis
    control = a.control_label
    groups = {k: g for k, g in df.groupby(a.variant_column)}
    if control not in groups:
        raise ValueError(f"Control label {control!r} not found in {list(groups)}")

    # SRM ------------------------------------------------------------------
    counts = {k: int(len(g)) for k, g in groups.items()}
    srm_res = srm_check_result = srm.srm_check(counts, a.expected_allocation)

    treatments = [k for k in groups if k != control]
    comparisons: list[VariantComparison] = []
    raw_pvals: list[float] = []

    ctrl = groups[control]
    for t in treatments:
        trt = groups[t]
        if a.metric_type == "proportion":
            ca = int(ctrl[a.metric_column].sum()); na = len(ctrl)
            cb = int(trt[a.metric_column].sum()); nb = len(trt)
            ftest = frequentist.two_proportion_ztest(ca, na, cb, nb, a.alpha)
            bres = bayesian.beta_binomial(ca, na, cb, nb, samples=a.bayesian_samples, seed=cfg.seed)
        else:
            xa = ctrl[a.metric_column].to_numpy(float)
            xb = trt[a.metric_column].to_numpy(float)
            ftest = frequentist.welch_ttest(xa, xb, a.alpha)
            bres = bayesian.normal_model(xa, xb)
        comparisons.append(VariantComparison(label=t, frequentist=ftest, bayes=bres))
        raw_pvals.append(ftest.p_value)

    adj = frequentist.adjust_pvalues(raw_pvals, a.correction)
    for comp, pa in zip(comparisons, adj):
        comp.p_adjusted = pa

    # CUPED (first treatment, if covariate present) ------------------------
    cuped_res = None
    if a.covariate_column and a.covariate_column in df.columns and treatments:
        t0 = treatments[0]
        if a.metric_type == "proportion":
            ycol = a.metric_column
        else:
            ycol = a.metric_column
        cuped_res = cuped.cuped_compare(
            ctrl[ycol].to_numpy(float), ctrl[a.covariate_column].to_numpy(float),
            groups[t0][ycol].to_numpy(float), groups[t0][a.covariate_column].to_numpy(float),
        )

    # Sequential (first treatment) ----------------------------------------
    seq_res = None
    if treatments:
        t0 = treatments[0]
        seq_res = sequential.sequential_test_ab(
            ctrl[a.metric_column].to_numpy(float),
            groups[t0][a.metric_column].to_numpy(float),
            tau=cfg.sequential.tau, alpha=cfg.sequential.alpha,
        )

    # Decision -------------------------------------------------------------
    decision = _decide(comparisons, srm_res, a.alpha)

    summary = {
        "n_total": int(len(df)),
        "counts": counts,
        "rates": {
            k: float(g[a.metric_column].mean()) for k, g in groups.items()
        },
        "correction": a.correction,
        "alpha": a.alpha,
        "metric": a.metric_column,
    }
    return AnalysisReport(
        metric_type=a.metric_type, control_label=control, summary=summary,
        comparisons=comparisons, srm=srm_res, cuped=cuped_res, sequential=seq_res,
        decision=decision,
    )


def _decide(comparisons, srm_res, alpha) -> str:
    if srm_res.mismatch:
        return "INVALID: sample-ratio mismatch detected — do not trust results."
    winners = [c.label for c in comparisons if (c.p_adjusted or 1.0) < alpha and c.frequentist.effect > 0]
    if winners:
        return f"SHIP: {', '.join(winners)} beats control (adjusted p < {alpha})."
    return "NO DECISION: no variant significantly beats control."
