"""Load an experiment CSV or generate a synthetic one."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .config import AppConfig


def make_synthetic_experiment(
    n: int = 4000, seed: int = 42, true_lift: float = 0.015, variants=("A", "B"),
) -> pd.DataFrame:
    """Synthetic A/B experiment with a conversion metric, a continuous revenue
    metric, and a correlated pre-period covariate (for CUPED)."""
    rng = np.random.default_rng(seed)
    variant = rng.choice(variants, size=n)
    latent = rng.normal(0, 1, n)
    pre_metric = 50 + 10 * latent + rng.normal(0, 5, n)

    is_b = (variant == "B").astype(float)
    base_p = 1 / (1 + np.exp(-(-2.2 + 0.8 * latent)))
    p = np.clip(base_p + true_lift * is_b, 0, 1)
    converted = (rng.uniform(0, 1, n) < p).astype(int)

    revenue = 100 + 6 * latent + 3.0 * is_b + rng.normal(0, 12, n)

    return pd.DataFrame(
        {
            "user_id": [f"u{i:06d}" for i in range(n)],
            "variant": variant,
            "converted": converted,
            "revenue": revenue,
            "pre_metric": pre_metric,
        }
    )


def load_experiment(cfg: AppConfig) -> pd.DataFrame:
    if cfg.data.csv_path is not None and Path(cfg.data.csv_path).exists():
        return pd.read_csv(cfg.data.csv_path)
    return make_synthetic_experiment(cfg.data.synthetic_n, cfg.seed)
