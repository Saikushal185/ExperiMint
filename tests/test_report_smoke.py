"""End-to-end: analyze synthetic experiment and render a self-contained report."""

import re

from experimint.analyze import run_analysis
from experimint.config import AppConfig
from experimint.ingest import make_synthetic_experiment
from experimint.report.render import build_report


def test_analyze_and_report(tmp_path, monkeypatch):
    cfg = AppConfig()
    cfg.report.title = 'Campaign <draft>'
    cfg.data.synthetic_n = 3000
    cfg.report.output_dir = tmp_path / "reports"

    import experimint.paths as P

    monkeypatch.setattr(P, "ROOT", tmp_path)

    df = make_synthetic_experiment(3000, seed=1)
    report = run_analysis(df, cfg)
    assert report.comparisons
    assert report.srm is not None

    out = build_report(report, cfg)
    html = out.read_text(encoding="utf8")
    assert "Campaign &lt;draft&gt;" in html
    assert "Campaign <draft>" not in html
    assert "Plotly" in html
    assert not re.search(r'<script\b[^>]*\bsrc\s*=\s*"https?://', html)
    assert "Frequentist vs Bayesian" in html
    assert "Sample-ratio mismatch" in html
