import streamlit as st

from app.slides import big_number, footer, glossary, header

header("dados", "Os dados",
       "Avaliamos 9 fontes e escolhemos o OULAD: dados reais, públicos e com o comportamento de cada estudante "
       "dia a dia.")

# Source: docs/DATASET_RESEARCH.md, docs/EXPLORATORY_DATA_ANALYSIS.md A.1/A.2
c = st.columns(4)
with c[0]:
    big_number("32.593", "matrículas")
with c[1]:
    big_number("28.785", "estudantes")
with c[2]:
    big_number("10,6 mi", "registros de cliques")
with c[3]:
    big_number("7", "disciplinas (2013–2014)")

st.markdown("")
left, right = st.columns(2)
with left:
    st.markdown("#### Por que o OULAD?")
    st.markdown("Open University (Reino Unido), ensino a distância. Foi a única fonte com:\n"
                "- um registro **por estudante**;\n"
                "- **data** do cancelamento;\n"
                "- **cliques diários** no ambiente virtual.")
    st.caption("Os dados da UFRN seriam os mais próximos do Brasil, mas aguardam autorização.")
with right:
    st.markdown("#### Como validamos")
    st.markdown("✅ Download com **hash SHA-256** (qualquer alteração é detectada)\n\n"
                "✅ Ligações entre as 7 tabelas conferidas: **0 erros**\n\n"
                "✅ Inconsistências encontradas e tratadas (ex.: 7,4% de cliques duplicados)\n\n"
                "✅ **170 testes automatizados** rodam a cada mudança")

glossary({
    "AVA": "ambiente virtual de aprendizagem, como Moodle ou SIGAA.",
    "Hash SHA-256": "\"impressão digital\" de um arquivo; muda por completo se qualquer byte mudar.",
})
footer("dados")
