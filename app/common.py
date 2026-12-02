"""Shared loaders, formatting and simulation helpers for the dashboard pages."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.dashboard.labels import BAND_COLORS, BAND_LABELS, FACTOR_OF, FACTORS, label  # noqa: E402
from src.dashboard.model import LinearRiskModel, by_factor  # noqa: E402

ART = ROOT / "reports" / "dashboard"

DISCLAIMER = ("⚠️ Ferramenta de **apoio** à equipe pedagógica, não de decisão automática. "
              "Probabilidades são estimativas de um modelo experimental treinado com dados públicos "
              "britânicos (OULAD); a validação com dados brasileiros ainda está pendente.")

ACTIONS = {
    "Entrega de avaliações": "Contato do tutor sobre a 1ª avaliação: prazos, dúvidas, possibilidade de apoio.",
    "Volume de acesso ao ambiente virtual": "Mensagem de acolhimento e roteiro de estudo da semana no ambiente virtual.",
    "Frequência e regularidade de acesso": "Lembrete de rotina de estudo e verificação de barreiras (tempo, acesso, trabalho).",
    "Diversidade de materiais usados": "Indicar materiais-chave do módulo (fórum, quiz, conteúdo principal).",
    "Preparação antes do início": "Sessão de orientação inicial / ambientação ao curso.",
    "Disciplina e semestre": "Módulo com evasão historicamente alta: monitoria e acompanhamento da turma.",
    "Histórico do estudante": "Conversa individual sobre trajetória e apoio acadêmico (sem rotular o estudante).",
}


# ----------------------------------------------------------------------------- data
@st.cache_resource
def get_model() -> LinearRiskModel:
    return LinearRiskModel.load(ART / "model.json")


@st.cache_data
def get_cohort() -> pd.DataFrame:
    c = pd.read_parquet(ART / "cohort.parquet")
    c["key"] = c["student_id"].astype(str) + " · " + c["presentation_id"]
    return c


@st.cache_data
def get_summary() -> dict:
    return json.loads((ART / "summary.json").read_text(encoding="utf-8"))


# ----------------------------------------------------------------------------- format
def pct(x: float, d: int = 1) -> str:
    return f"{100 * x:.{d}f}%".replace(".", ",")


def num(x: float, d: int = 2) -> str:
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pp(x: float) -> str:
    """Signed percentage points, e.g. +3,2 p.p."""
    return f"{'+' if x >= 0 else '−'}{abs(x) * 100:.1f}".replace(".", ",") + " p.p."


def band_badge(band: str) -> str:
    return (f"<span style='background:{BAND_COLORS[band]};color:white;padding:3px 12px;border-radius:12px;"
            f"font-weight:600'>Risco {BAND_LABELS[band].lower()}</span>")


def sidebar_note() -> None:
    st.sidebar.caption(DISCLAIMER)


# ----------------------------------------------------------------------------- explanation
def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def factor_effects(model: LinearRiskModel, row: pd.DataFrame) -> pd.DataFrame:
    """Per factor: log-odds contribution and its effect in percentage points
    (p with the factor minus p with that factor at the average training value)."""
    contrib = by_factor(model.contributions(row[model.predictors]), FACTOR_OF).iloc[0]
    z = float(model.logit(row[model.predictors])[0])
    p = _sigmoid(z)
    eff = pd.DataFrame({"fator": contrib.index, "logodds": contrib.to_numpy()})
    eff["pp"] = [p - _sigmoid(z - c) for c in eff["logodds"]]
    eff["direcao"] = np.where(eff["pp"] >= 0, "aumenta o risco", "reduz o risco")
    return eff.sort_values("pp", ascending=False).reset_index(drop=True)


def feature_detail(model: LinearRiskModel, row: pd.DataFrame, cohort: pd.DataFrame, factor: str) -> pd.DataFrame:
    contrib = model.contributions(row[model.predictors]).iloc[0]
    rows = []
    for col in FACTORS[factor]:
        v = row[col].iloc[0]
        med = cohort[col].median() if pd.api.types.is_numeric_dtype(cohort[col]) else cohort[col].mode().iloc[0]
        rows.append({"Indicador": label(col), "Estudante": v, "Mediana da coorte": med,
                     "Efeito (log-odds)": round(float(contrib[col]), 3)})
    return pd.DataFrame(rows).astype({"Estudante": str, "Mediana da coorte": str})


# ----------------------------------------------------------------------------- simulation
CLICK_COLS = ["eng_total_clicks", "eng_clicks_per_elapsed_day", "eng_clicks_last_14_days", "eng_clicks_week_01",
              "eng_clicks_week_02", "eng_clicks_week_03", "eng_clicks_week_04", "eng_weekly_clicks_std",
              "eng_clicks_pre_start"]


def simulate(row: pd.DataFrame, cohort: pd.DataFrame, clicks_factor: float, active_weeks: int,
             days_since_last: int, submitted_first: bool | None) -> pd.DataFrame:
    """Coherent what-if edit of one student's week-4 indicators (approximation for demonstration)."""
    r = row.copy()
    numeric = r.select_dtypes("number").columns
    r[numeric] = r[numeric].astype(float)
    i = r.index[0]
    # Each block only touches the indicators when its control differs from the real value, so the
    # untouched simulation reproduces the real prediction exactly.
    if active_weeks != int(row.loc[i, "eng_active_weeks"]):
        old_weeks = float(row.loc[i, "eng_active_weeks"])
        r.loc[i, "eng_active_weeks"] = active_weeks
        r.loc[i, "eng_inactive_weeks"] = 4 - active_weeks
        r.loc[i, "eng_active_weeks_ratio"] = active_weeks / 4
        r.loc[i, "eng_active_days"] = (round(float(row.loc[i, "eng_active_days"]) * active_weeks / old_weeks)
                                       if old_weeks > 0 else active_weeks * 2)

    if clicks_factor != 1.0:
        for c in CLICK_COLS:
            r.loc[i, c] = float(row.loc[i, c]) * clicks_factor
        total = r.loc[i, "eng_total_clicks"]
        peers = cohort.loc[cohort["presentation_id"] == row.loc[i, "presentation_id"], "eng_total_clicks"]
        r.loc[i, "eng_clicks_pct_in_presentation"] = float((peers <= total).mean())
        r.loc[i, "eng_any_activity"] = float(total > 0)
    if clicks_factor != 1.0 or active_weeks != int(row.loc[i, "eng_active_weeks"]):
        days = r.loc[i, "eng_active_days"]
        r.loc[i, "eng_clicks_per_active_day"] = r.loc[i, "eng_total_clicks"] / days if days > 0 else 0.0

    if days_since_last != int(min(28, row.loc[i, "eng_days_since_last_activity"])):
        r.loc[i, "eng_days_since_last_activity"] = days_since_last
        r.loc[i, "eng_active_days_last_14_days"] = min(float(r.loc[i, "eng_active_days_last_14_days"]),
                                                       max(0.0, 14.0 - days_since_last))

    was = bool(row.loc[i, "asm_first_submitted"] == 1)
    if submitted_first is not None and submitted_first != was:
        if submitted_first:
            r.loc[i, ["asm_n_due_submitted", "asm_first_submitted", "asm_submission_rate"]] = 1.0
            r.loc[i, "asm_n_submitted"] = float(row.loc[i, "asm_n_submitted"]) + 1
            r.loc[i, "asm_n_on_time"] = float(row.loc[i, "asm_n_on_time"]) + 1
            r.loc[i, ["asm_n_missing", "asm_missed_weight"]] = 0.0
            if pd.isna(row.loc[i, "asm_mean_days_before_deadline"]):
                r.loc[i, "asm_mean_days_before_deadline"] = cohort["asm_mean_days_before_deadline"].median()
        else:
            r.loc[i, ["asm_n_due_submitted", "asm_first_submitted", "asm_submission_rate"]] = 0.0
            r.loc[i, "asm_n_submitted"] = max(0.0, float(row.loc[i, "asm_n_submitted"]) - 1)
            r.loc[i, "asm_n_on_time"] = max(0.0, float(row.loc[i, "asm_n_on_time"]) - 1)
            r.loc[i, "asm_n_missing"] = 1.0
            same = cohort[(cohort["code_module"] == row.loc[i, "code_module"]) & (cohort["asm_n_missing"] > 0)]
            r.loc[i, "asm_missed_weight"] = same["asm_missed_weight"].median() if len(same) else 0.0
    return r
