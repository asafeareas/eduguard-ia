import altair as alt
import pandas as pd
import streamlit as st

from app.slides import footer, glossary, header

header("vazamento", "O maior risco: vazamento de dados",
       "Se o modelo \"espiar\" informações do futuro, parece excelente no laboratório e é inútil na vida real. "
       "Por isso, recortamos os dados exatamente no dia da previsão.")

left, right = st.columns([1.3, 1])
with left:
    st.markdown("#### Escolha o dia da previsão e veja o que o modelo pode usar")
    week = st.select_slider("Momento da previsão", options=[2, 4, 6], value=4, format_func=lambda w: f"Semana {w}")
    cutoff = 7 * week - 1
    tl = pd.DataFrame([
        {"ini": -30, "fim": cutoff, "trecho": "Permitido: já aconteceu"},
        {"ini": cutoff, "fim": 260, "trecho": "Proibido: ainda é futuro"},
    ])
    ch = alt.Chart(tl).mark_bar(height=46).encode(
        alt.X("ini:Q", title="Dia do curso (0 = início das aulas; o módulo dura cerca de 260 dias)",
              scale=alt.Scale(domain=[-30, 260])),
        alt.X2("fim:Q"),
        alt.Color("trecho:N", scale=alt.Scale(domain=["Permitido: já aconteceu", "Proibido: ainda é futuro"],
                                              range=["#2e9d5b", "#e2e8f0"]),
                  legend=alt.Legend(orient="bottom", title=None)),
    )
    mark = alt.Chart(pd.DataFrame({"x": [cutoff], "t": [f"dia {cutoff}"]})).mark_rule(color="#d64545", size=3)\
        .encode(x="x:Q")
    lab = alt.Chart(pd.DataFrame({"x": [cutoff], "t": [f"previsão (dia {cutoff})"]})).mark_text(
        dy=-34, color="#d64545", fontWeight="bold").encode(x="x:Q", text="t:N")
    st.altair_chart((ch + mark + lab).properties(height=130), use_container_width=True)

    # Source: docs/TEMPORAL_FEASIBILITY.md §2 and §3
    remaining = {2: 55.2, 4: 49.5, 6: 44.4}[week]
    a, b = st.columns(2)
    a.markdown("**✅ Pode usar**\n- cliques até o dia do corte\n- entregas com prazo até o corte\n"
               "- dados de matrícula e da disciplina")
    b.markdown("**⛔ Não pode usar**\n- notas e entregas posteriores\n- total de cliques do semestre\n"
               "- último dia de acesso no curso inteiro")
    st.caption(f"Na semana {week}, cerca de {remaining:.1f}% dos cancelamentos ainda estão por vir. "
               "Quanto mais cedo, mais tempo para agir, mas com menos informação.".replace(".", ",", 1))

with right:
    st.markdown("#### A prova: com o futuro, o resultado fica \"bom demais\"")
    # Source: docs/DATA_LEAKAGE_AUDIT.md §1 (separation strength, same population, week 4)
    ev = pd.DataFrame([
        ("Cliques até a semana 4", 0.244, "permitido"),
        ("Entregas até a semana 4", 0.133, "permitido"),
        ("Cliques no módulo inteiro", 0.679, "vazamento"),
        ("Entregas no módulo inteiro", 0.901, "vazamento"),
        ("Último dia de acesso (módulo inteiro)", 0.982, "vazamento"),
    ], columns=["indicador", "força", "tipo"])
    st.altair_chart(alt.Chart(ev).mark_bar().encode(
        alt.Y("indicador:N", sort=list(ev["indicador"]), title=None, axis=alt.Axis(labelLimit=260, labelOverlap=False)),
        alt.X("força:Q", title="Força de separação (0 a 1)", scale=alt.Scale(domain=[0, 1])),
        alt.Color("tipo:N", scale=alt.Scale(domain=["permitido", "vazamento"], range=["#2e9d5b", "#d64545"]),
                  legend=alt.Legend(orient="bottom", title=None)),
        tooltip=["indicador", alt.Tooltip("força:Q", format=".3f")],
    ).properties(height=270), use_container_width=True)
    st.markdown("O \"último dia de acesso\" separa quase perfeitamente (0,98) porque **é praticamente a data do "
                "cancelamento**. Um modelo com ele seria uma fraude involuntária.")

glossary({
    "Vazamento de dados (data leakage)": "quando o modelo aprende com informação que não estaria disponível no "
                                         "momento real da previsão. É como fazer a prova com o gabarito.",
    "Corte temporal": "a data-limite da previsão; tudo depois dela é ignorado (aqui, dia 13, 27 ou 41).",
    "Força de separação": "o quanto um único indicador, sozinho, distingue quem cancela de quem não cancela "
                          "(baseada na AUC, explicada na parte de métricas).",
})
footer("vazamento")
