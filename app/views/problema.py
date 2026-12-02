import altair as alt
import pandas as pd
import streamlit as st

from app.slides import footer, glossary, header

header("problema", "Problema e proposta",
       "A evasão é percebida tarde demais. Queremos sinalizar o risco já na 4ª semana, enquanto ainda dá para agir.")

# Source: docs/TEMPORAL_FEASIBILITY.md §2
left, right = st.columns([1, 1.3])
with left:
    st.markdown("#### O problema")
    st.markdown("- **31%** das matrículas do nosso dataset terminam em cancelamento.\n"
                "- O desengajamento começa **semanas antes** da desistência formal.")
    st.markdown("#### A proposta")
    st.markdown("Para cada estudante, na semana 4:\n\n"
                "**probabilidade** → **faixa de risco** → **fatores** → **ação sugerida**")
    st.caption("A IA prioriza a atenção da equipe; quem decide é sempre uma pessoa.")
with right:
    timing = pd.DataFrame({"janela": ["Antes do início", "Sem. 1–2", "Sem. 3–4", "Sem. 5–6", "Após sem. 6"],
                           "pct": [26.3, 17.5, 5.7, 5.1, 44.4]})
    timing["situação"] = ["já aconteceu"] * 3 + ["ainda vai acontecer"] * 2
    bars = alt.Chart(timing).mark_bar().encode(
        alt.X("janela:N", sort=list(timing["janela"]), title=None, axis=alt.Axis(labelAngle=0)),
        alt.Y("pct:Q", title="% dos cancelamentos"),
        alt.Color("situação:N", scale=alt.Scale(domain=["já aconteceu", "ainda vai acontecer"],
                                                range=["#cbd5e0", "#d64545"]),
                  legend=alt.Legend(orient="bottom", title=None)),
        tooltip=["janela", alt.Tooltip("pct:Q", title="%")],
    )
    st.altair_chart((bars + bars.mark_text(dy=-8, color="#1a202c").encode(text=alt.Text("pct:Q", format=".1f")))
                    .properties(height=260, title="Quando os estudantes cancelam?"), use_container_width=True)
    st.markdown("Na semana 4, **metade dos cancelamentos ainda não aconteceu**: é a janela de intervenção.")

glossary({
    "Evasão / cancelamento": "o estudante abandona a disciplina antes de concluir.",
    "Engajamento": "o quanto o estudante interage com o curso; aqui, os cliques no ambiente virtual.",
})
footer("problema")
