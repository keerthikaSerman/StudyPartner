import streamlit as st
from views.common import PAGES, go

CARDS = [
    ("AI Study Chat", "Ask anything and get a step-by-step explanation."),
    ("Story Learning", "Understand a hard topic through a story."),
    ("Exam Preparation", "Write answers that fit your syllabus and marks."),
    ("Upload My Syllabus", "Add your units and topics."),
    ("Research Paper Explorer", "Make sense of real research."),
    ("Revision Games", "Test what you remember by playing."),
]

def start():
    subject = st.session_state.subject_input.strip()
    if not subject:
        st.session_state.warn = True
        return
    st.session_state.subject = subject
    if subject not in st.session_state.recent:
        st.session_state.recent.insert(0, subject)
    go("AI Study Chat")

def render():
    st.markdown('<div class="hero"><h1>Welcome to StudyPartner</h1>'
                "<p>Don't just memorize. Understand, experience, and remember.</p></div>",
                unsafe_allow_html=True)
    with st.form("subject_form", border=False):
        st.text_input("What would you like to learn today?", key="subject_input",
                      placeholder="e.g. Operating systems")
        st.form_submit_button("Start learning", type="primary", on_click=start)
    if st.session_state.pop("warn", False):
        st.warning("Type a subject first.")

    cols = st.columns(3)
    for i, (page, text) in enumerate(CARDS):
        with cols[i % 3].container(border=True):
            st.subheader(f"{PAGES[page]} {page}", anchor=False)
            st.caption(text)
            st.button("Open", key=f"card_{i}", on_click=go, args=(page,))

    st.subheader("Recent subjects", anchor=False)
    if not st.session_state.recent:
        st.info("Nothing yet. Enter a subject above to begin.")
    for subject in st.session_state.recent[:5]:
        st.write("-", subject)
