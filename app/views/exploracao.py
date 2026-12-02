import altair as alt
import pandas as pd
import streamlit as st

from app.common import ROOT
from app.slides import footer, glossary, header

header("exploracao", "O que os dados revelam",
       "Já na 1ª semana, quem vai cancelar clica cerca de 43% menos que quem será aprovado. "
       "E não entregar a 1ª avaliação é o sinal acadêmico mais claro.")

PT = {"Pass": "Aprovado", "Distinction": "Aprovado c/ distinção", "Fail": "Reprovado", "Withdrawn": "Cancelou"}
COLORS = {"Aprovado": "#2e9d5b", "Aprovado c/ distinção": "#2b6cb0", "Reprovado": "#e0a100", "Cancelou": "#d64545"}


@st.cache_data
def weekly():
    d = pd.read_csv(ROOT / "research" / "inspection" / "oulad_weekly_clicks_by_outcome.csv")
    return d.assign(resultado=d["final_result"].map(PT))


d = weekly()
left, right = st.columns([1.6, 1])
with left:
    st.markdown("#### Cliques médios por semana, por resultado final")
    a, b = st.columns([2, 1.3])
    groups = a.multiselect("Resultados", list(COLORS), default=["Aprovado", "Cancelou"])
    weeks = b.slider("Semanas", -3, 39, (-2, 12))
    view = d[d["resultado"].isin(groups) & d["week"].between(*weeks)]
    line = alt.Chart(view).mark_line(point=True).encode(
        alt.X("week:Q", title="Semana do curso (0 = início)"),
        alt.Y("mean:Q", title="Cliques médios na semana"),
        alt.Color("resultado:N", scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values())),
                  legend=alt.Legend(orient="bottom", title=None)),
        tooltip=["resultado", "week", alt.Tooltip("mean:Q", format=".1f", title="cliques")],
    )
    rule = alt.Chart(pd.DataFrame({"x": [4]})).mark_rule(strokeDash=[5, 4], color="#4a5568").encode(x="x:Q")
    st.altair_chart((line + rule).properties(height=320), use_container_width=True)
    st.caption("Linha tracejada = semana 4, o momento da nossa previsão. Média entre os estudantes ainda "
               "matriculados naquela semana.")

with right:
    st.markdown("#### Principais achados")
    st.markdown(
        "**1. Engajamento separa cedo.** Na semana 1: 47 cliques (cancelou) contra 81 (aprovado).\n\n"
        "**2. A 1ª avaliação é decisiva.** Entre os aprovados, 99% entregaram; entre os que cancelaram, 77%.\n\n"
        "**3. Perfil pesa pouco.** Idade, região, escolaridade e renda têm associação **fraca** com o "
        "cancelamento (Cramér's V ≤ 0,12).\n\n"
        "**4. A disciplina importa.** A taxa de cancelamento vai de 11,5% a 44,5% conforme o módulo."
    )
    st.warning("Associação **não** é causa: clicar mais não garante aprovação. Esses padrões servem para "
               "**sinalizar**, não para explicar o porquê.")

glossary({
    "EDA (análise exploratória)": "etapa de investigar os dados com gráficos e estatísticas antes de modelar.",
    "Média": "soma dividida pela quantidade; sensível a valores extremos (alguns estudantes clicam milhares de "
             "vezes).",
    "Cramér's V": "mede a força da associação entre duas categorias, de 0 (nenhuma) a 1 (total).",
    "Correlação ≠ causalidade": "duas coisas andarem juntas não significa que uma provoca a outra.",
})
footer("exploracao")
