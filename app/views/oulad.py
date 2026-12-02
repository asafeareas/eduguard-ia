import altair as alt
import pandas as pd
import streamlit as st

from app.slides import big_number, footer, glossary, header

header("oulad", "O dataset OULAD por dentro",
       "Dados reais e públicos da Open University (Reino Unido, ensino a distância): matrículas, "
       "avaliações e mais de 10 milhões de registros de cliques.")

# Source: docs/EXPLORATORY_DATA_ANALYSIS.md A.1/A.3 and docs/DATASET_RESEARCH.md 3.1
c = st.columns(4)
with c[0]:
    big_number("32.593", "matrículas (estudante × disciplina)")
with c[1]:
    big_number("28.785", "estudantes diferentes")
with c[2]:
    big_number("7 · 4", "disciplinas · ofertas (2013–2014)")
with c[3]:
    big_number("10,6 mi", "registros diários de cliques")

st.markdown("")
left, right = st.columns([1.1, 1])
with left:
    st.markdown("#### As 7 tabelas e como se ligam")
    tables = pd.DataFrame([
        ("studentInfo", "perfil e resultado final de cada matrícula", "32.593"),
        ("studentRegistration", "datas de matrícula e de cancelamento", "32.593"),
        ("courses", "disciplinas e ofertas, com duração", "22"),
        ("assessments", "avaliações, prazos e pesos", "206"),
        ("studentAssessment", "entregas e notas de cada estudante", "173.912"),
        ("vle", "materiais do ambiente virtual", "6.364"),
        ("studentVle", "cliques por estudante, material e dia", "10.655.280"),
    ], columns=["Tabela", "O que contém", "Linhas"])
    pick = st.selectbox("Escolha uma tabela para ver o que ela contém", tables["Tabela"], index=6)
    row = tables[tables["Tabela"] == pick].iloc[0]
    st.success(f"**{row['Tabela']}**: {row['O que contém']} ({row['Linhas']} linhas).")
    st.code("courses ─┬─ assessments ──< studentAssessment >── studentInfo\n"
            "         ├─ vle ──────────< studentVle ─────────> studentInfo\n"
            "         └─ studentInfo ── 1:1 ── studentRegistration", language=None)
    st.caption("Todas as ligações entre tabelas foram verificadas: nenhum registro \"órfão\".")
with right:
    st.markdown("#### Resultado final das matrículas")
    res = pd.DataFrame({"resultado": ["Aprovado", "Cancelou", "Reprovado", "Aprovado c/ distinção"],
                        "n": [12361, 10156, 7052, 3024]})
    res["pct"] = res["n"] / res["n"].sum()
    ch = alt.Chart(res).mark_arc(innerRadius=60).encode(
        alt.Theta("n:Q"),
        alt.Color("resultado:N", scale=alt.Scale(domain=list(res["resultado"]),
                                                 range=["#2e9d5b", "#d64545", "#e0a100", "#2b6cb0"]),
                  legend=alt.Legend(orient="bottom", columns=2, title=None)),
        tooltip=["resultado", alt.Tooltip("n:Q", format=","), alt.Tooltip("pct:Q", format=".1%")],
    ).properties(height=300)
    st.altair_chart(ch, use_container_width=True)
    st.caption("Passe o mouse no gráfico para ver os números. \"Cancelou\" (31,2%) é o que queremos prever.")

glossary({
    "AVA (ambiente virtual de aprendizagem)": "plataforma on-line do curso (como Moodle ou SIGAA); cada acesso a "
                                              "um material gera cliques registrados.",
    "Oferta (apresentação)": "uma edição da disciplina; \"2013J\" começou em outubro de 2013, \"2014B\" em "
                             "fevereiro de 2014.",
    "Chave / registro órfão": "a chave liga as tabelas (ex.: id do estudante). Órfão é um registro que aponta "
                              "para algo que não existe, sinal de dado corrompido.",
})
footer("oulad")
