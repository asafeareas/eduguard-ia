import altair as alt
import pandas as pd
import streamlit as st

from app.common import BAND_LABELS, band_badge, factor_effects, get_cohort, get_model, pct, pp, simulate
from app.slides import footer, glossary, header

cohort, model = get_cohort(), get_model()
header("simulador", "Demonstração: simulador \"e se?\"",
       "E se este estudante tivesse entregado a avaliação e acessado o curso toda semana? Mexa nos controles e "
       "veja o risco mudar na hora.")
st.caption("Simulação aproximada para fins didáticos: o modelo mede **associação**, não causa. Mudar o "
           "comportamento não garante o resultado, mas mostra o que o modelo considera importante.")

ordered = cohort.sort_values("p", ascending=False)
keys = ordered["key"].tolist()
default = st.session_state.get("student_key", keys[0])
labels = {k: f"{k}  —  risco {pct(p)} ({BAND_LABELS[b].lower()})"
          for k, p, b in zip(ordered["key"], ordered["p"], ordered["band"])}
key = st.selectbox("Estudante", keys, index=keys.index(default) if default in keys else 0, format_func=labels.get)
st.session_state["student_key"] = key
row = cohort[cohort["key"] == key]
r = row.iloc[0]

st.divider()
ctrl, out = st.columns([1, 1.3])
with ctrl:
    st.markdown("#### Comportamento até a semana 4")
    clicks = st.slider("Volume de acesso ao ambiente virtual (× o atual)", 0.0, 3.0, 1.0, 0.1,
                       help=f"Atual: {int(r['eng_total_clicks'])} cliques", key=f"sim_clicks_{key}")
    weeks = st.slider("Semanas com atividade (de 4)", 0, 4, int(r["eng_active_weeks"]), key=f"sim_weeks_{key}")
    days = st.slider("Dias desde o último acesso", 0, 28, int(min(28, r["eng_days_since_last_activity"])),
                     key=f"sim_days_{key}")
    submitted = None
    if r["asm_first_due_passed"] == 1:
        submitted = st.toggle("Entregou a 1ª avaliação", value=bool(r["asm_first_submitted"] == 1),
                              key=f"sim_sub_{key}")
    else:
        st.info("O prazo da 1ª avaliação deste módulo ainda não venceu na semana 4.")
    if st.button("↺ Voltar aos valores reais"):
        for k in [k for k in st.session_state if str(k).startswith("sim_")]:
            del st.session_state[k]
        st.rerun()

new_row = simulate(row, cohort, clicks, weeks, days, submitted)
p0 = float(r["p"])
p1 = float(model.predict_proba(new_row[model.predictors])[0])
b1 = str(model.band([p1])[0])

with out:
    st.markdown("#### Resultado")
    m1, m2 = st.columns(2)
    m1.metric("Risco real (semana 4)", pct(p0))
    m2.metric("Risco simulado", pct(p1), pp(p1 - p0) if abs(p1 - p0) >= 0.0005 else None,
              delta_color="inverse")
    st.markdown(band_badge(b1), unsafe_allow_html=True)
    gauge = pd.DataFrame({"cenário": ["Real", "Simulado"], "p": [p0, p1]})
    chart = alt.Chart(gauge).mark_bar(size=26).encode(
        alt.X("p:Q", scale=alt.Scale(domain=[0, max(0.6, p0 + 0.05, p1 + 0.05)]), axis=alt.Axis(format="%"),
              title="Probabilidade de cancelamento"),
        alt.Y("cenário:N", title=None, sort=["Real", "Simulado"]),
        alt.Color("cenário:N", scale=alt.Scale(range=["#a0aec0", "#2b6cb0"]), legend=None),
    )
    rules = alt.Chart(pd.DataFrame({"x": [model.bands["low_upper"], model.bands["high_lower"]],
                                    "t": ["limite moderado", "limite alto"]})).mark_rule(
        strokeDash=[4, 4], color="#c05621").encode(x="x:Q", tooltip="t:N")
    st.altair_chart((chart + rules).properties(height=150), use_container_width=True)

    eff0 = factor_effects(model, row).set_index("fator")["pp"]
    eff1 = factor_effects(model, new_row).set_index("fator")["pp"]
    comp = pd.DataFrame({"Real": eff0, "Simulado": eff1}).reset_index(names="fator").melt(
        "fator", var_name="cenário", value_name="pp")
    st.markdown("**Efeito de cada fator (p.p.)**")
    st.altair_chart(alt.Chart(comp).mark_bar().encode(
        alt.Y("fator:N", title=None, axis=alt.Axis(labelLimit=240, labelOverlap=False)),
        alt.YOffset("cenário:N"),
        alt.X("pp:Q", axis=alt.Axis(format="+%"), title=None),
        alt.Color("cenário:N", scale=alt.Scale(range=["#a0aec0", "#2b6cb0"]), legend=alt.Legend(orient="bottom")),
        tooltip=["fator", "cenário", alt.Tooltip("pp:Q", format="+.1%")],
    ).properties(height=380), use_container_width=True)

glossary({
    "Simulação contrafactual (\"e se?\")": "alterar uma ou mais características de um caso e recalcular a "
                                            "previsão, mantendo todo o resto igual.",
    "Associação × causa": "o modelo aprendeu que quem entrega avaliações cancela menos; isso não prova que a "
                          "entrega, sozinha, impede o cancelamento.",
})
footer("simulador")
