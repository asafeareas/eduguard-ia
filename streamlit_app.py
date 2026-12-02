"""EduGuard IA — painel de demonstração.

    streamlit run streamlit_app.py
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

HERE = Path(__file__).parent / "app"

st.set_page_config(page_title="EduGuard IA", page_icon="🎓", layout="wide")

pages = [
    st.Page(HERE / "views" / "overview.py", title="Visão geral", icon="🏠", default=True),
    st.Page(HERE / "views" / "turma.py", title="Painel da turma", icon="📊"),
    st.Page(HERE / "views" / "aluno.py", title="Ficha do estudante", icon="🧑‍🎓"),
    st.Page(HERE / "views" / "simulador.py", title="Simulador \"e se?\"", icon="🎛️"),
    st.Page(HERE / "views" / "desempenho.py", title="Desempenho e ética", icon="⚖️"),
]
st.navigation(pages).run()
