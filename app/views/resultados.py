import altair as alt
import pandas as pd
import streamlit as st

from app.common import get_summary, pct
from app.slides import big_number, footer, glossary, header

s = get_summary()
m = s["model"]
header("resultados", "Resultados",
       "No teste com 14 mil matrículas nunca vistas, o modelo superou todas as regras simples. É modesto, mas útil "
       "para priorizar quem acompanhar.")

c = st.columns(3)
with c[0]:
    big_number(pct(m["top_10pct"]["precision"], 0),
               f"dos 10% de maior risco de fato cancelaram (média da turma: {pct(m['prevalence'], 0)})")
with c[1]:
    big_number(f"{m['pr_auc'] / m['prevalence']:.1f}×".replace(".", ","), "melhor que o acaso (PR-AUC)")
with c[2]:
    big_number("✓", "probabilidades calibradas: 30% previsto ≈ 30% real")

st.markdown("")
NAMES = {"logistic_regression": "Regressão logística", "gradient_boosting": "Gradient boosting",
         "baseline_module_rate": "Regra: taxa da disciplina", "baseline_inactivity_rule": "Regra: inatividade",
         "baseline_prevalence": "Acaso"}
bw = pd.DataFrame(s["by_week"]).assign(modelo=lambda d: d["model"].map(NAMES))
left, right = st.columns([1.5, 1])
with left:
    wk = st.segmented_control("Momento da previsão", [2, 4, 6], default=4, format_func=lambda w: f"Semana {w}")
    v = bw[bw["week"] == (wk or 4)].sort_values("pr_auc", ascending=False)
    bars = alt.Chart(v).mark_bar().encode(
        alt.Y("modelo:N", sort=list(v["modelo"]), title=None, axis=alt.Axis(labelLimit=220, labelOverlap=False)),
        alt.X("pr_auc:Q", title="PR-AUC (maior = melhor)", scale=alt.Scale(domain=[0, 0.35])),
        alt.Color("modelo:N", scale=alt.Scale(domain=list(NAMES.values()),
                                              range=["#2b6cb0", "#63b3ed", "#e0a100", "#d64545", "#a0aec0"]),
                  legend=None),
        tooltip=["modelo", alt.Tooltip("pr_auc:Q", format=".3f")],
    )
    st.altair_chart((bars + bars.mark_text(align="left", dx=4, color="#1a202c").encode(
        text=alt.Text("pr_auc:Q", format=".3f"))).properties(height=230), use_container_width=True)
with right:
    st.markdown("#### Leitura")
    st.markdown("- Na semana 4, a regressão logística é a melhor, com diferença **estatisticamente "
                "significativa**.\n"
                "- Prever mais cedo (semana 2) é possível, mas com menos acerto.")

glossary({
    "PR-AUC": "nota de 0 a 1 que resume precisão e alcance dos alertas; o acaso vale a taxa de cancelamento (0,18).",
    "Calibração": "se o modelo diz 30%, cerca de 30 em cada 100 desses estudantes cancelam de fato.",
})
footer("resultados")
