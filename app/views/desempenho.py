import altair as alt
import pandas as pd
import streamlit as st

from app.common import ROOT, get_summary, num, pct, pp, sidebar_note

s = get_summary()
m = s["model"]
sidebar_note()
st.title("⚖️ Desempenho e ética")

st.subheader("O modelo funciona?")
c1, c2, c3, c4 = st.columns(4)
ci = m.get("pr_auc_ci95") or [None, None]
c1.metric("PR-AUC", num(m["pr_auc"], 3), f"IC95% {num(ci[0], 3)}–{num(ci[1], 3)}" if ci[0] else None,
          delta_color="off", delta_arrow="off", help="Área sob a curva precisão-recall. Um modelo aleatório teria PR-AUC igual à "
                                  f"prevalência ({pct(m['prevalence'])}).")
c2.metric("Melhor regra simples", num(m["best_baseline_pr_auc"], 3), "taxa histórica do módulo", delta_color="off", delta_arrow="off")
c3.metric("ROC-AUC", num(m["roc_auc"], 3))
c4.metric("Erro de calibração (ECE)", num(m["ece"], 3), "probabilidades confiáveis", delta_color="off", delta_arrow="off")

NAMES = {"logistic_regression": "Regressão logística (escolhido)", "gradient_boosting": "Gradient boosting",
         "baseline_module_rate": "Regra: taxa do módulo", "baseline_inactivity_rule": "Regra: dias sem acesso",
         "baseline_prevalence": "Acaso (prevalência)"}
bw = pd.DataFrame(s["by_week"]).assign(modelo=lambda d: d["model"].map(NAMES))
left, right = st.columns([1.4, 1])
with left:
    st.markdown("**Desempenho por semana do corte** (teste 2014)")
    line = alt.Chart(bw).mark_line(point=True).encode(
        alt.X("week:O", title="Semana do curso", axis=alt.Axis(labelAngle=0)),
        alt.Y("pr_auc:Q", title="PR-AUC", scale=alt.Scale(zero=False)),
        alt.Color("modelo:N", title=None, legend=alt.Legend(orient="right", labelLimit=300)),
        tooltip=["modelo", "week", alt.Tooltip("pr_auc:Q", format=".3f")],
    )
    band = alt.Chart(bw[bw["model"] == "logistic_regression"]).mark_area(opacity=0.15).encode(
        alt.X("week:O"), alt.Y("ci_low:Q"), alt.Y2("ci_high:Q"))
    st.altair_chart((band + line).properties(height=320), use_container_width=True)
    st.caption("A semana 4 equilibra antecedência e qualidade; na semana 6 já há menos tempo para agir.")
with right:
    st.markdown("**Leitura honesta**")
    st.markdown(
        f"- O modelo é **~{m['pr_auc'] / m['prevalence']:.1f}× melhor que o acaso**".replace(".", ",", 1)
        + " e supera todas as regras simples.\n"
        f"- Entre os 10% sinalizados, **{pct(m['top_10pct']['precision'], 0)}** de fato cancelam "
        f"(contra {pct(m['prevalence'], 0)} na turma).\n"
        "- Desempenho **modesto**: serve para priorizar acompanhamento, não para decidir sobre ninguém.\n"
        "- Prevê cancelamento de **módulo** (OULAD), não evasão do curso inteiro."
    )

st.divider()
st.subheader("Equidade e privacidade")
e1, e2 = st.columns(2)
with e1:
    st.markdown(
        "**Atributos sensíveis fora do modelo**\n"
        "- Sexo e deficiência: nunca usados como preditores, só na auditoria.\n"
        "- Nível socioeconômico (IMD): **removido na v2**. A PR-AUC praticamente não mudou "
        "(0,306 → 0,304) e a disparidade de falsos positivos por privação desapareceu.\n\n"
        "**LGPD**\n"
        "- Minimização: o contrato de dados brasileiro só aceita os campos necessários.\n"
        "- Este painel usa IDs pseudônimos públicos do OULAD e não exibe atributos sensíveis por estudante."
    )
with e2:
    d = pd.DataFrame(s["disability_gap"]).assign(
        grupo=lambda x: x["level"].map({"N": "Sem deficiência", "Y": "Com deficiência"}))
    st.markdown("**Ponto de atenção: estudantes com deficiência**")
    dd = d.melt("grupo", ["observed_rate", "mean_predicted"], var_name="medida", value_name="taxa")
    dd["medida"] = dd["medida"].map({"observed_rate": "Cancelamento real", "mean_predicted": "Risco previsto"})
    st.altair_chart(alt.Chart(dd).mark_bar().encode(
        alt.X("grupo:N", title=None, axis=alt.Axis(labelAngle=0)), alt.XOffset("medida:N"),
        alt.Y("taxa:Q", axis=alt.Axis(format="%"), title=None),
        alt.Color("medida:N", scale=alt.Scale(range=["#d64545", "#a0aec0"]), legend=alt.Legend(orient="bottom",
                                                                                              title=None)),
        tooltip=["grupo", "medida", alt.Tooltip("taxa:Q", format=".1%")],
    ).properties(height=230), use_container_width=True)
    y = d[d["level"] == "Y"].iloc[0]
    st.warning(f"O modelo **subestima** o risco desse grupo em {pp(abs(y['gap']))[1:]} "
               + f"(IC95% {pp(y['gap_ci95'][0])} a {pp(y['gap_ci95'][1])}). "
               + "Mitigação: acompanhamento humano independente do score para esse grupo.")

st.divider()
st.subheader("Limitações e próximos passos")
l1, l2 = st.columns(2)
l1.markdown(
    "**Limitações**\n"
    "- Dados britânicos (Open University, ensino a distância).\n"
    "- Só 1 de 46 indicadores tem equivalente direto nos dados brasileiros conhecidos.\n"
    "- Validação com dados da UFRN **pendente** (autorização não concedida).\n"
    "- Faixas de risco e thresholds são referências experimentais."
)
l2.markdown(
    "**Trabalhos futuros**\n"
    "- Validação externa com dados brasileiros (protocolo e contrato de dados já prontos).\n"
    "- API REST para o app EduGuard (Flutter).\n"
    "- Threshold definido pela capacidade real da equipe pedagógica.\n"
    "- Monitoramento de deriva (PSI) e auditoria periódica de equidade."
)

with st.expander("📈 Figuras técnicas do relatório"):
    for f, cap in [("reports/phase05/figures/v2_pr_auc_by_week.png", "PR-AUC por semana (v2)"),
                   ("reports/modeling/figures/oulad_week04_calibration.png", "Calibração, semana 4"),
                   ("reports/phase05/figures/v2_week04_fairness_logistic_regression.png", "Equidade, semana 4 (v2)")]:
        if (ROOT / f).exists():
            st.image(str(ROOT / f), caption=cap)
