import altair as alt
import pandas as pd
import streamlit as st

from app.common import ROOT, get_cohort
from app.slides import footer, glossary, header
from src.dashboard.labels import FACTORS, label

header("features", "Dos cliques aos indicadores",
       "Transformamos 10 milhões de registros brutos em 46 indicadores por estudante, todos calculados só "
       "com o que aconteceu até a semana 4.")

st.markdown("#### Os 46 indicadores, agrupados em 7 fatores")
cohort = get_cohort()
left, right = st.columns([1, 1.25])
with left:
    sizes = pd.DataFrame({"fator": list(FACTORS), "n": [len(v) for v in FACTORS.values()]})
    fac = st.radio("Escolha um fator para ver seus indicadores", list(FACTORS), index=0,
                   format_func=lambda f: f"{f} ({len(FACTORS[f])})")
with right:
    rows = []
    for col in FACTORS[fac]:
        s = cohort[col]
        ex = f"{s.median():.1f}".replace(".", ",") if pd.api.types.is_numeric_dtype(s) else s.mode().iloc[0]
        rows.append({"Indicador": label(col), "Valor típico (mediana)": ex, "Nome técnico": col})
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True, height=330)

st.markdown("#### Quais sinais isolados separam melhor? (e como mudam com o tempo)")
sep = pd.read_csv(ROOT / "research" / "inspection" / "oulad_univariate_separation_by_cutoff.csv")
a, b = st.columns([1.5, 1])
with a:
    wk = st.segmented_control("Semana", ["Semana 2", "Semana 4", "Semana 6"], default="Semana 4")
    v = sep[sep["week_label"] == (wk or "Semana 4")].sort_values("separation", ascending=False)
    st.altair_chart(alt.Chart(v).mark_bar(color="#2b6cb0").encode(
        alt.Y("indicator:N", sort=list(v["indicator"]), title=None, axis=alt.Axis(labelLimit=260, labelOverlap=False)),
        alt.X("separation:Q", title="Força de separação (0 a 1)", scale=alt.Scale(domain=[0, 0.45])),
        tooltip=["indicator", alt.Tooltip("separation:Q", format=".3f"), alt.Tooltip("coverage:Q", format=".0%",
                                                                                     title="cobertura")],
    ).properties(height=270), use_container_width=True)
with b:
    st.markdown(
        "- Na **semana 2** só há sinal de **engajamento** (quase nenhuma avaliação venceu).\n"
        "- Na **semana 4** surge o sinal **acadêmico**: avaliação vencida e não entregue passa de 0,01 para "
        "0,20.\n"
        "- Nenhum indicador sozinho passa de ~0,36: por isso **combinamos** todos num modelo.\n"
        "- A **nota** separa bem (0,36), mas ficou de fora: o dataset não diz **quando** a nota foi divulgada, "
        "então não dá para garantir que ela já era conhecida na semana 4 (risco de vazamento)."
    )

glossary({
    "Feature (indicador)": "cada característica numérica que descreve o estudante e entra no modelo.",
    "Feature engineering": "o trabalho de criar esses indicadores a partir dos dados brutos.",
    "Agregação \"as-of\"": "calcular cada indicador \"como estava\" na data do corte, ignorando o depois.",
    "Mediana": "o valor do meio quando ordenamos todos; menos afetada por extremos que a média.",
})
footer("features")
