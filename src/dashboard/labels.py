"""Portuguese, human-readable names for the predictors shown in the dashboard."""

from __future__ import annotations

FEATURE_LABELS: dict[str, str] = {
    "eng_total_clicks": "Total de cliques no ambiente virtual",
    "eng_any_activity": "Teve alguma atividade no ambiente virtual",
    "eng_active_days": "Dias com atividade",
    "eng_clicks_per_active_day": "Cliques por dia ativo",
    "eng_clicks_per_elapsed_day": "Cliques por dia decorrido",
    "eng_clicks_pre_start": "Cliques antes do início do curso",
    "eng_active_days_pre_start": "Dias ativos antes do início",
    "eng_active_weeks": "Semanas com atividade",
    "eng_inactive_weeks": "Semanas sem atividade",
    "eng_active_weeks_ratio": "Proporção de semanas ativas",
    "eng_days_since_last_activity": "Dias desde o último acesso",
    "eng_first_activity_day": "Dia do primeiro acesso",
    "eng_distinct_sites": "Materiais diferentes acessados",
    "eng_distinct_activity_types": "Tipos de atividade diferentes",
    "eng_activity_type_entropy": "Diversidade de atividades",
    "eng_clicks_last_14_days": "Cliques nos últimos 14 dias",
    "eng_active_days_last_14_days": "Dias ativos nos últimos 14 dias",
    "eng_weekly_clicks_std": "Variação semanal dos cliques",
    "eng_weekly_clicks_cv": "Irregularidade semanal dos cliques",
    "eng_weekly_trend_slope": "Tendência semanal dos cliques",
    "eng_last_week_change": "Variação na última semana",
    "eng_clicks_pct_in_presentation": "Engajamento relativo à turma (percentil)",
    "eng_clicks_week_01": "Cliques na semana 1",
    "eng_clicks_week_02": "Cliques na semana 2",
    "eng_clicks_week_03": "Cliques na semana 3",
    "eng_clicks_week_04": "Cliques na semana 4",
    "asm_n_due": "Avaliações com prazo vencido",
    "asm_n_submitted": "Avaliações entregues",
    "asm_n_due_submitted": "Avaliações vencidas entregues",
    "asm_submission_rate": "Taxa de entrega de avaliações",
    "asm_n_missing": "Avaliações não entregues",
    "asm_missed_weight": "Peso das avaliações não entregues",
    "asm_n_on_time": "Entregas no prazo",
    "asm_n_late": "Entregas atrasadas",
    "asm_mean_days_before_deadline": "Antecedência média das entregas (dias)",
    "asm_first_due_passed": "Prazo da 1ª avaliação já passou",
    "asm_first_submitted": "Entregou a 1ª avaliação",
    "ctx_code_module": "Disciplina (módulo)",
    "ctx_presentation_start": "Semestre de início (fev./out.)",
    "ctx_module_length": "Duração do módulo",
    "ctx_n_planned_assessments": "Avaliações planejadas no módulo",
    "adm_region": "Região de residência",
    "adm_highest_education": "Escolaridade anterior",
    "adm_age_band": "Faixa etária",
    "adm_num_prev_attempts": "Tentativas anteriores no módulo",
    "adm_registration_lead_days": "Antecedência da matrícula (dias)",
}

# Explanation factors. Predictors are strongly correlated (e.g. "submitted the 1st assessment" and
# "number of on-time submissions"), so single coefficients can have counter-intuitive signs.
# Contributions are therefore explained by conceptual factor (sum of its predictors).
FACTORS: dict[str, list[str]] = {
    "Entrega de avaliações": [
        "asm_n_due", "asm_n_submitted", "asm_n_due_submitted", "asm_submission_rate", "asm_n_missing",
        "asm_missed_weight", "asm_n_on_time", "asm_n_late", "asm_mean_days_before_deadline",
        "asm_first_due_passed", "asm_first_submitted"],
    "Volume de acesso ao ambiente virtual": [
        "eng_total_clicks", "eng_any_activity", "eng_clicks_per_active_day", "eng_clicks_per_elapsed_day",
        "eng_clicks_last_14_days", "eng_clicks_pct_in_presentation", "eng_clicks_week_01", "eng_clicks_week_02",
        "eng_clicks_week_03", "eng_clicks_week_04"],
    "Frequência e regularidade de acesso": [
        "eng_active_days", "eng_active_weeks", "eng_inactive_weeks", "eng_active_weeks_ratio",
        "eng_days_since_last_activity", "eng_first_activity_day", "eng_active_days_last_14_days",
        "eng_weekly_clicks_std", "eng_weekly_clicks_cv", "eng_weekly_trend_slope", "eng_last_week_change"],
    "Diversidade de materiais usados": ["eng_distinct_sites", "eng_distinct_activity_types",
                                        "eng_activity_type_entropy"],
    "Preparação antes do início": ["eng_clicks_pre_start", "eng_active_days_pre_start",
                                   "adm_registration_lead_days"],
    "Disciplina e semestre": ["ctx_code_module", "ctx_presentation_start", "ctx_module_length",
                              "ctx_n_planned_assessments"],
    "Histórico do estudante": ["adm_highest_education", "adm_age_band", "adm_num_prev_attempts", "adm_region"],
}
FACTOR_OF = {c: f for f, cols in FACTORS.items() for c in cols}

GROUP_LABELS = {"eng": "Engajamento", "asm": "Avaliações", "ctx": "Contexto do curso", "adm": "Perfil de ingresso"}

BAND_LABELS = {"low": "Baixo", "moderate": "Moderado", "high": "Alto"}
BAND_COLORS = {"low": "#2e9d5b", "moderate": "#e0a100", "high": "#d64545"}


def label(col: str) -> str:
    return FEATURE_LABELS.get(col, col)


def group_of(col: str) -> str:
    return GROUP_LABELS.get(col.split("_", 1)[0], "Outros")
