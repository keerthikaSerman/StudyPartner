import streamlit as st

PAGES = {
    "Home": ":material/home:",
    "AI Study Chat": ":material/chat:",
    "Upload My Syllabus": ":material/upload_file:",
    "Story Learning": ":material/auto_stories:",
    "Exam Preparation": ":material/school:",
    "Research Paper Explorer": ":material/science:",
    "Revision Games": ":material/extension:",
    "My Progress": ":material/monitoring:",
    "Settings": ":material/settings:",
}

def go(page):
    """Button callback: runs before widgets are redrawn, so it is safe."""
    st.session_state.page = page
