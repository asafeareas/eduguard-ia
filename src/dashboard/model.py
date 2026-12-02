"""Dependency-free (numpy/pandas) logistic risk model used by the dashboard.

It reproduces the fitted sklearn pipeline of the Phase 05 main model exactly
(median imputation -> standardisation -> one-hot -> logistic regression) from plain JSON,
and decomposes each prediction into per-feature contributions:

    logit(p) = baseline_logit + sum_j contribution_j
    contribution_j = coef_j * (z_j - mean of z_j on TRAIN)

so a contribution is "how much this feature moves the student away from the average
training student", in log-odds. Positive = raises the risk.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass
class LinearRiskModel:
    intercept: float
    terms: list[dict]
    predictors: list[str]
    bands: dict
    alert_threshold: float
    train_prevalence: float
    info: dict

    # ------------------------------------------------------------------ io
    @classmethod
    def load(cls, path: str | Path) -> "LinearRiskModel":
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(**{k: d[k] for k in ("intercept", "terms", "predictors", "bands", "alert_threshold",
                                         "train_prevalence", "info")})

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.__dict__, indent=1, ensure_ascii=False), encoding="utf-8")

    # ------------------------------------------------------------------ core
    def design_matrix(self, X: pd.DataFrame) -> np.ndarray:
        cols = []
        for t in self.terms:
            x = X[t["source"]]
            if t["kind"] == "cat":
                v = (x.astype(str) == t["category"]) & x.notna()
                cols.append(v.to_numpy(dtype=float))
                continue
            xn = pd.to_numeric(x, errors="coerce").astype(float)
            v = xn.isna().astype(float) if t["kind"] == "indicator" else xn.fillna(t["median"])
            cols.append(((v - t["mean"]) / t["scale"]).to_numpy(dtype=float))
        return np.column_stack(cols)

    @property
    def coef(self) -> np.ndarray:
        return np.array([t["coef"] for t in self.terms])

    @property
    def baseline_logit(self) -> float:
        return float(self.intercept + sum(t["coef"] * t["train_mean"] for t in self.terms))

    def logit(self, X: pd.DataFrame) -> np.ndarray:
        return self.intercept + self.design_matrix(X) @ self.coef

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        return 1.0 / (1.0 + np.exp(-self.logit(X)))

    def band(self, p) -> np.ndarray:
        p = np.asarray(p, dtype=float)
        return np.where(p >= self.bands["high_lower"], "high",
                        np.where(p >= self.bands["low_upper"], "moderate", "low"))

    def contributions(self, X: pd.DataFrame) -> pd.DataFrame:
        """Per ORIGINAL predictor (one-hot levels and missing indicators summed), in log-odds."""
        Z = self.design_matrix(X)
        means = np.array([t["train_mean"] for t in self.terms])
        per_term = (Z - means) * self.coef
        sources = [t["source"] for t in self.terms]
        out = pd.DataFrame(per_term, columns=range(len(sources)), index=X.index)
        return out.T.groupby(np.array(sources)).sum().T[list(dict.fromkeys(sources))]


def by_factor(contrib: pd.DataFrame, factor_of: dict[str, str]) -> pd.DataFrame:
    """Sum per-predictor contributions into conceptual factors (unmapped -> 'Outros')."""
    keys = np.array([factor_of.get(c, "Outros") for c in contrib.columns])
    return contrib.T.groupby(keys).sum().T


def top_factors(contrib: pd.Series, k: int = 3, sign: int = 1) -> list[tuple[str, float]]:
    """k largest contributions in the given direction (+1 raises risk, -1 lowers it)."""
    s = contrib * sign
    s = s[s > 1e-9].sort_values(ascending=False).head(k)
    return [(c, float(contrib[c])) for c in s.index]
