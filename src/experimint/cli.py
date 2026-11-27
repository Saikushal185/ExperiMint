"""CLI: ``experimint {design,analyze,report,tui}``."""

from __future__ import annotations

import argparse
import sys

from . import paths
from .config import load_config


def _load(config):
    return load_config(config or paths.DEFAULT_CONFIG)


def cmd_design(args) -> int:
    from .design import mde, power

    cfg = _load(args.config).design
    print("=== Design ===")
    p1 = cfg.baseline_rate
    p2 = cfg.baseline_rate + cfg.mde_absolute
    n_prop = power.sample_size_proportions(p1, p2, cfg.alpha, cfg.power, cfg.alternative)
    ach = power.power_proportions(p1, p2, n_prop, cfg.alpha, cfg.alternative)
    print(f"Proportions {p1:.3f} vs {p2:.3f}: n/group = {n_prop} (achieved power {ach:.3f})")
    n_mean = power.sample_size_means(cfg.mde_mean, cfg.std, cfg.alpha, cfg.power, cfg.alternative)
    print(f"Means delta={cfg.mde_mean}, sd={cfg.std}: n/group = {n_mean}")
    print(f"MDE (means) at n={n_mean}: "
          f"{mde.mde_means(cfg.std, n_mean, cfg.alpha, cfg.power, cfg.alternative):.4f}")
    print(f"MDE (proportions) at n={n_prop}: "
          f"{mde.mde_proportions(p1, n_prop, cfg.alpha, cfg.power, cfg.alternative):.4f}")
    return 0


def _analyze(cfg):
    from .analyze import run_analysis
    from .ingest import load_experiment

    df = load_experiment(cfg)
    return run_analysis(df, cfg)


def cmd_analyze(args) -> int:
    cfg = _load(args.config)
    report = _analyze(cfg)
    print("=== Analysis ===")
    print(f"counts: {report.summary['counts']}")
    print(f"rates : {{" + ", ".join(f'{k}: {v:.4f}' for k, v in report.summary['rates'].items()) + "}}")
    print(f"SRM   : chi2={report.srm.chi2:.3f} p={report.srm.p_value:.4f} "
          f"{'MISMATCH' if report.srm.mismatch else 'ok'}")
    for c in report.comparisons:
        print(f"  {c.label}: effect={c.frequentist.effect:+.4f} p={c.frequentist.p_value:.4f} "
              f"adj={c.p_adjusted:.4f} P(better)={getattr(c.bayes,'prob_b_beats_a',float('nan')):.3f}")
    if report.cuped:
        print(f"CUPED : variance reduction {report.cuped['variance_reduction']*100:.1f}%")
    if report.sequential:
        s = report.sequential
        print(f"Seq   : reject={s.reject} stop@{s.stopping_step} final_p={s.final_p:.4f}")
    print(f"\n>>> {report.decision}")
    return 0


def cmd_report(args) -> int:
    from .report.render import build_report

    cfg = _load(args.config)
    report = _analyze(cfg)
    out = build_report(report, cfg)
    print(f"Report written to {out}")
    if getattr(args, "open", False):
        import webbrowser

        webbrowser.open(out.as_uri())
    return 0


def cmd_tui(args) -> int:
    cfg = _load(args.config)
    try:
        from .tui.app import run_tui
    except Exception as exc:  # noqa: BLE001
        print(f"TUI unavailable ({exc}). Install textual.", file=sys.stderr)
        return 1
    run_tui(cfg)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="experimint", description="A/B test design & analysis")
    p.add_argument("-c", "--config", default=None)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("design", help="Power / sample-size / MDE").set_defaults(func=cmd_design)
    sub.add_parser("analyze", help="Analyze the experiment").set_defaults(func=cmd_analyze)
    from .campaign import report as campaign_report
    case = sub.add_parser("campaign", help="Analyze the randomized Hillstrom release")
    case.add_argument("raw")
    case.set_defaults(func=lambda args: campaign_report(args.raw))
    pr = sub.add_parser("report", help="Build the HTML report")
    pr.add_argument("--open", action="store_true")
    pr.set_defaults(func=cmd_report)
    sub.add_parser("tui", help="Launch the terminal UI").set_defaults(func=cmd_tui)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
