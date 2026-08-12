"""Textual TUI for ExperiMint — thin wrapper over design + analysis."""

from __future__ import annotations

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, DataTable, Footer, Header, Static

from ..analyze import run_analysis
from ..config import AppConfig
from ..design import power
from ..ingest import load_experiment


class ExperiMintApp(App):
    CSS = """
    #sidebar { width: 26; border: solid $accent; }
    Button { width: 100%; margin: 1 0; }
    DataTable { height: 1fr; }
    """
    BINDINGS = [("d", "design", "Design"), ("a", "analyze", "Analyze"), ("q", "quit", "Quit")]

    def __init__(self, cfg: AppConfig):
        super().__init__()
        self.cfg = cfg

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            with Vertical(id="sidebar"):
                yield Button("Design (d)", id="b-design", variant="primary")
                yield Button("Analyze (a)", id="b-analyze")
                yield Static("", id="status")
            yield DataTable(id="table")
        yield Footer()

    def on_mount(self) -> None:
        self.action_analyze()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        (self.action_design if event.button.id == "b-design" else self.action_analyze)()

    def action_design(self) -> None:
        d = self.cfg.design
        p1, p2 = d.baseline_rate, d.baseline_rate + d.mde_absolute
        n = power.sample_size_proportions(p1, p2, d.alpha, d.power, d.alternative)
        table = self.query_one("#table", DataTable)
        table.clear(columns=True)
        table.add_columns("quantity", "value")
        table.add_row("baseline", f"{p1:.3f}")
        table.add_row("target", f"{p2:.3f}")
        table.add_row("n / group", str(n))
        table.add_row("achieved power", f"{power.power_proportions(p1, p2, n, d.alpha, d.alternative):.3f}")
        self.query_one("#status", Static).update("Design")

    def action_analyze(self) -> None:
        report = run_analysis(load_experiment(self.cfg), self.cfg)
        table = self.query_one("#table", DataTable)
        table.clear(columns=True)
        table.add_columns("variant", "effect", "p", "adj_p", "P(better)")
        for c in report.comparisons:
            table.add_row(c.label, f"{c.frequentist.effect:+.4f}", f"{c.frequentist.p_value:.4f}",
                          f"{c.p_adjusted:.4f}", f"{getattr(c.bayes,'prob_b_beats_a',0):.3f}")
        self.query_one("#status", Static).update(report.decision[:24])


def run_tui(cfg: AppConfig) -> None:
    ExperiMintApp(cfg).run()
