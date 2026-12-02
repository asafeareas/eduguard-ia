import streamlit as st

from app.common import get_summary, pct, sidebar_note

s = get_summary()
m = s["model"]
sidebar_note()

st.title("🎓 EduGuard IA")
st.markdown("#### Alertas antecipados de risco de evasão, já nas primeiras semanas do curso")

st.markdown(
    "A evasão costuma ser percebida tarde demais, quando o estudante já desistiu. O **EduGuard IA** "
    "usa os rastros das **4 primeiras semanas** (acessos ao ambiente virtual, entrega da 1ª avaliação, "
    "contexto da disciplina) para estimar a **probabilidade de cancelamento** de cada estudante e "
    "explicar **por que** ele foi sinalizado, para que a equipe pedagógica aja enquanto ainda há tempo."
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Matrículas avaliadas (teste 2014)", f"{m['n_test']:,}".replace(",", "."))
c2.metric("Taxa real de cancelamento", pct(m["prevalence"]))
c3.metric("Acerto entre os 10% sinalizados", pct(m["top_10pct"]["precision"]),
          f"{m['top_10pct']['precision'] / m['prevalence']:.1f}× o acaso".replace(".", ","))
c4.metric("PR-AUC do modelo", f"{m['pr_auc']:.3f}".replace(".", ","),
          f"+{(m['pr_auc'] - m['best_baseline_pr_auc']):.3f} vs. melhor regra simples".replace(".", ","))

st.subheader("Como funciona")
STEPS = [
    ("🗂️", "Dados acadêmicos", "OULAD: 32 mil matrículas, 2013–2014"),
    ("⏱️", "Recorte temporal", "só o que já existe até a semana 4"),
    ("🧮", "46 indicadores", "engajamento, avaliações, contexto"),
    ("🤖", "Regressão logística", "treino em 2013, teste em 2014"),
    ("🚦", "Probabilidade + faixa", "baixo · moderado · alto"),
    ("💡", "Explicação + ação", "fatores que pesaram e o que fazer"),
]
for i, (col, (icon, title, desc)) in enumerate(zip(st.columns(3) + st.columns(3), STEPS)):
    with col.container(border=True):
        st.markdown(f"<div style='font-size:1.6rem'>{icon}</div><b>{i + 1}. {title}</b><br>"
                    f"<span style='font-size:0.85rem;color:#4a5568'>{desc}</span>", unsafe_allow_html=True)

st.subheader("O que você encontra neste painel")
a, b = st.columns(2)
with a:
    st.markdown(
        "- **📊 Painel da turma**: distribuição de risco, capacidade da equipe e lista priorizada.\n"
        "- **🧑‍🎓 Ficha do estudante**: probabilidade, fatores que pesaram e ações sugeridas."
    )
with b:
    st.markdown(
        "- **🎛️ Simulador \"e se?\"**: veja o risco mudar se o estudante se engajar mais.\n"
        "- **⚖️ Desempenho e ética**: métricas, equidade, LGPD e limitações."
    )

st.info(
    "**Princípios do projeto:** sem vazamento temporal (o modelo só vê o que existiria no momento da previsão); "
    "sexo, deficiência e nível socioeconômico **não** são usados como preditores (só para auditoria de equidade); "
    "o alerta apoia a decisão humana, nunca a substitui."
)
