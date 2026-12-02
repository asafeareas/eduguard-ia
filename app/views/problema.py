import altair as alt
import pandas as pd
import streamlit as st

from app.slides import footer, glossary, header

header("problema", "O problema: a evasão é percebida tarde demais",
       "Quando a instituição percebe que um estudante desistiu, normalmente já não há o que fazer. "
       "Mas os sinais aparecem semanas antes.")

# Source: docs/EXPLORATORY_DATA_ANALYSIS.md (A.3) and docs/TEMPORAL_FEASIBILITY.md (§2)
left, right = st.columns([1, 1.25])
with left:
    st.markdown("#### No dataset que usamos")
    st.markdown(
        "- **31,2%** das matrículas terminaram em **cancelamento** (o estudante desistiu do módulo).\n"
        "- Variação enorme entre disciplinas: de **11,5%** a **44,5%**.\n"
        "- A queda de engajamento é **gradual**: nas 8 semanas antes de cancelar, os cliques no ambiente "
        "virtual caem de 31 para 8 por semana.\n"
    )
    st.markdown("#### A pergunta do projeto")
    st.info("**É possível prever, já nas primeiras semanas, quem está em risco, com tempo de agir?**")

with right:
    st.markdown("#### Quando os estudantes cancelam?")
    timing = pd.DataFrame({
        "janela": ["Antes do início", "Semanas 1–2", "Semanas 3–4", "Semanas 5–6", "Após a semana 6"],
        "pct": [26.3, 17.5, 5.7, 5.1, 44.4],
        "ordem": range(5),
    })
    sel = st.radio("Destacar o que ainda está **no futuro** a partir da:", ["Semana 2", "Semana 4", "Semana 6"],
                   index=1, horizontal=True)
    cut = {"Semana 2": 2, "Semana 4": 3, "Semana 6": 4}[sel]
    timing["situação"] = ["já aconteceu" if o < cut else "ainda vai acontecer" for o in timing["ordem"]]
    ahead = timing.loc[timing["ordem"] >= cut, "pct"].sum()
    bars = alt.Chart(timing).mark_bar().encode(
        alt.X("janela:N", sort=list(timing["janela"]), title=None, axis=alt.Axis(labelAngle=0)),
        alt.Y("pct:Q", title="% dos cancelamentos"),
        alt.Color("situação:N", scale=alt.Scale(domain=["já aconteceu", "ainda vai acontecer"],
                                                range=["#cbd5e0", "#d64545"]),
                  legend=alt.Legend(orient="bottom", title=None)),
        tooltip=["janela", alt.Tooltip("pct:Q", title="%")],
    )
    st.altair_chart((bars + bars.mark_text(dy=-8, color="#1a202c").encode(text=alt.Text("pct:Q", format=".1f")))
                    .properties(height=300), use_container_width=True)
    st.markdown(f"Na **{sel.lower()}**, **{ahead:.1f}%** dos cancelamentos ainda não aconteceram: "
                "essa é a **janela de intervenção**.".replace(".", ",", 1))

glossary({
    "Evasão": "quando o estudante abandona o curso ou a disciplina antes de concluir.",
    "Cancelamento de módulo": "no nosso dataset, a evasão é medida por disciplina (\"módulo\"): o estudante "
                              "formaliza a saída daquela disciplina.",
    "Engajamento": "o quanto o estudante interage com o curso; aqui, medido pelos cliques no ambiente virtual.",
})
footer("problema")
