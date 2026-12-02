import altair as alt
import pandas as pd
import streamlit as st

from app.slides import footer, glossary, header

header("vazamento", "Regra de ouro: não olhar o futuro",
       "Se o modelo usar informação que ainda não existia no dia da previsão, parece ótimo no teste e falha na "
       "vida real. Por isso cortamos os dados no dia da previsão.")

week = st.select_slider("Dia da previsão", options=[2, 4, 6], value=4, format_func=lambda w: f"Semana {w}")
cutoff = 7 * week - 1
tl = pd.DataFrame([{"ini": -30, "fim": cutoff, "trecho": "Pode usar: já aconteceu"},
                   {"ini": cutoff, "fim": 260, "trecho": "Proibido: ainda é futuro"}])
ch = alt.Chart(tl).mark_bar(height=50).encode(
    alt.X("ini:Q", title="Dia do curso (0 = início das aulas)", scale=alt.Scale(domain=[-30, 260])),
    alt.X2("fim:Q"),
    alt.Color("trecho:N", scale=alt.Scale(domain=["Pode usar: já aconteceu", "Proibido: ainda é futuro"],
                                          range=["#2e9d5b", "#e2e8f0"]), legend=alt.Legend(orient="bottom", title=None)),
)
mark = alt.Chart(pd.DataFrame({"x": [cutoff]})).mark_rule(color="#d64545", size=3).encode(x="x:Q")
st.altair_chart((ch + mark).properties(height=120), use_container_width=True)

# Source: docs/DATA_LEAKAGE_AUDIT.md §1
a, b = st.columns(2)
a.markdown("**✅ Pode usar:** cliques e entregas até o corte, dados de matrícula e da disciplina.")
b.markdown("**⛔ Não pode:** notas posteriores, total de cliques do semestre, último dia de acesso.")
st.warning("**Prova:** o \"último dia de acesso\" separa quem cancela com força **0,98 de 1**, porque é "
           "praticamente a data do cancelamento. Seria como fazer a prova com o gabarito.")

glossary({
    "Vazamento de dados (data leakage)": "o modelo aprende com informação que não existiria no momento real da "
                                         "previsão.",
    "Corte temporal": "data-limite da previsão; tudo depois dela é ignorado.",
})
footer("vazamento")
