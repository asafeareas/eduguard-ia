import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from app.common import get_model, pct
from app.slides import card, footer, glossary, header

header("modelos", "Os modelos que comparamos",
       "Comparamos 3 regras simples e 2 modelos de IA. Na semana 4, a regressão logística venceu: foi a mais "
       "precisa e é a mais fácil de explicar.")

st.markdown("#### Regras simples (baselines): o mínimo que a IA precisa superar")
c = st.columns(3)
with c[0]:
    card("🎲 Prevalência", "Dá a todos a mesma chance: a taxa média de cancelamento (17%). Equivale a sortear.")
with c[1]:
    card("📚 Taxa da disciplina", "Usa a taxa histórica do módulo. Disciplinas \"difíceis\" ficam com mais risco.")
with c[2]:
    card("💤 Regra de inatividade", "Alerta se o estudante ficou N dias sem acessar; N escolhido nos dados.")

st.markdown("#### Modelos de aprendizado de máquina")
c = st.columns(2)
with c[0]:
    card("📈 Regressão logística ✅ escolhida",
         "Dá um <b>peso</b> a cada indicador, soma tudo numa pontuação e converte em probabilidade. "
         "Testamos 12 combinações de ajuste (regularização L1/L2 × 6 intensidades).")
with c[1]:
    card("🌳 Gradient boosting",
         "Combina centenas de pequenas árvores de decisão, cada uma corrigindo os erros da anterior; capta "
         "interações. Testamos 16 combinações de ajuste.")

st.markdown("")
st.markdown("#### Como a regressão logística transforma pontos em probabilidade")
model = get_model()
a, b = st.columns([1, 1.3])
with a:
    z = st.slider("Pontuação do estudante (soma ponderada dos indicadores)", -4.0, 4.0,
                  float(round(model.baseline_logit, 1)), 0.1)
    p = 1 / (1 + np.exp(-z))
    st.metric("Probabilidade de cancelar", pct(p))
    st.markdown("Cada fator **soma** ou **subtrai** pontos. A curva em \"S\" (função logística) garante que o "
                "resultado fique sempre entre 0% e 100%.")
    st.caption(f"Ponto de partida: estudante médio do treino ≈ {pct(1 / (1 + np.exp(-model.baseline_logit)))}.")
with b:
    xs = np.linspace(-4, 4, 161)
    curve = pd.DataFrame({"z": xs, "p": 1 / (1 + np.exp(-xs))})
    line = alt.Chart(curve).mark_line(color="#2b6cb0", strokeWidth=3).encode(
        alt.X("z:Q", title="Pontuação (log-odds)"), alt.Y("p:Q", title="Probabilidade", axis=alt.Axis(format="%")))
    dot = alt.Chart(pd.DataFrame({"z": [z], "p": [p]})).mark_point(size=220, filled=True, color="#d64545").encode(
        x="z:Q", y="p:Q")
    st.altair_chart((line + dot).properties(height=280), use_container_width=True)

glossary({
    "Baseline": "regra simples usada como referência; se a IA não supera, não vale a complexidade.",
    "Regressão logística": "modelo linear que estima a probabilidade de um evento a partir de pesos aprendidos.",
    "Gradient boosting": "modelo que soma muitas árvores de decisão pequenas, em sequência.",
    "Hiperparâmetro / regularização": "ajustes escolhidos antes do treino; a regularização \"freia\" o modelo para "
                                      "não decorar o treino.",
    "Log-odds": "a pontuação interna do modelo; 0 equivale a 50% de probabilidade.",
})
footer("modelos")
