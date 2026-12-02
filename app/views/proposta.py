import streamlit as st

from app.slides import card, footer, glossary, header

header("proposta", "Nossa proposta",
       "Um sistema que transforma dados acadêmicos em alertas antecipados e explicados. "
       "Ele apoia a decisão da equipe pedagógica, mas não decide sozinho.")

st.markdown("#### Para cada estudante, na semana 4, o EduGuard IA entrega:")
c = st.columns(4)
with c[0]:
    card("1. Probabilidade", "Ex.: 42% de chance de cancelar a disciplina.")
with c[1]:
    card("2. Faixa de risco", "🟢 baixo · 🟡 moderado · 🔴 alto, para facilitar a priorização.")
with c[2]:
    card("3. Fatores", "O que mais pesou: entregas, frequência de acesso, disciplina…")
with c[3]:
    card("4. Ação sugerida", "Ex.: contato do tutor sobre a 1ª avaliação.")

st.markdown("")
left, right = st.columns(2)
with left:
    st.markdown("#### Como a IA aprende isso?")
    st.markdown(
        "Usamos **aprendizado de máquina supervisionado**: mostramos ao computador milhares de casos do "
        "passado, **com o desfecho conhecido** (cancelou ou não), e ele aprende quais padrões das primeiras "
        "semanas costumam vir antes de um cancelamento.\n\n"
        "Formalmente, é uma **classificação binária**: `1 = cancelou` e `0 = não cancelou`."
    )
with right:
    st.markdown("#### Princípios que guiaram o projeto")
    st.markdown(
        "- ⏱️ **Sem olhar o futuro:** o modelo só usa o que existiria no dia da previsão.\n"
        "- 🔍 **Explicável:** todo alerta vem com o porquê.\n"
        "- ⚖️ **Justo:** sexo, deficiência e renda **não** entram como critério.\n"
        "- 🧑‍🏫 **Humano no controle:** o alerta prioriza a atenção; quem decide é a equipe."
    )

glossary({
    "Aprendizado de máquina": "técnica em que o computador aprende padrões a partir de exemplos, em vez de "
                              "seguir regras escritas à mão.",
    "Supervisionado": "os exemplos de treino vêm com a resposta certa (o \"rótulo\", ou target).",
    "Classificação binária": "prever uma entre duas classes; aqui, cancelou (1) ou não cancelou (0).",
    "Probabilidade": "número de 0% a 100% que expressa a chance estimada do evento.",
})
footer("proposta")
