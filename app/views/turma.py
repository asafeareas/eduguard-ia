import altair as alt
import pandas as pd
import streamlit as st

from app.common import BAND_COLORS, BAND_LABELS, get_cohort, get_model, pct, sidebar_note

cohort, model = get_cohort(), get_model()
sidebar_note()

st.title("📊 Painel da turma")
st.caption("Coorte de teste: matrículas de 2014, nunca vistas no treino. Situação na **semana 4** do módulo. "
           "IDs pseudônimos do OULAD.")

f1, f2 = st.columns([3, 1])
modules = sorted(cohort["code_module"].unique())
sel_mod = f1.multiselect("Disciplinas (módulos)", modules, default=modules)
sel_sem = f2.multiselect("Oferta", ["2014B", "2014J"], default=["2014B", "2014J"],
                         help="B = início em fevereiro · J = início em outubro")
df = cohort[cohort["code_module"].isin(sel_mod) & cohort["code_presentation"].isin(sel_sem)]
if df.empty:
    st.warning("Nenhuma matrícula com esses filtros.")
    st.stop()

counts = df["band"].value_counts()
k1, k2, k3, k4 = st.columns(4)
k1.metric("Estudantes", f"{len(df):,}".replace(",", "."))
k2.metric("🔴 Risco alto", f"{counts.get('high', 0):,}".replace(",", "."), pct(counts.get("high", 0) / len(df)),
          delta_color="off", delta_arrow="off")
k3.metric("🟡 Risco moderado", f"{counts.get('moderate', 0):,}".replace(",", "."),
          pct(counts.get("moderate", 0) / len(df)), delta_color="off", delta_arrow="off")
k4.metric("🟢 Risco baixo", f"{counts.get('low', 0):,}".replace(",", "."), pct(counts.get("low", 0) / len(df)),
          delta_color="off", delta_arrow="off")

left, right = st.columns(2)
with left:
    st.subheader("Distribuição do risco")
    hist = alt.Chart(df.assign(faixa=df["band"].map(BAND_LABELS))).mark_bar().encode(
        alt.X("p:Q", bin=alt.Bin(step=0.025), title="Probabilidade estimada de cancelamento",
              axis=alt.Axis(format="%")),
        alt.Y("count():Q", title="Estudantes"),
        alt.Color("faixa:N", title="Faixa", sort=["Baixo", "Moderado", "Alto"],
                  scale=alt.Scale(domain=["Baixo", "Moderado", "Alto"],
                                  range=[BAND_COLORS[b] for b in ("low", "moderate", "high")])),
        tooltip=[alt.Tooltip("count():Q", title="Estudantes")],
    ).properties(height=280)
    st.altair_chart(hist, use_container_width=True)

with right:
    st.subheader("A faixa acerta? (desfecho real)")
    obs = (df.groupby("band")["withdrew"].agg(["mean", "size"]).reindex(["low", "moderate", "high"]).dropna()
           .reset_index().assign(faixa=lambda d: d["band"].map(BAND_LABELS)))
    bars = alt.Chart(obs).mark_bar().encode(
        alt.X("faixa:N", sort=["Baixo", "Moderado", "Alto"], title=None, axis=alt.Axis(labelAngle=0)),
        alt.Y("mean:Q", title="% que de fato cancelou", axis=alt.Axis(format="%")),
        alt.Color("band:N", scale=alt.Scale(domain=list(BAND_COLORS), range=list(BAND_COLORS.values())),
                  legend=None),
        tooltip=[alt.Tooltip("mean:Q", format=".1%", title="Cancelou"), alt.Tooltip("size:Q", title="Estudantes")],
    )
    text = bars.mark_text(dy=-8).encode(text=alt.Text("mean:Q", format=".0%"), color=alt.value("#1a202c"))
    st.altair_chart((bars + text).properties(height=280), use_container_width=True)
    st.caption("Mesmo no risco alto, cerca de 6 em cada 10 estudantes **não** cancelam: o alerta prioriza "
               "atenção, não prevê o destino de ninguém.")

st.divider()
st.subheader("🎯 Quantos estudantes a equipe consegue acompanhar?")
cap = st.slider("Capacidade de acompanhamento (% da turma, priorizando os de maior risco)", 1, 50, 10, format="%d%%")
n_flag = max(1, round(len(df) * cap / 100))
ranked = df.sort_values("p", ascending=False)
flagged = ranked.head(n_flag)
hits, total_pos = int(flagged["withdrew"].sum()), int(df["withdrew"].sum())
prev = df["withdrew"].mean()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Estudantes acompanhados", f"{n_flag:,}".replace(",", "."))
c2.metric("Dos quais cancelariam", f"{hits:,}".replace(",", "."), f"precisão {pct(hits / n_flag)}", delta_color="off", delta_arrow="off")
c3.metric("Casos de cancelamento alcançados", pct(hits / total_pos if total_pos else 0),
          f"{hits} de {total_pos}", delta_color="off", delta_arrow="off")
c4.metric("Comparado a escolher ao acaso", f"{(hits / n_flag) / prev:.1f}×".replace(".", ",") if prev else "—",
          f"acaso: ~{round(prev * n_flag)} casos", delta_color="off", delta_arrow="off")

st.subheader("Lista priorizada")
st.caption("Clique em uma linha para abrir a ficha do estudante.")
show = flagged[["key", "p", "band", "risk_up", "risk_down"]].rename(columns={
    "key": "Estudante · oferta", "p": "Risco",
    "band": "Faixa", "risk_up": "Principais fatores de risco", "risk_down": "Fatores de proteção"})
show["Faixa"] = show["Faixa"].map(BAND_LABELS)
event = st.dataframe(
    show, hide_index=True, use_container_width=True, on_select="rerun", selection_mode="single-row",
    column_config={"Risco": st.column_config.ProgressColumn("Risco", format="percent", min_value=0, max_value=1)},
    height=420,
)
if event.selection.rows:
    st.session_state["student_key"] = show.iloc[event.selection.rows[0]]["Estudante · oferta"]
    st.switch_page("app/views/aluno.py")

st.download_button("⬇️ Baixar lista (CSV)", show.to_csv(index=False).encode("utf-8-sig"),
                   file_name=f"eduguard_lista_{cap}pct.csv", mime="text/csv")
