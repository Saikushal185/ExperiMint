"""Render the experiment analysis report as a single self-contained HTML file."""

from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
from jinja2 import Environment, FileSystemLoader, select_autoescape

from .. import paths
from ..analyze import AnalysisReport
from ..config import AppConfig
from . import figures


def _fig_html(fig: go.Figure, include_js: bool) -> str:
    return fig.to_html(full_html=False, include_plotlyjs=("inline" if include_js else False))


def build_report(report: AnalysisReport, cfg: AppConfig) -> Path:
    figs: dict[str, str] = {}
    first = True

    def add(fig: go.Figure | None) -> str:
        nonlocal first
        if fig is None:
            return ""
        html = _fig_html(fig, include_js=first)
        first = False
        return html

    figs["rates"] = add(figures.rates_figure(report))
    figs["posterior"] = add(figures.posterior_figure(report))
    figs["sequential"] = add(figures.sequential_figure(report))

    rows = []
    for c in report.comparisons:
        rows.append({
            "label": c.label,
            "effect": c.frequentist.effect,
            "ci": (c.frequentist.ci_low, c.frequentist.ci_high),
            "p": c.frequentist.p_value,
            "p_adj": c.p_adjusted,
            "effect_size": c.frequentist.effect_size,
            "prob_better": getattr(c.bayes, "prob_b_beats_a", None),
            "expected_loss": getattr(c.bayes, "expected_loss_choosing_a", None),
        })

    env = Environment(loader=FileSystemLoader(str(paths.TEMPLATES)),
                      autoescape=select_autoescape(["html", "j2"]))
    html = env.get_template("report.html.j2").render(
        title=cfg.report.title, report=report, rows=rows, figs=figs,
        srm=report.srm, cuped=report.cuped, decision=report.decision,
        summary=report.summary,
    )
    out_dir = paths.ROOT / cfg.report.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "report.html"
    out_path.write_text(html, encoding="utf-8")
    return out_path
