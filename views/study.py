import json
import urllib.parse
import urllib.request
import streamlit as st
from modules import ai, db, files

def chat():
    st.title("AI Study Chat")
    history = st.session_state.setdefault("chat", [])
    for m in history:
        st.chat_message(m["role"]).markdown(m["content"])
    if st.session_state.subject:
        st.caption(f"Subject: {st.session_state.subject}")
    if q := st.chat_input("Ask a question"):
        st.chat_message("user").markdown(q)
        msgs = history[-10:] + [{"role": "user", "content": q}]
        if a := ai.ask(ai.PROMPTS["Normal"] + " Subject: " + st.session_state.subject, msgs):
            st.chat_message("assistant").markdown(a)
            history += [msgs[-1], {"role": "assistant", "content": a}]
            db.log("chat", st.session_state.subject, q[:60])

def syllabus():
    st.title("Upload My Syllabus")
    f = st.file_uploader("PDF, DOCX or TXT", type=["pdf", "docx", "txt"])
    if f and st.session_state.get("file_id") != f.file_id:
        try:
            st.session_state.draft = files.extract(f)
            st.session_state.file_id = f.file_id
        except Exception:
            st.error("That file could not be read.")
    text = st.text_area("Check the text, or paste your syllabus", st.session_state.get("draft", st.session_state.get("syllabus", "")), height=300)
    if st.button("Save syllabus", type="primary"):
        st.session_state.syllabus = st.session_state.draft = text
        st.success("Saved for this session." if text.strip() else "Syllabus is empty.")
    if st.session_state.get("syllabus") and st.button("Analyze syllabus"):
        if a := ai.ask("List units, topics, subtopics, key definitions, objectives and related concepts. Use only this text.",
                       [{"role": "user", "content": st.session_state.syllabus[:16000]}]):
            st.markdown(a)

def learn(mode):
    st.title("Story Learning" if mode == "Story" else "Exam Preparation")
    syl = st.session_state.get("syllabus", "")
    if mode == "Exam" and not syl:
        st.info("Save your syllabus on the Upload My Syllabus page first.")
        return
    with st.form(f"{mode}_form"):
        fields = {}
        if mode == "Exam":
            for label in ["Subject", "University or board", "Semester or class"]:
                fields[label] = st.text_input(label)
        topic = st.text_input("Question or topic" if mode == "Exam" else "Topic or unit")
        if mode == "Exam":
            fields["Marks"] = st.selectbox("Marks", [2, 5, 10, 13, 15])
        go_ = st.form_submit_button("Generate", type="primary")
    if go_:
        if not topic.strip() or not all(fields.values()):
            st.warning("Fill in every field.")
            return
        req = f"{fields}\nTopic: {topic}\nSyllabus:\n{files.relevant(syl, topic)}"
        if a := ai.ask(ai.PROMPTS[mode], [{"role": "user", "content": req}]):
            st.session_state[mode] = a
            db.log(mode.lower(), fields.get("Subject", st.session_state.subject), topic)
    if mode in st.session_state:
        st.markdown(st.session_state[mode])
        st.download_button("Download", st.session_state[mode], f"{mode}.md")

def research():
    st.title("Research Paper Explorer")
    q = st.text_input("Research topic")
    if st.button("Search papers") and q.strip():
        url = "https://api.crossref.org/works?rows=8&filter=type:journal-article,has-abstract:true&query=" + urllib.parse.quote(q)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "StudyPartner/1.0"}), timeout=30) as r:
                st.session_state.papers = json.load(r)["message"]["items"]
        except Exception as e:
            st.error(f"Paper search failed: {e}")
    for i, p in enumerate(st.session_state.get("papers", [])):
        title = (p.get("title") or ["Untitled"])[0]
        authors = ", ".join(a.get("family", "") for a in p.get("author", []))
        year = (p.get("issued", {}).get("date-parts") or [[None]])[0][0]
        with st.expander(title):
            st.write(f"{authors or 'Authors not listed'} ({year or 'year not listed'}). {(p.get('container-title') or [''])[0]}")
            st.write("https://doi.org/" + p["DOI"])
            if not p.get("abstract"):
                st.caption("No abstract available, so read the paper at the link.")
            elif st.button("Explain simply", key=f"paper{i}"):
                if a := ai.ask("Using ONLY this abstract, explain the problem, objectives, method, findings, limitations and future work. Say what it does not state.",
                               [{"role": "user", "content": title + "\n" + p["abstract"]}]):
                    st.markdown(a)

