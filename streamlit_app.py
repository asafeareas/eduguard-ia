"""EduGuard IA — apresentação interativa (cada página é um slide).

    streamlit run streamlit_app.py
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from app.slides import PAGES

HERE = Path(__file__).parent / "app" / "views"

st.set_page_config(page_title="EduGuard IA", page_icon="🎓", layout="wide", initial_sidebar_state="collapsed")

sections: dict[str, list] = {}
for i, (section, stem, title, icon) in enumerate(PAGES):
    sections.setdefault(section, []).append(
        st.Page(HERE / f"{stem}.py", title=f"{i + 1}. {title}", icon=icon, default=i == 0))
st.navigation(sections, position="top").run()
