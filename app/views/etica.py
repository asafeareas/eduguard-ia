import altair as alt
import pandas as pd
import streamlit as st

from app.common import get_summary, pp
from app.slides import card, footer, glossary, header

s = get_summary()
header("etica", "Equidade, ética e privacidade",
       "Um modelo pode ser preciso e, ainda assim, injusto com um grupo. Por isso auditamos o modelo por grupo e "
       "tiramos dele atributos sensíveis.")

c = st.columns(3)
with c[0]:
    card("🚫 Fora do modelo", "<b>Sexo</b> e <b>deficiência</b> nunca são usados para prever; servem só para "
                              "auditar se o modelo trata os grupos de forma justa.")
with c[1]:
    card("🔁 Versão 2 sem renda", "Removemos o índice de privação socioeconômica (IMD). A precisão quase não mudou "
                                  "(PR-AUC 0,306 → 0,304, diferença não significativa) e a disparidade de alarmes "
                                  "falsos entre as faixas de renda desapareceu.")
with c[2]:
    card("🧑‍🏫 Humano no controle", "O alerta só prioriza atenção. Nenhuma decisão sobre o estudante é tomada "
                                   "automaticamente.")

st.markdown("")
left, right = st.columns([1.1, 1])
with left:
    st.markdown("#### Achado da auditoria: estudantes com deficiência")
    d = pd.DataFrame(s["disability_gap"]).assign(
        grupo=lambda x: x["level"].map({"N": "Sem deficiência", "Y": "Com deficiência"}))
    dd = d.melt("grupo", ["observed_rate", "mean_predicted"], var_name="medida", value_name="taxa")
    dd["medida"] = dd["medida"].map({"observed_rate": "Cancelamento real", "mean_predicted": "Risco previsto"})
    st.altair_chart(alt.Chart(dd).mark_bar().encode(
        alt.X("grupo:N", title=None, axis=alt.Axis(labelAngle=0)), alt.XOffset("medida:N"),
        alt.Y("taxa:Q", axis=alt.Axis(format="%"), title=None),
        alt.Color("medida:N", scale=alt.Scale(range=["#d64545", "#a0aec0"]),
                  legend=alt.Legend(orient="bottom", title=None)),
        tooltip=["grupo", "medida", alt.Tooltip("taxa:Q", format=".1%")],
    ).properties(height=260), use_container_width=True)
    y = d[d["level"] == "Y"].iloc[0]
    st.warning(f"O modelo **subestima** o risco desse grupo em {pp(abs(y['gap']))[1:]} "
               f"(IC 95%: {pp(y['gap_ci95'][0])} a {pp(y['gap_ci95'][1])}). **Mitigação:** acompanhamento humano "
               "desse grupo independente do score, e a limitação está documentada.")
with right:
    st.markdown("#### LGPD e governança")
    st.markdown(
        "- **Minimização:** só os campos necessários; o contrato de dados recusa nome, CPF, e-mail e matrícula "
        "real.\n"
        "- **Pseudonimização:** IDs codificados; proibido tentar reidentificar.\n"
        "- **Finalidade:** apoio pedagógico, nunca punição, bolsa ou seleção.\n"
        "- **Transparência:** cada alerta mostra seus fatores; o estudante pode ser ouvido.\n"
        "- **Este painel** usa dados públicos do OULAD e não mostra atributos sensíveis por estudante."
    )

glossary({
    "Viés algorítmico": "quando o modelo erra mais (ou de forma sistemática) para um grupo específico.",
    "Auditoria de equidade": "comparar acertos, erros e calibração do modelo entre grupos (sexo, deficiência, renda).",
    "IMD": "índice britânico de privação socioeconômica da região onde o estudante mora.",
    "LGPD": "Lei Geral de Proteção de Dados (Lei 13.709/2018), que regula o uso de dados pessoais no Brasil.",
})
footer("etica")
