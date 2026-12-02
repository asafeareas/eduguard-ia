import streamlit as st

from app.common import get_summary, pct
from app.slides import COURSE, CSS, PAGES, PRESENTERS, big_number, footer

st.markdown(CSS, unsafe_allow_html=True)
m = get_summary()["model"]

st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)
st.markdown("<div style='font-size:4rem;font-weight:800;color:#1a365d;line-height:1'>🎓 EduGuard IA</div>",
            unsafe_allow_html=True)
st.markdown("<div style='font-size:1.6rem;color:#2b6cb0;margin:.6rem 0 1.4rem 0'>"
            "Inteligência artificial para identificar <b>cedo</b> estudantes em risco de evasão</div>",
            unsafe_allow_html=True)
if PRESENTERS:
    st.markdown("**Apresentação:** " + " · ".join(PRESENTERS))
if COURSE:
    st.caption(COURSE)

st.markdown("<div class='eg-key'>💬 Em uma frase: usamos o que o estudante faz nas <b>4 primeiras semanas</b> "
            "para estimar a chance de ele desistir, e explicamos <b>por quê</b>, para que a equipe pedagógica "
            "possa agir enquanto ainda há tempo.</div>", unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)
with c1:
    big_number("32.593", "matrículas reais analisadas (dataset público OULAD)")
with c2:
    big_number(f"{m['top_10pct']['precision'] / m['prevalence']:.1f}×".replace(".", ","),
               "mais acertos que o acaso ao priorizar os 10% de maior risco")
with c3:
    big_number("166", "testes automatizados (dados, modelo e painel), incluindo checagens contra \"cola\" do futuro")

st.subheader("Roteiro")
sections = list(dict.fromkeys(p[0] for p in PAGES))
cols = st.columns(len(sections))
for i, (col, sec) in enumerate(zip(cols, sections)):
    titles = [p[2] for p in PAGES if p[0] == sec]
    col.markdown(f"**{i + 1}. {sec}**")
    col.caption(" · ".join(titles))

footer("capa")
