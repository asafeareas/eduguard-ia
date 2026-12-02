import altair as alt
import pandas as pd
import streamlit as st

from app.slides import card, footer, glossary, header

header("brasil", "E no Brasil?",
       "O modelo foi treinado com dados britânicos e não pode ser simplesmente copiado para cá. Deixamos pronto "
       "o caminho para validá-lo com dados brasileiros.")

left, right = st.columns([1, 1.2])
with left:
    st.markdown("#### Os 46 indicadores têm equivalente nos dados brasileiros?")
    # Source: docs/BRAZILIAN_FEATURE_MAPPING.md §1 (week 4, v2)
    mp = pd.DataFrame({"status": ["Equivalente direto", "Exige adaptação", "Não deve ser usado"], "n": [1, 42, 3]})
    st.altair_chart(alt.Chart(mp).mark_arc(innerRadius=55).encode(
        alt.Theta("n:Q"),
        alt.Color("status:N", scale=alt.Scale(domain=list(mp["status"]), range=["#2e9d5b", "#e0a100", "#d64545"]),
                  legend=alt.Legend(orient="bottom", title=None)),
        tooltip=["status", "n"],
    ).properties(height=250), use_container_width=True)
    st.markdown("Só a **faixa etária** tem equivalente direto. Os sinais mais fortes (cliques no AVA e entregas com "
                "data) **não existem** nos dados abertos da UFRN.")
with right:
    st.markdown("#### O que muda entre lá e cá")
    st.markdown(
        "- **Unidade:** disciplina de ~9 meses a distância × disciplina semestral presencial.\n"
        "- **Frequência:** existe no Brasil (faltas) e não existe no OULAD; provavelmente é o sinal mais forte.\n"
        "- **Calendário:** semestre de ~100 dias; \"semana 4\" representa outra fase do curso.\n"
        "- **Datas:** notas e faltas públicas da UFRN não têm data de lançamento.\n"
        "- **Pandemia:** 2020–2021 precisam de análise separada."
    )

st.markdown("#### Protocolo de validação já preparado (e testado)")
c = st.columns(4)
with c[0]:
    card("A · Receber", "Contrato de dados valida o arquivo e recusa campos proibidos; registra o hash.")
with c[1]:
    card("B · Decidir", "Checagem de compatibilidade: dá para aplicar o modelo direto? Hoje: <b>não</b>.")
with c[2]:
    card("C · Validar", "Se compatível: aplicar sem retreinar e medir PR-AUC, calibração, equidade e PSI.")
with c[3]:
    card("D · Adaptar", "Se não: novo modelo brasileiro com a mesma metodologia (cortes, testes anti-vazamento).")
st.info("**Situação atual:** autorização da UFRN **pendente**. Nenhum dado brasileiro foi acessado; nenhuma "
        "métrica brasileira existe ainda.")

glossary({
    "Validação externa": "testar o modelo em dados de outra instituição ou país, sem retreiná-lo.",
    "Transferência": "usar em um contexto um modelo treinado em outro.",
    "PSI": "Population Stability Index: mede o quanto a distribuição de um indicador mudou entre duas populações "
           "(acima de 0,25 = mudança grande).",
    "Contrato de dados": "especificação, verificada por código, dos campos e formatos que um parceiro pode enviar.",
})
footer("brasil")
