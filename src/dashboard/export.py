"""Build the dashboard artefacts from the Phase 05 main model (v2, week 4, module withdrawal).

    python -m src.dashboard.export

Inputs (local, not versioned): the hash-verified week-4 dataset and
reports/modeling_v2/oulad/week_04/target_withdrawn/models.joblib.
Outputs (versioned, small, no sklearn pickle):
    reports/dashboard/model.json         logistic regression as plain numbers
    reports/dashboard/cohort.parquet     2014 test cohort (pseudonymous OULAD ids) scored + top factors
    reports/dashboard/summary.json       headline metrics, metrics by week, fairness highlights

Nothing is retrained: the exported model must reproduce the saved test predictions exactly
(checked here and in tests/test_phase06.py). Sensitive attributes (gender, disability, IMD) are
NOT exported (data minimisation); the dashboard only shows the aggregated fairness audit.
"""

from __future__ import annotations

import json

import joblib
import numpy as np
import pandas as pd

from src.dashboard.labels import FACTOR_OF
from src.dashboard.model import LinearRiskModel, by_factor, top_factors
from src.data.loaders import PROJECT_ROOT
from src.modeling import splitting

WEEK, TARGET, MODEL = 4, "target_withdrawn", "logistic_regression"
SRC = PROJECT_ROOT / "reports" / "modeling_v2" / "oulad" / f"week_{WEEK:02d}" / TARGET
OUT = PROJECT_ROOT / "reports" / "dashboard"
SUMMARY_CSV = PROJECT_ROOT / "reports" / "modeling_v2" / "comparisons" / "oulad_test_summary_v2.csv"
DISABILITY = PROJECT_ROOT / "reports" / "phase05" / "disability_audit.json"


def to_linear_model(pipe, train_X: pd.DataFrame, bands: dict, threshold: float, prevalence: float,
                    info: dict) -> LinearRiskModel:
    """Translate the fitted sklearn pipeline into plain-number terms."""
    prep, clf = pipe.named_steps["prep"], pipe.named_steps["clf"]
    coef = iter(clf.coef_[0])
    terms = []
    for name, tr, cols in prep.transformers_:
        if name == "remainder":
            continue
        if name == "cat":
            for col, cats in zip(cols, tr.named_steps["onehot"].categories_):
                terms += [{"name": f"cat__{col}_{c}", "source": col, "kind": "cat", "category": str(c),
                           "coef": float(next(coef))} for c in cats]
            continue
        imp, sc = tr.named_steps["impute"], tr.named_steps["scale"]
        ind = list(imp.indicator_.features_) if getattr(imp, "indicator_", None) is not None else []
        for i, col in enumerate(cols):
            terms.append({"name": f"{name}__{col}", "source": col, "kind": "num", "median": float(imp.statistics_[i]),
                          "mean": float(sc.mean_[i]), "scale": float(sc.scale_[i]), "coef": float(next(coef))})
        for j, fi in enumerate(ind, start=len(cols)):
            terms.append({"name": f"{name}__missingindicator_{cols[fi]}", "source": cols[fi], "kind": "indicator",
                          "mean": float(sc.mean_[j]), "scale": float(sc.scale_[j]), "coef": float(next(coef))})
    if next(coef, None) is not None:
        raise RuntimeError("coefficients left over: pipeline layout not understood")
    for t in terms:
        t["train_mean"] = 0.0
    model = LinearRiskModel(intercept=float(clf.intercept_[0]), terms=terms, predictors=list(train_X.columns),
                            bands={k: float(bands[k]) for k in ("low_upper", "high_lower")},
                            alert_threshold=float(threshold), train_prevalence=float(prevalence), info=info)
    for t, m in zip(model.terms, model.design_matrix(train_X).mean(axis=0)):
        t["train_mean"] = float(m)
    return model


def _factor_text(factors) -> str:
    return " · ".join(c for c, _ in factors)


def build() -> dict:
    from src.modeling.train import load_verified_oulad  # needs the local dataset

    art = joblib.load(SRC / "models.joblib")
    results = json.loads((SRC / "results.json").read_text(encoding="utf-8"))
    pipe, cols = art["models"][MODEL], art["predictors"]
    if art["calibrators"][MODEL].method != "none":
        raise RuntimeError("the exported model assumes no post-hoc calibration")

    df, meta, prov = load_verified_oulad(WEEK)
    sp = splitting.oulad_split(df, meta["target_columns"])
    prevalence = float(sp.train[TARGET].mean())
    model = to_linear_model(
        pipe, sp.train[cols], results["risk_bands"][MODEL], art["thresholds"][MODEL], prevalence,
        info={"model_version": results["experiment"]["model_version"], "week": WEEK, "target": TARGET,
              "estimator": MODEL, "dataset": prov["dataset"], "dataset_sha256": prov["content_sha256"],
              "source_commit": results["provenance"]["code"]["commit"]})

    test = sp.test.reset_index(drop=True)
    p = model.predict_proba(test[cols])
    p_sklearn = pipe.predict_proba(test[cols])[:, 1]
    saved = pd.read_parquet(SRC / "test_predictions.parquet")
    if not (np.allclose(p, p_sklearn, atol=1e-9) and np.allclose(p, saved[f"p_{MODEL}"].to_numpy(), atol=1e-9)):
        raise RuntimeError("exported model does not reproduce the saved predictions")

    contrib = by_factor(model.contributions(test[cols]), FACTOR_OF)
    up = [top_factors(contrib.iloc[i], 2, +1) for i in range(len(test))]
    down = [top_factors(contrib.iloc[i], 2, -1) for i in range(len(test))]
    cohort = test[["student_id", "presentation_id", "code_module", "code_presentation", "final_result"]].assign(
        withdrew=test[TARGET].astype(int), p=p, band=model.band(p),
        risk_up=[_factor_text(f) for f in up], risk_down=[_factor_text(f) for f in down],
    )
    cohort = pd.concat([cohort, test[cols]], axis=1)

    OUT.mkdir(parents=True, exist_ok=True)
    model.save(OUT / "model.json")
    cohort.to_parquet(OUT / "cohort.parquet", index=False)
    summary = build_summary(results, cohort)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    return summary


def build_summary(results: dict, cohort: pd.DataFrame) -> dict:
    t = results["test_main"]
    by_week = pd.read_csv(SUMMARY_CSV)
    by_week = by_week[by_week["target"] == TARGET][["week", "model", "prevalence", "pr_auc", "ci_low", "ci_high",
                                                    "roc_auc"]]
    dis = json.loads(DISABILITY.read_text(encoding="utf-8"))[f"week_{WEEK:02d}"]["calibration_gap"][MODEL]
    best_base = results["best_baseline_on_validation"]
    return {
        "model": {
            "name": "Regressão logística (v2, sem sexo/deficiência/IMD)", "week": WEEK, "target": TARGET,
            "n_test": int(t[MODEL]["n"]), "prevalence": t[MODEL]["prevalence"], "pr_auc": t[MODEL]["pr_auc"],
            "pr_auc_ci95": results["test_comparisons_bootstrap"].get(
                f"{MODEL}_minus_{best_base}", {}).get("b_ci95"),
            "roc_auc": t[MODEL]["roc_auc"], "brier": t[MODEL]["brier"], "ece": t[MODEL]["ece"],
            "top_10pct": t[MODEL]["top_10pct"], "top_20pct": t[MODEL]["top_20pct"],
            "best_baseline": best_base, "best_baseline_pr_auc": t[best_base]["pr_auc"],
        },
        "bands_test": {b: {"n": int((cohort["band"] == b).sum()),
                           "observed_rate": float(cohort.loc[cohort["band"] == b, "withdrew"].mean())}
                       for b in ("low", "moderate", "high")},
        "by_week": by_week.to_dict("records"),
        "disability_gap": [{k: r[k] for k in ("level", "n_records", "observed_rate", "mean_predicted", "gap",
                                               "gap_ci95")} for r in dis],
    }


if __name__ == "__main__":
    s = build()
    print(json.dumps(s["model"], indent=1, ensure_ascii=False))
