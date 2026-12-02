import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from app.common import get_cohort, pct
from app.slides import footer, glossary, header

header("metricas", "Como medimos se o modelo funciona",
       "Acurácia engana quando o evento é raro. Por isso medimos precisão e recall, e escolhemos o limite de "
       "alerta conforme a capacidade da equipe.")

cohort = get_cohort()
y, p = cohort["withdrew"].to_numpy(), cohort["p"].to_numpy()
prev = y.mean()

st.markdown(f"##### ⚠️ A armadilha da acurácia: só {pct(prev, 0)} cancelam. Um \"modelo\" que diz *ninguém vai "
            f"cancelar* acerta **{pct(1 - prev, 0)}**… e não ajuda nenhum estudante.")

left, right = st.columns([1, 1.15])
with left:
    st.markdown("#### Mova o limite de alerta")
    thr = st.slider("Alertar quando a probabilidade for maior ou igual a", 0.05, 0.60, 0.35, 0.01,
                    format="%.2f")
    alert = p >= thr
    tp, fp = int((alert & (y == 1)).sum()), int((alert & (y == 0)).sum())
    fn, tn = int((~alert & (y == 1)).sum()), int((~alert & (y == 0)).sum())
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn)
    cm = pd.DataFrame({
        "real": ["Cancelou", "Cancelou", "Não cancelou", "Não cancelou"],
        "alerta": ["Com alerta", "Sem alerta", "Com alerta", "Sem alerta"],
        "n": [tp, fn, fp, tn],
        "tipo": ["✅ Acerto (alerta certo)", "❌ Perdido (sem alerta)", "⚠️ Alarme falso", "✅ Acerto (sem alerta)"],
    })
    cm["rot"] = [f"{v:,}".replace(",", ".") for v in cm["n"]]
    base = alt.Chart(cm).encode(alt.X("alerta:N", title=None, axis=alt.Axis(labelAngle=0, orient="top")),
                                alt.Y("real:N", title="Desfecho real"))
    heat = base.mark_rect(stroke="white", strokeWidth=3).encode(
        alt.Color("tipo:N", scale=alt.Scale(
            domain=["✅ Acerto (alerta certo)", "❌ Perdido (sem alerta)", "⚠️ Alarme falso", "✅ Acerto (sem alerta)"],
            range=["#2e9d5b", "#d64545", "#e0a100", "#9ae6b4"]), legend=alt.Legend(orient="bottom", columns=2,
                                                                                    title=None)))
    txt = base.mark_text(fontSize=20, fontWeight="bold").encode(text="rot:N")
    st.altair_chart((heat + txt).properties(height=230), use_container_width=True)

with right:
    m1, m2, m3 = st.columns(3)
    m1.metric("Alertas emitidos", f"{tp + fp:,}".replace(",", "."))
    m2.metric("Precisão", pct(prec), help="dos alertados, quantos de fato cancelaram")
    m3.metric("Recall", pct(rec), help="dos que cancelaram, quantos foram alertados")
    # precision-recall curve
    order = np.argsort(-p)
    ys = y[order]
    tps = np.cumsum(ys)
    k = np.arange(1, len(ys) + 1)
    pr = pd.DataFrame({"recall": tps / ys.sum(), "precisão": tps / k}).iloc[::40]
    curve = alt.Chart(pr).mark_line(color="#2b6cb0", strokeWidth=3).encode(
        alt.X("recall:Q", title="Recall (casos alcançados)", axis=alt.Axis(format="%")),
        alt.Y("precisão:Q", title="Precisão (alertas corretos)", axis=alt.Axis(format="%"),
              scale=alt.Scale(domain=[0, 0.8])))
    chance = alt.Chart(pd.DataFrame({"y": [prev]})).mark_rule(strokeDash=[5, 4], color="#a0aec0").encode(y="y:Q")
    dot = alt.Chart(pd.DataFrame({"recall": [rec], "precisão": [prec]})).mark_point(
        size=250, filled=True, color="#d64545").encode(x="recall:Q", y="precisão:Q")
    st.altair_chart((curve + chance + dot).properties(height=250, title="Curva precisão × recall"),
                    use_container_width=True)
    st.caption("Ponto vermelho = limite escolhido. Linha cinza = acaso. Limite baixo: alcança mais casos, com mais "
               "alarmes falsos. Limite alto: alertas mais certeiros, mas perde casos.")

glossary({
    "Matriz de confusão": "tabela que cruza o que o modelo previu com o que realmente aconteceu.",
    "Precisão": "entre os estudantes alertados, a porcentagem que de fato cancelou.",
    "Recall (sensibilidade)": "entre os que cancelaram, a porcentagem que recebeu alerta.",
    "PR-AUC": "área sob a curva precisão × recall: resume a curva num número; o acaso vale a taxa de "
              f"cancelamento ({pct(prev, 0)}).",
    "ROC-AUC": "chance de o modelo dar risco maior a um estudante que cancela do que a um que não cancela "
               "(0,5 = acaso).",
})
footer("metricas")
