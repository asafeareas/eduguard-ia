import altair as alt
import streamlit as st

from app.common import (ACTIONS, BAND_LABELS, band_badge, factor_effects, feature_detail, get_cohort, get_model, pct,
                        pp)
from app.slides import footer, glossary, header
from src.dashboard.labels import FACTORS

cohort, model = get_cohort(), get_model()
header("aluno", "Demonstração: a ficha do estudante",
       "Todo alerta vem com o porquê: quais fatores aumentaram ou reduziram o risco deste estudante e o que a "
       "equipe pode fazer.")

RESULT_PT = {"Withdrawn": "Cancelou o módulo", "Fail": "Reprovado", "Pass": "Aprovado",
             "Distinction": "Aprovado com distinção"}


def pick_student() -> str:
    ordered = cohort.sort_values("p", ascending=False)
    keys = ordered["key"].tolist()
    default = st.session_state.get("student_key", keys[0])
    c1, c2 = st.columns([1, 3])
    mod = c1.selectbox("Módulo", ["Todos"] + sorted(cohort["code_module"].unique()))
    if mod != "Todos":
        ordered = ordered[ordered["code_module"] == mod]
        keys = ordered["key"].tolist()
    labels = {k: f"{k}  —  risco {pct(p)} ({BAND_LABELS[b].lower()})"
              for k, p, b in zip(ordered["key"], ordered["p"], ordered["band"])}
    key = c2.selectbox("Estudante (ordenado do maior para o menor risco)", keys,
                       index=keys.index(default) if default in keys else 0, format_func=labels.get)
    st.session_state["student_key"] = key
    return key


key = pick_student()
row = cohort[cohort["key"] == key]
r = row.iloc[0]
p = float(r["p"])

st.divider()
a, b = st.columns([1, 2])
with a:
    st.markdown(f"### {pct(p)}")
    st.markdown("probabilidade estimada de cancelar o módulo")
    st.markdown(band_badge(r["band"]), unsafe_allow_html=True)
    st.markdown("")
    ratio = p / model.train_prevalence
    st.markdown(f"**{ratio:.1f}×**".replace(".", ",") + f" o risco médio de referência ({pct(model.train_prevalence)})")
    st.caption(f"Módulo **{r['code_module']}** · oferta **{r['code_presentation']}** · situação na semana 4")

with b:
    eff = factor_effects(model, row)
    eff["rotulo"] = eff["pp"].map(pp)
    st.markdown("**O que mais pesou nesta estimativa**")
    st.caption("Cada barra mostra quanto o fator mudou a probabilidade em pontos percentuais (p.p.), comparando "
               "com um estudante médio. Vermelho aumenta o risco; verde reduz.")
    base = alt.Chart(eff).encode(alt.Y("fator:N", sort=eff["fator"].tolist(), title=None,
                                       axis=alt.Axis(labelLimit=260, labelOverlap=False)))
    bars = base.mark_bar().encode(
        alt.X("pp:Q", title="Efeito na probabilidade", axis=alt.Axis(format="+%")),
        alt.Color("direcao:N", scale=alt.Scale(domain=["aumenta o risco", "reduz o risco"],
                                               range=["#d64545", "#2e9d5b"]), legend=alt.Legend(orient="bottom",
                                                                                               title=None)),
        tooltip=["fator", alt.Tooltip("rotulo:N", title="Efeito")],
    )
    st.altair_chart((bars + base.mark_text(align="left", dx=4).encode(
        alt.X("pp:Q"), text="rotulo:N")).properties(height=330), use_container_width=True)

st.subheader("💡 Ações sugeridas para a equipe")
ups = eff[eff["pp"] > 0.005].head(3)
if ups.empty:
    st.success("Nenhum fator relevante elevando o risco. Acompanhamento de rotina.")
for f in ups["fator"]:
    st.markdown(f"- **{f}:** {ACTIONS.get(f, 'Acompanhamento individual.')}")

with st.expander("🔎 Ver os indicadores de cada fator"):
    fac = st.selectbox("Fator", list(FACTORS), index=list(FACTORS).index(eff["fator"].iloc[0])
                       if eff["fator"].iloc[0] in FACTORS else 0)
    st.dataframe(feature_detail(model, row, cohort, fac), hide_index=True, use_container_width=True)
    st.caption("Os indicadores são correlacionados entre si; por isso a explicação é feita por fator, e um "
               "indicador isolado pode ter sinal pouco intuitivo.")

with st.expander("📜 Desfecho real (dado histórico, só para validar a demonstração)"):
    st.write(f"Resultado final em 2014: **{RESULT_PT.get(r['final_result'], r['final_result'])}**.")
    st.caption("Em uso real esse resultado não existiria no momento do alerta (semana 4).")

if st.button("🎛️ Simular cenários para este estudante"):
    st.switch_page("app/views/simulador.py")

glossary({
    "Ponto percentual (p.p.)": "diferença absoluta entre porcentagens: de 20% para 30% são +10 p.p.",
    "Explicabilidade": "capacidade de mostrar por que o modelo chegou a um resultado; aqui, somando a "
                       "contribuição de cada indicador (peso × valor do estudante).",
    "Fator": "grupo de indicadores relacionados (ex.: todos os de entrega de avaliações), somados para a "
             "explicação ficar estável e fácil de ler.",
})
footer("aluno")
