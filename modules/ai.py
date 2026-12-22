import json
import streamlit as st
from groq import Groq, RateLimitError
import config

FILE = config.BASE_DIR / "settings.json"

def prefs():
    p = {"model": config.GROQ_MODEL, "language": "English", "level": "College",
         "length": "Medium", "goal": 5}
    try:
        p.update(json.loads(FILE.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        pass
    return p

def save_prefs(p):
    FILE.write_text(json.dumps(p), encoding="utf-8")

BASE = "You are StudyPartner, a patient, accurate tutor. Encourage the student and gently correct misconceptions. "
PROMPTS = {
    "Normal": "Explain from basics, step by step, with a real example, uses, a short summary and related topics. If the student is still confused, use a completely different explanation.",
    "Story": "Teach through a story with characters. Then map events to academic terms, explain the principles, give a real-world link and key takeaways. Stay accurate. For a whole unit, cover topics in order, connect them, add memory tricks, definitions, exam notes and a revision summary.",
    "Exam": "Write an exam answer sized to the marks (2: definition and two points; 5: intro, points, example, conclusion; 10+: headings, detail, diagram suggestion, applications, pros and cons, conclusion). Follow the syllabus, label anything outside it, say if it is insufficient, never invent references or promise a question will appear.",
}

def ask(system, messages, as_json=False):
    """Return the reply text, or None after showing an error."""
    if not config.GROQ_API_KEY:
        st.error("Add GROQ_API_KEY to .env and restart the app.")
        return None
    try:
        extra = {"response_format": {"type": "json_object"}} if as_json else {}
        p = prefs()
        style = f" Write in {p['language']} for a {p['level']} student. Preferred length: {p['length']}, but exam marks come first."
        style += (" Keep JSON keys in English." if as_json else
                  " Reply in readable Markdown with headings and paragraphs, never as JSON.")
        with st.spinner("Thinking..."):
            r = Groq(api_key=config.GROQ_API_KEY).chat.completions.create(
                model=p["model"],
                messages=[{"role": "system", "content": BASE + system + style}] + messages, **extra)
        text = r.choices[0].message.content
        return json.loads(text) if as_json else text
    except RateLimitError:
        st.error("Groq rate limit reached. Wait a minute and try again.")
    except Exception as e:
        st.error(f"Request failed: {e}")
