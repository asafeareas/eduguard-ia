"""Presentation layer: slide order, slide header, key message, glossary and prev/next footer.

Every page under app/views is one "slide". The order below is the order of the talk; the
navigation bar, the progress indicator and the prev/next buttons are all derived from it.
"""

from __future__ import annotations

import streamlit as st

# Optional: names shown on the cover slide (leave empty to hide).
PRESENTERS: list[str] = []
COURSE = ""  # e.g. "Disciplina X — Universidade Y" (leave empty to hide)

APPENDIX = "Apêndice"

# (section, file stem, title, icon). Main talk (~15 min) first; the appendix holds the detailed
# slides for questions and is reachable from the top menu, outside the prev/next sequence.
PAGES: list[tuple[str, str, str, str]] = [
    ("Introdução", "capa", "EduGuard IA", "🎓"),
    ("Introdução", "problema", "Problema e proposta", "❗"),
    ("Os dados", "dados", "Os dados", "🗂️"),
    ("Os dados", "exploracao", "O que os dados revelam", "📈"),
    ("O modelo", "vazamento", "Sem olhar o futuro", "🚰"),
    ("O modelo", "construcao", "Como construímos", "🤖"),
    ("O modelo", "resultados", "Resultados", "🏆"),
    ("O modelo", "responsabilidade", "Ética e Brasil", "⚖️"),
    ("Demonstração", "turma", "Painel da turma", "📊"),
    ("Demonstração", "aluno", "Ficha do estudante", "🧑‍🎓"),
    ("Demonstração", "simulador", "Simulador \"e se?\"", "🎛️"),
    ("Encerramento", "conclusao", "Conclusão", "🏁"),
    (APPENDIX, "fontes", "Fontes de dados avaliadas", "🔎"),
    (APPENDIX, "oulad", "Tabelas do OULAD", "🧾"),
    (APPENDIX, "qualidade", "Validação dos dados", "✅"),
    (APPENDIX, "features", "Os 46 indicadores", "🧮"),
    (APPENDIX, "divisao", "Divisão treino/teste", "✂️"),
    (APPENDIX, "modelos", "Modelos e curva logística", "📐"),
    (APPENDIX, "metricas", "Métricas e limite de alerta", "📏"),
    (APPENDIX, "resultados_detalhe", "Resultados em detalhe", "📊"),
    (APPENDIX, "etica", "Equidade em detalhe", "⚖️"),
    (APPENDIX, "brasil", "Validação brasileira", "🌎"),
]
STEMS = [p[1] for p in PAGES]
MAIN = [p[1] for p in PAGES if p[0] != APPENDIX]
EXTRA = [p[1] for p in PAGES if p[0] == APPENDIX]

CSS = """
<style>
.block-container {max-width: 1280px; padding-top: 3.2rem;}
html, body, [class*="css"] {font-size: 17px;}
.eg-kicker {color:#2b6cb0; font-weight:700; letter-spacing:.08em; text-transform:uppercase;
            font-size:.82rem; margin-bottom:-.6rem;}
.eg-key {background:#eaf2fb; border-left:6px solid #2b6cb0; padding:.85rem 1.2rem; border-radius:8px;
         font-size:1.12rem; margin:.2rem 0 1.1rem 0; color:#1a202c;}
.eg-card {border:1px solid #e2e8f0; border-radius:12px; padding:1rem 1.1rem; background:#fff; height:100%;}
.eg-card h4 {margin:0 0 .35rem 0; font-size:1.05rem;}
.eg-card p {margin:0; color:#4a5568; font-size:.93rem;}
.eg-num {font-size:2.3rem; font-weight:800; color:#1a365d; line-height:1.1;}
.eg-numlabel {color:#4a5568; font-size:.9rem;}
.eg-gloss {background:#fffaf0; border:1px solid #fbd38d; border-radius:10px; padding:.8rem 1.1rem; margin-top:.6rem;}
.eg-gloss-title {font-weight:700; color:#9c4221; margin-bottom:.35rem;}
.eg-gloss p {margin:.15rem 0; font-size:.92rem;}
.eg-step {display:inline-block; background:#2b6cb0; color:#fff; border-radius:50%; width:1.7rem; height:1.7rem;
          text-align:center; line-height:1.7rem; font-weight:700; margin-right:.4rem;}
</style>
"""


def page_path(stem: str) -> str:
    return f"app/views/{stem}.py"


def header(stem: str, title: str | None = None, message: str | None = None) -> None:
    """Slide header: section kicker, title and the one-sentence key message."""
    st.markdown(CSS, unsafe_allow_html=True)
    i = STEMS.index(stem)
    section, _, default_title, icon = PAGES[i]
    if section == APPENDIX:
        kicker = "Apêndice · material de apoio para perguntas"
    else:
        sec_no = list(dict.fromkeys(p[0] for p in PAGES if p[0] != APPENDIX)).index(section) + 1
        kicker = f"Parte {sec_no} · {section}"
    st.markdown(f"<div class='eg-kicker'>{kicker}</div>", unsafe_allow_html=True)
    st.title(f"{icon} {title or default_title}")
    if message:
        st.markdown(f"<div class='eg-key'>💬 {message}</div>", unsafe_allow_html=True)


def card(title: str, text: str) -> None:
    st.markdown(f"<div class='eg-card'><h4>{title}</h4><p>{text}</p></div>", unsafe_allow_html=True)


def big_number(value: str, label: str) -> None:
    st.markdown(f"<div class='eg-card'><div class='eg-num'>{value}</div><div class='eg-numlabel'>{label}</div></div>",
                unsafe_allow_html=True)


def step(n: int, text: str) -> None:
    st.markdown(f"<span class='eg-step'>{n}</span> {text}", unsafe_allow_html=True)


def glossary(terms: dict[str, str]) -> None:
    """Plain-language definitions of every technical term used on the slide."""
    items = "".join(f"<p><b>{k}</b>: {v}</p>" for k, v in terms.items())
    st.markdown(f"<div class='eg-gloss'><div class='eg-gloss-title'>📖 Termos técnicos desta tela</div>{items}</div>",
                unsafe_allow_html=True)


def footer(stem: str) -> None:
    """Progress + previous/next buttons. The main talk and the appendix are separate sequences."""
    track = MAIN if stem in MAIN else EXTRA
    title = {p[1]: p[2] for p in PAGES}
    i = track.index(stem)
    st.divider()
    a, b, c = st.columns([1, 3, 1])
    if i > 0 and a.button(f"◀ {title[track[i - 1]]}", use_container_width=True, key="nav_prev"):
        st.switch_page(page_path(track[i - 1]))
    with b:
        label = "Slide" if track is MAIN else "Apêndice"
        st.progress((i + 1) / len(track), text=f"{label} {i + 1} de {len(track)}")
    if i < len(track) - 1:
        if c.button(f"{title[track[i + 1]]} ▶", type="primary", use_container_width=True, key="nav_next"):
            st.switch_page(page_path(track[i + 1]))
    elif track is EXTRA and c.button("↩ Voltar à conclusão", use_container_width=True, key="nav_back"):
        st.switch_page(page_path("conclusao"))
