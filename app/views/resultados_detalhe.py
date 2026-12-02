import json

import altair as alt
import pandas as pd
import streamlit as st

from app.common import ROOT, get_summary, num, pct
from app.slides import big_number, footer, glossary, header

s = get_summary()
m = s["model"]
header("resultados_detalhe", "Resultados em detalhe",
       f"No teste com 14 mil matrículas nunca vistas, o modelo foi {m['pr_auc'] / m['prevalence']:.1f}× melhor que "
       "o acaso e superou todas as regras simples. O desempenho é modesto, mas útil para priorizar."
       .replace(".", ",", 1))

c = st.columns(4)
with c[0]:
    big_number(num(m["pr_auc"], 3), f"PR-AUC (acaso = {num(m['prevalence'], 3)})")
with c[1]:
    big_number(pct(m["top_10pct"]["precision"]), f"acertos entre os 10% de maior risco (média: {pct(m['prevalence'])})")
with c[2]:
    big_number(num(m["roc_auc"], 3), "ROC-AUC (acaso = 0,5)")
with c[3]:
    big_number(num(m["ece"], 3), "erro de calibração (quanto menor, melhor)")

st.markdown("")
NAMES = {"logistic_regression": "Regressão logística", "gradient_boosting": "Gradient boosting",
         "baseline_module_rate": "Regra: taxa da disciplina", "baseline_inactivity_rule": "Regra: inatividade",
         "baseline_prevalence": "Acaso"}
bw = pd.DataFrame(s["by_week"]).assign(modelo=lambda d: d["model"].map(NAMES))
left, right = st.columns(2)
with left:
    st.markdown("#### Desempenho por semana da previsão")
    pick = st.multiselect("Modelos", list(NAMES.values()), default=list(NAMES.values()))
    v = bw[bw["modelo"].isin(pick)]
    line = alt.Chart(v).mark_line(point=True, strokeWidth=3).encode(
        alt.X("week:O", title="Semana", axis=alt.Axis(labelAngle=0)),
        alt.Y("pr_auc:Q", title="PR-AUC", scale=alt.Scale(zero=False)),
        alt.Color("modelo:N", scale=alt.Scale(domain=list(NAMES.values()),
                                              range=["#2b6cb0", "#63b3ed", "#e0a100", "#d64545", "#a0aec0"]),
                  legend=alt.Legend(orient="right", labelLimit=220, title=None)),
        tooltip=["modelo", "week", alt.Tooltip("pr_auc:Q", format=".3f"), alt.Tooltip("ci_low:Q", format=".3f"),
                 alt.Tooltip("ci_high:Q", format=".3f")],
    )
    st.altair_chart(line.properties(height=300), use_container_width=True)
    st.caption("A semana 4 tem o melhor equilíbrio entre antecedência e qualidade.")
with right:
    st.markdown("#### As probabilidades são confiáveis? (calibração)")
    r = json.loads((ROOT / "reports" / "modeling_v2" / "oulad" / "week_04" / "target_withdrawn" / "results.json")
                   .read_text(encoding="utf-8"))
    cal = pd.DataFrame(r["calibration_tables_test"]["logistic_regression"])
    pts = alt.Chart(cal).mark_line(point=alt.OverlayMarkDef(size=90), color="#2b6cb0", strokeWidth=3).encode(
        alt.X("mean_predicted:Q", title="Risco previsto pelo modelo", axis=alt.Axis(format="%")),
        alt.Y("observed_rate:Q", title="Cancelamento real", axis=alt.Axis(format="%")),
        tooltip=[alt.Tooltip("mean_predicted:Q", format=".1%", title="previsto"),
                 alt.Tooltip("observed_rate:Q", format=".1%", title="real"), alt.Tooltip("n:Q", title="estudantes")])
    ideal = alt.Chart(pd.DataFrame({"x": [0, 0.5], "y": [0, 0.5]})).mark_line(
        strokeDash=[5, 4], color="#a0aec0").encode(x="x:Q", y="y:Q")
    st.altair_chart((ideal + pts).properties(height=300), use_container_width=True)
    st.caption("Cada ponto é um grupo de estudantes. Quanto mais perto da diagonal, mais a probabilidade "
               "\"diz a verdade\".")

st.success("**Comparações com significância estatística (bootstrap, 1.000 reamostragens):** a regressão logística "
           "superou a melhor regra simples em +0,092 de PR-AUC (IC 95%: +0,079 a +0,105) e o gradient boosting em "
           "+0,020 (IC 95%: +0,011 a +0,030). Experimento complementar com dados de Portugal (UCI), no ingresso: "
           "PR-AUC de 0,68 a 0,70, contra 0,39 do acaso.")

glossary({
    "Calibração": "se o modelo diz 30%, cerca de 30 em cada 100 desses estudantes devem cancelar de fato.",
    "ECE": "erro médio de calibração: a distância média entre risco previsto e taxa real (0,02 = 2 pontos).",
    "Intervalo de confiança (IC 95%)": "faixa onde o valor verdadeiro provavelmente está; se não inclui zero, a "
                                       "diferença é estatisticamente significativa.",
    "Bootstrap": "repetir o cálculo milhares de vezes sorteando estudantes com reposição para medir a incerteza.",
})
footer("resultados_detalhe")
