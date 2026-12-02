"""Phase 06 — dashboard artefacts, explanation maths, simulation and page smoke tests.

Only the versioned artefacts in reports/dashboard are required; checks against the local
(unversioned) sklearn model are skipped when it is absent.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.dashboard.labels import FACTOR_OF, FACTORS
from src.dashboard.model import LinearRiskModel, by_factor

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "reports" / "dashboard"
SRC = ROOT / "reports" / "modeling_v2" / "oulad" / "week_04" / "target_withdrawn"
SENSITIVE = {"adm_gender", "adm_disability", "adm_imd_band"}


@pytest.fixture(scope="module")
def model():
    return LinearRiskModel.load(ART / "model.json")


@pytest.fixture(scope="module")
def cohort():
    return pd.read_parquet(ART / "cohort.parquet")


def test_model_reproduces_cohort_scores(model, cohort):
    assert np.allclose(model.predict_proba(cohort[model.predictors]), cohort["p"], atol=1e-12)


def test_matches_saved_phase05_predictions(model, cohort):
    saved = SRC / "test_predictions.parquet"
    if not saved.exists():
        pytest.skip("Phase 05 predictions not available locally")
    s = pd.read_parquet(saved)
    merged = cohort.merge(s, on=["student_id", "presentation_id"], validate="one_to_one")
    assert len(merged) == len(cohort)
    assert np.allclose(merged["p"], merged["p_logistic_regression"], atol=1e-9)


def test_matches_sklearn_pipeline(model, cohort):
    path = SRC / "models.joblib"
    if not path.exists():
        pytest.skip("local sklearn model not available")
    import joblib
    pipe = joblib.load(path)["models"]["logistic_regression"]
    X = cohort[model.predictors].head(2000)
    assert np.allclose(model.predict_proba(X), pipe.predict_proba(X)[:, 1], atol=1e-9)


def test_contributions_decompose_logit(model, cohort):
    X = cohort[model.predictors].sample(500, random_state=0)
    contrib = model.contributions(X)
    assert set(contrib.columns) == set(model.predictors)
    assert np.allclose(model.baseline_logit + contrib.sum(axis=1).to_numpy(), model.logit(X), atol=1e-9)
    f = by_factor(contrib, FACTOR_OF)
    assert set(f.columns) == set(FACTORS)
    assert np.allclose(f.sum(axis=1), contrib.sum(axis=1))


def test_factors_cover_every_predictor_once(model):
    listed = [c for cols in FACTORS.values() for c in cols]
    assert len(listed) == len(set(listed))
    assert set(listed) == set(model.predictors)


def test_bands_and_summary_consistent(model, cohort):
    s = json.loads((ART / "summary.json").read_text(encoding="utf-8"))
    assert (model.band(cohort["p"]) == cohort["band"]).all()
    for b, v in s["bands_test"].items():
        assert v["n"] == int((cohort["band"] == b).sum())
    assert s["model"]["n_test"] == len(cohort)
    # observed withdrawal rate increases with the band
    rates = cohort.groupby("band")["withdrew"].mean()
    assert rates["low"] < rates["moderate"] < rates["high"]


def test_no_sensitive_attributes_or_sklearn_pickle_exported(model, cohort):
    assert not SENSITIVE & set(cohort.columns)
    assert not SENSITIVE & set(model.predictors)
    assert not list(ART.glob("*.joblib")) and not list(ART.glob("*.pkl"))


# ----------------------------------------------------------------------------- simulation
def test_untouched_simulation_reproduces_prediction(model, cohort):
    from app.common import simulate
    for _, r in cohort.sample(200, random_state=1).iterrows():
        row = r.to_frame().T.astype(cohort.dtypes.to_dict())
        sub = bool(r["asm_first_submitted"] == 1) if r["asm_first_due_passed"] == 1 else None
        new = simulate(row, cohort, 1.0, int(r["eng_active_weeks"]),
                       int(min(28, r["eng_days_since_last_activity"])), sub)
        assert np.isclose(model.predict_proba(new[model.predictors])[0], r["p"], atol=1e-12)


def test_submitting_first_assessment_lowers_risk_on_average(model, cohort):
    from app.common import simulate
    late = cohort[(cohort["asm_first_due_passed"] == 1) & (cohort["asm_first_submitted"] == 0)].head(100)
    deltas = []
    for _, r in late.iterrows():
        row = r.to_frame().T.astype(cohort.dtypes.to_dict())
        new = simulate(row, cohort, 1.0, int(r["eng_active_weeks"]),
                       int(min(28, r["eng_days_since_last_activity"])), True)
        deltas.append(model.predict_proba(new[model.predictors])[0] - r["p"])
    assert np.mean(deltas) < -0.05


# ----------------------------------------------------------------------------- slides
from app.slides import PAGES, STEMS  # noqa: E402


def test_main_talk_is_short_and_appendix_is_separate():
    from app.slides import EXTRA, MAIN
    assert MAIN[0] == "capa" and MAIN[-1] == "conclusao"
    assert len(MAIN) <= 12, "main talk must fit ~15 minutes"
    assert not set(MAIN) & set(EXTRA)


def test_every_slide_has_a_file_and_no_orphan_pages():
    views = {f.stem for f in (ROOT / "app" / "views").glob("*.py") if f.stem != "__init__"}
    assert len(STEMS) == len(set(STEMS))
    assert set(STEMS) == views


@pytest.mark.parametrize("stem", STEMS)
def test_slide_renders_without_exception(stem):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app" / "views" / f"{stem}.py"), default_timeout=60).run()
    assert not at.exception, at.exception
    titles = [t.value for t in at.title]
    if stem != "capa":
        assert titles, "every slide has a title"
        # every content slide explains its technical terms, except the cover and the closing slide
        if stem != "conclusao":
            assert any("Termos técnicos" in m.value for m in at.markdown), "glossary missing"


def test_entry_point_builds_navigation():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=60).run()
    assert not at.exception, at.exception
