import streamlit as st
import config
from views import home, other, study, games
from views.common import PAGES

st.set_page_config(page_title="StudyPartner", page_icon="📘", layout="wide")
css = (config.BASE_DIR / "assets" / "styles.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

st.session_state.setdefault("page", "Home")
st.session_state.setdefault("subject", "")
st.session_state.setdefault("recent", [])

with st.sidebar:
    st.title("StudyPartner")
    st.radio("Go to", list(PAGES), key="page",
             format_func=lambda p: f"{PAGES[p]} {p}", label_visibility="collapsed")

{
    "Home": home.render, "AI Study Chat": study.chat, "Upload My Syllabus": study.syllabus,
    "Story Learning": lambda: study.learn("Story"), "Exam Preparation": lambda: study.learn("Exam"),
    "Research Paper Explorer": study.research, "Revision Games": games.render,
    "My Progress": other.progress, "Settings": other.settings,
}[st.session_state.page]()
