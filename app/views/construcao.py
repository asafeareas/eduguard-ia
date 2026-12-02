import streamlit as st

from app.slides import footer, glossary, header
from src.dashboard.labels import FACTORS, label

header("construcao", "Como construímos o modelo",
       "Três passos: transformar cliques em indicadores, treinar com o passado (2013) e testar no futuro (2014), "
       "e comparar modelos.")

c = st.columns(3)
with c[0]:
    st.markdown("### <span class='eg-step'>1</span> Indicadores", unsafe_allow_html=True)
    st.markdown("**46 indicadores** por estudante, em **7 fatores**.")
    fac = st.selectbox("Ver indicadores do fator", list(FACTORS), index=0, label_visibility="collapsed")
    st.caption(" · ".join(label(col) for col in FACTORS[fac][:6]) + (" …" if len(FACTORS[fac]) > 6 else ""))
with c[1]:
    st.markdown("### <span class='eg-step'>2</span> Treino × teste", unsafe_allow_html=True)
    st.markdown("**Treino:** turmas de **2013** (11,8 mil matrículas).\n\n"
                "**Teste:** turmas de **2014** (14,2 mil), nunca vistas.\n\n"
                "Nenhum estudante aparece nos dois.")
with c[2]:
    st.markdown("### <span class='eg-step'>3</span> Modelos", unsafe_allow_html=True)
    st.markdown("3 regras simples (sorteio, taxa da disciplina, inatividade) × 2 modelos de IA.\n\n"
                "✅ **Regressão logística** venceu: mais precisa e fácil de explicar.")

st.info("**Como a regressão logística decide:** cada indicador recebe um **peso**; a soma dos pesos vira uma "
        "probabilidade de 0% a 100%. Os pesos mostram **por que** cada estudante foi sinalizado.")

glossary({
    "Feature (indicador)": "característica numérica do estudante usada pelo modelo.",
    "Treino / teste": "dados para aprender / dados separados para a avaliação final.",
    "Regressão logística": "modelo que soma indicadores com pesos aprendidos e converte em probabilidade.",
})
footer("construcao")
