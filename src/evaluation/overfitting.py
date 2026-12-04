"""Overfitting check for the v2 models (Bloco 3 documentation).

For each cut-off week, reloads the saved v2 models and the hash-verified dataset, rebuilds the
same student split (seed 42) and measures PR-AUC / ROC-AUC on train, validation, calibration and
the 2014 test. A large train - test gap would indicate overfitting. It also plots the validation
PR-AUC along the logistic-regression regularisation grid (complexity curve).

Nothing is refitted: the numbers come from the exact models used in Phase 05.

    python -m src.evaluation.overfitting      # -> reports/bloco3/overfitting.json + figure
"""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from sklearn.metrics import average_precision_score, roc_auc_score  # noqa: E402

from src.modeling import splitting  # noqa: E402
from src.modeling.train import load_verified_oulad, proba  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
V2 = ROOT / "reports" / "modeling_v2" / "oulad"
OUT = ROOT / "reports" / "bloco3"
TARGET = "target_withdrawn"
MODELS = ("logistic_regression", "gradient_boosting")
PARTS = {"train": "train", "validation": "validation", "calibration": "calibration", "test": "test"}


def week_report(week: int) -> dict:
    df, meta, _ = load_verified_oulad(week)
    bundle = joblib.load(V2 / f"week_{week:02d}" / TARGET / "models.joblib")
    cols = bundle["predictors"]
    sp = splitting.oulad_split(df, meta["target_columns"])
    out = {}
    for name in MODELS:
        model = bundle["models"][name]
        rows = {}
        for label, attr in PARTS.items():
            part = getattr(sp, attr)
            y, p = part[TARGET].to_numpy(), proba(model, part[cols])
            rows[label] = {"n": int(len(part)), "prevalence": round(float(y.mean()), 4),
                           "pr_auc": round(float(average_precision_score(y, p)), 4),
                           "roc_auc": round(float(roc_auc_score(y, p)), 4)}
        rows["gap_train_minus_test"] = {
            "pr_auc_lift": round(rows["train"]["pr_auc"] / rows["train"]["prevalence"]
                                 - rows["test"]["pr_auc"] / rows["test"]["prevalence"], 3),
            "roc_auc": round(rows["train"]["roc_auc"] - rows["test"]["roc_auc"], 4)}
        out[name] = rows
    return out


def complexity_figure(path: Path) -> list[dict]:
    res = json.loads((V2 / "week_04" / TARGET / "results.json").read_text(encoding="utf-8"))
    grid = res["selection"]["logistic_regression"]["grid"]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for pen, color in (("l1", "#c05621"), ("l2", "#2b6cb0")):
        pts = sorted((g["params"]["C"], g["val_pr_auc"]) for g in grid if g["params"]["penalty"] == pen)
        ax.plot([c for c, _ in pts], [v for _, v in pts], marker="o", color=color, label=pen.upper())
    ax.set_xscale("log")
    ax.set_xlabel("C (maior = menos regularização, modelo mais flexível)")
    ax.set_ylabel("PR-AUC na validação 2013")
    ax.set_title("Regressão logística, semana 4: complexidade × desempenho fora do treino")
    ax.grid(alpha=.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return grid


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    report = {"target": TARGET, "model_version": "phase05-v2",
              "note": "uncalibrated scores of the saved Phase 05 models; no refit",
              "weeks": {str(w): week_report(w) for w in (2, 4, 6)}}
    report["lr_grid_week04"] = complexity_figure(OUT / "lr_complexity_week04.png")
    (OUT / "overfitting.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    for w, r in report["weeks"].items():
        for m, rows in r.items():
            print(w, m, {k: (v["pr_auc"], v["roc_auc"]) for k, v in rows.items() if "pr_auc" in v},
                  rows["gap_train_minus_test"])


if __name__ == "__main__":
    main()
