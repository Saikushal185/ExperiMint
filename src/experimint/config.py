"""Pydantic configuration models and YAML loader."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field


class DesignConfig(BaseModel):
    alpha: float = Field(0.05, gt=0, lt=1)
    power: float = Field(0.80, gt=0, lt=1)
    alternative: Literal["two-sided", "larger", "smaller"] = "two-sided"
    baseline_rate: float = Field(0.10, gt=0, lt=1)
    mde_absolute: float = Field(0.02, gt=0)
    baseline_mean: float = 100.0
    std: float = Field(20.0, gt=0)
    mde_mean: float = Field(2.0, gt=0)


class AnalysisConfig(BaseModel):
    metric_type: Literal["proportion", "continuous"] = "proportion"
    variant_column: str = "variant"
    user_column: str = "user_id"
    metric_column: str = "converted"
    covariate_column: str | None = "pre_metric"
    control_label: str = "A"
    alpha: float = Field(0.05, gt=0, lt=1)
    correction: Literal["holm", "bh", "none"] = "holm"
    bayesian_samples: int = Field(200_000, gt=0)
    expected_allocation: dict[str, float] | None = None


class SequentialConfig(BaseModel):
    tau: float = Field(0.05, gt=0)
    alpha: float = Field(0.05, gt=0, lt=1)


class ReportConfig(BaseModel):
    output_dir: Path = Path("artifacts/reports")
    title: str = "ExperiMint — Experiment Analysis Report"


class DataConfig(BaseModel):
    csv_path: Path | None = None
    synthetic_n: int = Field(4000, gt=0)


class AppConfig(BaseModel):
    seed: int = 42
    design: DesignConfig = Field(default_factory=DesignConfig)
    analysis: AnalysisConfig = Field(default_factory=AnalysisConfig)
    sequential: SequentialConfig = Field(default_factory=SequentialConfig)
    report: ReportConfig = Field(default_factory=ReportConfig)
    data: DataConfig = Field(default_factory=DataConfig)


def load_config(path: str | Path) -> AppConfig:
    raw = yaml.safe_load(Path(path).read_text()) or {}
    return AppConfig.model_validate(raw)
