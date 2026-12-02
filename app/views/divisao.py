import pandas as pd
import streamlit as st

from app.slides import card, footer, glossary, header

header("divisao", "Como separamos treino e teste",
       "Treinamos com 2013 e testamos com 2014, simulando o uso real: aprender com o passado para prever o "
       "futuro. Nenhum estudante aparece nos dois lados.")

# Source: docs/MODELING_METHODOLOGY.md §2 (week 4 split audit)
parts = pd.DataFrame([
    ("2013", "Treino", 7085, "o modelo aprende os padrões"),
    ("2013", "Validação", 2362, "escolhemos o melhor modelo e ajuste"),
    ("2013", "Calibração", 2360, "ajustamos faixas e limites de alerta"),
    ("2014", "Teste", 14185, "nota final: dados nunca vistos"),
    ("2014", "Excluídos", 1449, "estudantes que já estavam em 2013"),
], columns=["ano", "parte", "n", "papel"])
COL = {"Treino": "#2b6cb0", "Validação": "#63b3ed", "Calibração": "#90cdf4", "Teste": "#2e9d5b",
       "Excluídos": "#cbd5e0"}

TOTAL = parts.groupby("ano")["n"].sum().max()


def bar_row(year: str) -> str:
    segs = "".join(
        f"<div title='{r.parte}: {r.n:,} ({r.papel})' style='width:{100 * r.n / TOTAL:.2f}%;background:{COL[r.parte]};"
        f"color:{'#1a202c' if r.parte in ('Calibração', 'Excluídos', 'Validação') else '#fff'};padding:.55rem .3rem;"
        f"font-size:.8rem;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis'>"
        f"{r.parte} · {r.n:,}</div>".replace(",", ".")
        for r in parts[parts["ano"] == year].itertuples())
    return (f"<div style='display:flex;align-items:center;margin:.35rem 0'><div style='width:3.5rem;font-weight:700;"
            f"font-size:1.1rem'>{year}</div><div style='display:flex;flex:1;border-radius:6px;overflow:hidden'>"
            f"{segs}</div></div>")


st.markdown(bar_row("2013") + bar_row("2014"), unsafe_allow_html=True)
st.caption("Largura proporcional ao número de matrículas na semana 4. Passe o mouse sobre cada parte.")

c = st.columns(4)
with c[0]:
    card("🎓 Treino (60% de 2013)", "7.085 matrículas. É onde o modelo aprende.")
with c[1]:
    card("🧪 Validação (20%)", "2.362. Compara modelos e escolhe os ajustes, sem tocar no teste.")
with c[2]:
    card("🎚️ Calibração (20%)", "2.360. Define faixas de risco e limite de alerta.")
with c[3]:
    card("🏁 Teste (2014)", "14.185. Usado **uma única vez**, no final, como prova.")

st.markdown("")
a, b = st.columns(2)
with a:
    st.markdown("#### Por que separar por ano?")
    st.markdown("Na vida real o modelo é treinado com turmas passadas e usado em turmas novas. Testar com um ano "
                "**posterior** mostra se ele continua funcionando quando o tempo passa.")
with b:
    st.markdown("#### Por que separar por estudante?")
    st.markdown("1.368 estudantes cursaram disciplinas em 2013 **e** 2014. Se o mesmo aluno estivesse no treino e "
                "no teste, o modelo poderia \"reconhecê-lo\" em vez de aprender padrões. Eles foram retirados do "
                "teste principal e avaliados à parte.")

glossary({
    "Treino / validação / teste": "três fatias separadas: uma para aprender, uma para escolher entre opções e uma "
                                  "para a avaliação final, sem nenhum contato prévio.",
    "Overfitting (sobreajuste)": "quando o modelo \"decora\" os exemplos de treino e vai mal em casos novos. O "
                                "teste separado é o que denuncia isso.",
    "Calibração": "ajuste para que uma probabilidade de 30% signifique, de fato, cerca de 30% de casos reais.",
})
footer("divisao")
