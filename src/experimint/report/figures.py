"""Plotly figures for the experiment report."""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go

from ..analyze import AnalysisReport


def rates_figure(report: AnalysisReport) -> go.Figure:
    rates = report.summary["rates"]
    labels = list(rates.keys())
    fig = go.Figure(go.Bar(x=labels, y=[rates[k] for k in labels],
                           marker_color=["#94a3b8" if k == report.control_label else "#2563eb"
                                         for k in labels]))
    fig.update_layout(title=f"{report.summary['metric']} by variant",
                      yaxis_title="rate / mean", template="plotly_white", height=360)
    return fig


def sequential_figure(report: AnalysisReport) -> go.Figure | None:
    if report.sequential is None:
        return None
    p = report.sequential.p_values
    x = np.arange(1, len(p) + 1)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=p, mode="lines", name="always-valid p"))
    fig.add_hline(y=0.05, line=dict(color="red", dash="dash"), annotation_text="alpha=0.05")
    if report.sequential.stopping_step:
        fig.add_vline(x=report.sequential.stopping_step, line=dict(color="green", dash="dot"),
                      annotation_text=f"stop @ {report.sequential.stopping_step}")
    fig.update_layout(title="Sequential test (always-valid p-value)", xaxis_title="observations",
                      yaxis_title="p-value", template="plotly_white", height=360,
                      yaxis=dict(range=[0, 1]))
    return fig


def posterior_figure(report: AnalysisReport) -> go.Figure | None:
    comps = report.comparisons
    if not comps:
        return None
    labels = [c.label for c in comps]
    probs = [getattr(c.bayes, "prob_b_beats_a", 0.5) for c in comps]
    fig = go.Figure(go.Bar(x=labels, y=probs, marker_color="#7c3aed"))
    fig.add_hline(y=0.95, line=dict(color="green", dash="dash"))
    fig.update_layout(title="Bayesian P(variant > control)", yaxis_title="probability",
                      template="plotly_white", height=360, yaxis=dict(range=[0, 1]))
    return fig
