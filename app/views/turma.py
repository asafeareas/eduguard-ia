import altair as alt
import streamlit as st

from app.common import BAND_COLORS, BAND_LABELS, get_cohort, get_model, pct
from app.slides import footer, glossary, header

cohort, model = get_cohort(), get_model()
header("turma", "Demonstração: o painel da turma",
       "É assim que a equipe pedagógica veria a turma na semana 4: quem priorizar, quantos dá para acompanhar e "
       "por quê.")
st.caption("Dados: matrículas de 2014 que o modelo nunca viu no treino (IDs pseudônimos do OULAD). Como já sabemos "
           "o que aconteceu com elas, dá para conferir se os alertas acertaram.")

with st.expander("🔧 Filtrar disciplinas e ofertas", expanded=False):
    f1, f2 = st.columns([3, 1])
    modules = sorted(cohort["code_module"].unique())
    sel_mod = f1.multiselect("Disciplinas (módulos)", modules, default=modules)
    sel_sem = f2.multiselect("Oferta", ["2014B", "2014J"], default=["2014B", "2014J"],
                             help="B = início em fevereiro · J = início em outubro")
df = cohort[cohort["code_module"].isin(sel_mod) & cohort["code_presentation"].isin(sel_sem)]
if df.empty:
    st.warning("Nenhuma matrícula com esses filtros.")
    st.stop()

# ---------------------------------------------------------------- step 1
st.markdown("### <span class='eg-step'>1</span> Como está a turma?", unsafe_allow_html=True)
counts = df["band"].value_counts()
left, right = st.columns([1, 1.2])
with left:
    k = st.columns(3)
    for col, b, icon in zip(k, ("high", "moderate", "low"), ("🔴", "🟡", "🟢")):
        col.metric(f"{icon} {BAND_LABELS[b]}", f"{counts.get(b, 0):,}".replace(",", "."),
                   pct(counts.get(b, 0) / len(df)), delta_color="off", delta_arrow="off")
    st.markdown(f"**{len(df):,}".replace(",", ".") + "** matrículas. As faixas usam limites fixos: "
                f"abaixo de {pct(model.bands['low_upper'], 0)} = baixo; a partir de "
                f"{pct(model.bands['high_lower'], 0)} = alto (o dobro da média).")
with right:
    obs = (df.groupby("band")["withdrew"].agg(["mean", "size"]).reindex(["low", "moderate", "high"]).dropna()
           .reset_index().assign(faixa=lambda d: d["band"].map(BAND_LABELS)))
    bars = alt.Chart(obs).mark_bar().encode(
        alt.X("faixa:N", sort=["Baixo", "Moderado", "Alto"], title=None, axis=alt.Axis(labelAngle=0)),
        alt.Y("mean:Q", title="% que de fato cancelou", axis=alt.Axis(format="%")),
        alt.Color("band:N", scale=alt.Scale(domain=list(BAND_COLORS), range=list(BAND_COLORS.values())), legend=None),
        tooltip=[alt.Tooltip("mean:Q", format=".1%", title="Cancelou"), alt.Tooltip("size:Q", title="Estudantes")],
    )
    text = bars.mark_text(dy=-8).encode(text=alt.Text("mean:Q", format=".0%"), color=alt.value("#1a202c"))
    st.altair_chart((bars + text).properties(height=220, title="A faixa acerta? (desfecho real em 2014)"),
                    use_container_width=True)

# ---------------------------------------------------------------- step 2
st.markdown("### <span class='eg-step'>2</span> Quantos a equipe consegue acompanhar?", unsafe_allow_html=True)
cap = st.slider("Capacidade da equipe (% da turma, começando pelos de maior risco)", 1, 50, 10, format="%d%%")
n_flag = max(1, round(len(df) * cap / 100))
flagged = df.sort_values("p", ascending=False).head(n_flag)
hits, total_pos = int(flagged["withdrew"].sum()), int(df["withdrew"].sum())
prev = df["withdrew"].mean()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Estudantes acompanhados", f"{n_flag:,}".replace(",", "."))
c2.metric("Dos quais cancelariam", f"{hits:,}".replace(",", "."), f"precisão {pct(hits / n_flag)}",
          delta_color="off", delta_arrow="off")
c3.metric("Cancelamentos alcançados", pct(hits / total_pos if total_pos else 0), f"recall: {hits} de {total_pos}",
          delta_color="off", delta_arrow="off")
c4.metric("Comparado ao sorteio", f"{(hits / n_flag) / prev:.1f}×".replace(".", ",") if prev else "—",
          f"sorteio acharia ~{round(prev * n_flag)}", delta_color="off", delta_arrow="off")

# ---------------------------------------------------------------- step 3
st.markdown("### <span class='eg-step'>3</span> Quem são e por quê? <small>(clique numa linha para abrir a ficha)"
            "</small>", unsafe_allow_html=True)
show = flagged[["key", "p", "band", "risk_up", "risk_down"]].rename(columns={
    "key": "Estudante · oferta", "p": "Risco", "band": "Faixa", "risk_up": "Principais fatores de risco",
    "risk_down": "Fatores de proteção"})
show["Faixa"] = show["Faixa"].map(BAND_LABELS)
event = st.dataframe(
    show, hide_index=True, use_container_width=True, on_select="rerun", selection_mode="single-row",
    column_config={"Risco": st.column_config.ProgressColumn("Risco", format="percent", min_value=0, max_value=1)},
    height=300,
)
if event.selection.rows:
    st.session_state["student_key"] = show.iloc[event.selection.rows[0]]["Estudante · oferta"]
    st.switch_page("app/views/aluno.py")
st.download_button("⬇️ Baixar lista (CSV)", show.to_csv(index=False).encode("utf-8-sig"),
                   file_name=f"eduguard_lista_{cap}pct.csv", mime="text/csv")

glossary({
    "Faixa de risco": "agrupamento da probabilidade em baixo/moderado/alto para facilitar a leitura.",
    "Precisão e recall": "dos acompanhados, quantos cancelariam; dos que cancelariam, quantos foram acompanhados.",
    "Fator de proteção": "característica do estudante que reduz o risco estimado (ex.: entregou as avaliações).",
})
footer("turma")
