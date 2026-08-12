# ExperiMint — Experimentation & A/B Testing Platform

A statistically rigorous A/B test **design and analysis** platform: power and
sample-size, frequentist + Bayesian inference, CUPED variance reduction,
always-valid **sequential** testing (mSPRT), and a sample-ratio-mismatch guard.
Terminal UI + a self-contained Plotly/Jinja2 HTML report. CPU-only, runs offline.

## Why it stands out

Almost nobody builds A/B testing as a real, *correct* tool. Every statistical
function here is unit-tested against scipy/statsmodels references or closed-form
values — design power, two-proportion z / Welch t, Holm & BH corrections,
Beta-Binomial P(B>A), CUPED variance reduction, mSPRT Type-I validity, and the
SRM chi-square.

## Quickstart

```bash
make setup
make design     # power / sample-size / MDE from config.yaml
make analyze    # run the full analysis battery on the (synthetic) experiment
make report     # build the self-contained HTML report
make tui        # interactive terminal UI
make test

# or directly:
PYTHONPATH=src python -m experimint.cli design
PYTHONPATH=src python -m experimint.cli report --open
```

## Modules

**Design** — sample size & power for proportions and means (two/one-sided,
configurable MDE/alpha/power); MDE solver given a fixed n.

**Analysis** (CSV: `user_id, variant, metric(s), pre-period covariate`):
- **Frequentist** — two-proportion z-test, Welch's t-test, CIs, effect sizes
  (Cohen's h / d), Holm & Benjamini-Hochberg correction for >2 variants.
- **Bayesian** — Beta-Binomial (conversion) and Normal (continuous): `P(B>A)`,
  expected loss, credible intervals. MC validated against exact integration.
- **CUPED** — `Y_adj = Y − θ(X − E[X])`, `θ = Cov(Y,X)/Var(X)`; the fractional
  variance reduction equals `ρ²` (tested).
- **Sequential** — mixture SPRT always-valid p-values: safe to peek/stop anytime.
  Type-I error under continuous monitoring is controlled (Ville's inequality).
- **SRM** — chi-square sample-ratio-mismatch check that flags broken experiments.

## Example (synthetic, n≈4000)

```
Design:   proportions 0.10 vs 0.12 -> n/group = 3841 (power 0.80)
          means delta=2, sd=20      -> n/group = 1570
Analysis: A=11.2%  B=12.4%   SRM ok (p=0.85)
          frequentist p=0.23 (adj 0.23)   Bayesian P(B>A)=0.88
          CUPED variance reduction 5.4%
          Sequential: not significant (final p=0.57)
          >>> NO DECISION: no variant significantly beats control.
```

(Underpowered for a 1.5pp lift — exactly what the design module would have warned.)

## Engineering

Typed, pydantic-validated config; fixed seed; `pytest` with reference-checked
assertions (`statsmodels`/`scipy`). Optional deps (`textual`, `statsmodels`) are
guarded. No Streamlit, no notebooks.
