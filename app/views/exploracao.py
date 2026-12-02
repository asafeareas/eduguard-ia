import altair as alt
import pandas as pd
import streamlit as st

from app.common import ROOT
from app.slides import footer, glossary, header

header("exploracao", "O que os dados revelam",
       "Já na 1ª semana, quem vai cancelar clica cerca de 43% menos. E não entregar a 1ª avaliação é o sinal "
       "mais claro.")

PT = {"Pass": "Aprovado", "Distinction": "Aprovado c/ distinção", "Fail": "Reprovado", "Withdrawn": "Cancelou"}
COLORS = {"Aprovado": "#2e9d5b", "Aprovado c/ distinção": "#2b6cb0", "Reprovado": "#e0a100", "Cancelou": "#d64545"}


@st.cache_data
def weekly():
    d = pd.read_csv(ROOT / "research" / "inspection" / "oulad_weekly_clicks_by_outcome.csv")
    return d.assign(resultado=d["final_result"].map(PT))


d = weekly()
left, right = st.columns([1.7, 1])
with left:
    groups = st.multiselect("Comparar", list(COLORS), default=["Aprovado", "Cancelou"])
    view = d[d["resultado"].isin(groups) & d["week"].between(-2, 12)]
    line = alt.Chart(view).mark_line(point=True, strokeWidth=3).encode(
        alt.X("week:Q", title="Semana do curso"),
        alt.Y("mean:Q", title="Cliques médios na semana"),
        alt.Color("resultado:N", scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values())),
                  legend=alt.Legend(orient="bottom", title=None)),
        tooltip=["resultado", "week", alt.Tooltip("mean:Q", format=".1f", title="cliques")],
    )
    rule = alt.Chart(pd.DataFrame({"x": [4]})).mark_rule(strokeDash=[5, 4], color="#4a5568").encode(x="x:Q")
    st.altair_chart((line + rule).properties(height=300), use_container_width=True)
with right:
    st.markdown("#### Achados")
    st.markdown("**Engajamento:** semana 1 = 47 cliques (cancelou) × 81 (aprovado).\n\n"
                "**1ª avaliação:** 99% dos aprovados entregaram; entre os que cancelaram, 77%.\n\n"
                "**Perfil** (idade, renda, região) pesa **pouco**.")
    st.caption("Linha tracejada = semana 4, o momento da previsão.")

glossary({
    "Análise exploratória (EDA)": "investigar os dados com gráficos antes de criar o modelo.",
    "Associação ≠ causa": "andar junto não significa que um provoca o outro.",
})
footer("exploracao")
