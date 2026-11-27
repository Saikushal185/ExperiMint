"""Prespecified intention-to-treat analysis of the Hillstrom release."""

import pandas as pd
from jinja2 import Environment, FileSystemLoader

from . import paths
from .analysis.frequentist import two_proportion_ztest
from .analysis.srm import srm_check

ARMS = ["Mens E-Mail", "Womens E-Mail", "No E-Mail"]


def estimate(frame):
    if set(frame.segment.unique()) != set(ARMS) or not frame.conversion.isin([0, 1]).all():
        raise ValueError("Expected three assigned arms and complete binary outcomes")
    counts = frame.segment.value_counts().to_dict()
    control = frame.loc[frame.segment == ARMS[2], "conversion"]
    treated = frame.loc[frame.segment.isin(ARMS[:2]), "conversion"]
    if (
        min(
            control.sum(), treated.sum(), len(control) - control.sum(), len(treated) - treated.sum()
        )
        < 10
    ):
        raise ValueError("Too few successes or failures for the prespecified normal interval")
    effect = two_proportion_ztest(
        int(control.sum()), len(control), int(treated.sum()), len(treated)
    )
    srm = srm_check(counts)
    threshold = 0.05 / 20
    decision = "Collect more data"
    if not srm.mismatch:
        if effect.ci_low > threshold:
            decision = "Launch"
        elif effect.ci_high < threshold:
            decision = "Stop"
    return dict(
        n=len(frame),
        control=len(control),
        nc=int(control.sum()),
        pc=control.mean(),
        treatment=len(treated),
        nt=int(treated.sum()),
        pt=treated.mean(),
        counts=counts,
        srm=srm.p_value,
        effect=effect.effect,
        low=effect.ci_low,
        high=effect.ci_high,
        relative=effect.effect / control.mean(),
        decision=decision,
    )


def report(raw):
    frame = pd.read_csv(raw, usecols=["segment", "conversion"])
    if len(frame) != 64000:
        raise ValueError("Expected the complete 64,000-customer release")
    result = estimate(frame)
    env = Environment(loader=FileSystemLoader(paths.TEMPLATES), autoescape=True)
    html = env.get_template("report.html.j2").render(
        title="Email campaign economics", campaign=result
    )
    output = paths.ROOT / "artifacts/reports/campaign.html"
    output.parent.mkdir(exist_ok=True, parents=True)
    output.write_text(html, encoding="utf8")
    print(result)
    print(output)
    return 0
