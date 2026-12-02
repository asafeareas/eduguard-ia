import pandas as pd
import streamlit as st

from app.slides import footer, glossary, header

header("fontes", "Onde buscamos dados",
       "Avaliamos 9 fontes. Escolhemos a única que tinha dados individuais, desfecho com data e o "
       "comportamento semana a semana: o OULAD.")

# Source: docs/DATASET_RESEARCH.md §2
SOURCES = pd.DataFrame([
    ("OULAD (Open University)", "Reino Unido", "Individual", "Sim, com data", "Sim, por dia", "Sim (cliques)",
     "ALTA", "✅ usado (principal)"),
    ("UFRN Dados Abertos", "Brasil", "Individual (hash)", "Sim, com data", "Parcial", "Não",
     "ALTA (condicionada)", "⏸️ aguarda autorização"),
    ("UCI 697 (Portalegre)", "Portugal", "Individual", "Sim, sem data", "Não", "Não", "PARCIAL",
     "✅ usado (experimento de ingresso)"),
    ("Censo da Ed. Superior (INEP)", "Brasil", "Agregado", "Não por aluno", "Não", "Não", "BAIXA", "—"),
    ("Indicadores de Fluxo (INEP)", "Brasil", "Agregado", "Taxas", "Não", "Não", "BAIXA", "contexto"),
    ("Plataforma Nilo Peçanha", "Brasil", "Desconhecido", "Indicadores", "Não verificado", "Não", "BAIXA", "—"),
    ("KDD Cup 2015 (MOOC)", "China", "Individual", "Inatividade", "Sim", "Sim", "BAIXA", "—"),
    ("xAPI-Edu-Data", "Jordânia", "Individual", "Não", "Não", "Agregado", "BAIXA", "—"),
    ("Student Performance (UCI 320)", "Portugal", "Individual", "Não", "Notas", "Não", "BAIXA", "—"),
], columns=["Fonte", "País", "Nível do dado", "Rótulo de evasão", "Linha do tempo", "Engajamento digital",
            "Compatibilidade", "Situação"])

st.markdown("#### Critérios de escolha")
c = st.columns(5)
for col, (t, d) in zip(c, [("👤 Individual", "um registro por estudante, não médias"),
                           ("🏷️ Rótulo", "saber quem evadiu e quando"),
                           ("⏱️ Tempo", "eventos com data, para simular a semana 4"),
                           ("🖱️ Engajamento", "rastro digital de estudo"),
                           ("📜 Licença", "uso permitido e citável")]):
    col.markdown(f"**{t}**  \n<span style='color:#4a5568;font-size:.9rem'>{d}</span>", unsafe_allow_html=True)

st.markdown("#### Comparação das fontes")
only_high = st.toggle("Mostrar só as de compatibilidade alta ou parcial", value=False)
view = SOURCES[SOURCES["Compatibilidade"] != "BAIXA"] if only_high else SOURCES


def _color(v):
    return {"ALTA": "background-color:#c6f6d5", "ALTA (condicionada)": "background-color:#fefcbf",
            "PARCIAL": "background-color:#feebc8", "BAIXA": "background-color:#fed7d7"}.get(v, "")


st.dataframe(view.style.map(_color, subset=["Compatibilidade"]), hide_index=True, use_container_width=True)
st.caption("Os dados da UFRN seriam os mais próximos da realidade brasileira, mas só serão usados com "
           "autorização formal da instituição, que ainda não foi concedida.")

glossary({
    "Dataset": "conjunto de dados organizado, geralmente em tabelas.",
    "Dado agregado × individual": "agregado traz só totais/médias (ex.: taxa de evasão do curso); individual "
                                  "traz uma linha por estudante, o que é necessário para prever caso a caso.",
    "Hash / pseudonimização": "troca do identificador real por um código que não revela quem é a pessoa.",
    "CC BY 4.0": "licença aberta que permite usar e redistribuir os dados, desde que a fonte seja citada.",
})
footer("fontes")
