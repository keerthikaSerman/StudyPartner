from datetime import date, timedelta
import altair as alt
import streamlit as st
import config
from modules import ai, db
from views.common import go

def progress():
    st.title("My Progress")
    rows = db.run("SELECT date(ts,'localtime'),kind,topic,score,total FROM events ORDER BY ts DESC")
    scored = [r for r in rows if r[1] == "game" and r[4]]
    goal, today = ai.prefs()["goal"], date.today()
    done = sum(r[0] == str(today) for r in rows)
    st.progress(min(done / goal, 1.0), text=f"Today's goal: {done} of {goal} activities")
    c = st.columns(3)
    c[0].metric("Study days", len({r[0] for r in rows}))
    c[1].metric("Topics studied", len({r[2].lower() for r in rows}))
    avg = f"{sum(r[3] for r in scored) / sum(r[4] for r in scored):.0%}" if scored else "None yet"
    c[2].metric("Game average", avg)
    if not rows:
        st.info("Ask a question or play a game to see your graphs.")
    else:
        st.subheader("Last 7 days")
        names = {"chat": "Chat", "story": "Story", "exam": "Exam", "game": "Games"}
        data = []
        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            for kind, label in names.items():
                data.append({"Day": d.strftime("%d %b"), "Activity": label,
                             "Count": sum(r[0] == str(d) and r[1] == kind for r in rows)})
        chart = alt.Chart(alt.Data(values=data)).mark_bar(size=36).encode(
            x=alt.X("Day:N", sort=None, title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Count:Q", title="Activities", axis=alt.Axis(tickMinStep=1)),
            color=alt.Color("Activity:N", scale=alt.Scale(domain=list(names.values()),
                  range=["#6C55E0", "#3F7BE8", "#9D8CF2", "#2BB3A3"])),
            tooltip=["Day:N", "Activity:N", "Count:Q"])
        st.altair_chart(chart)
        if scored:
            st.subheader("Game scores by topic")
            for t in sorted({r[2] for r in scored})[:10]:
                mine = [r for r in scored if r[2] == t]
                pct = sum(r[3] for r in mine) / sum(r[4] for r in mine)
                st.progress(pct, text=f"{t}: {pct:.0%}")
    st.button("Continue learning", on_click=go, args=("AI Study Chat",))

def settings():
    st.title("Settings")
    p = ai.prefs()
    def pick(label, options, value):
        options = options if value in options else options + [value]
        return st.selectbox(label, options, index=options.index(value))
    with st.form("prefs_form"):
        p["language"] = pick("Answer language", ["English", "Hindi", "Marathi"], p["language"])
        p["level"] = pick("Your level", ["School", "College", "Postgraduate"], p["level"])
        p["length"] = pick("Answer length", ["Short", "Medium", "Detailed"], p["length"])
        p["goal"] = st.slider("Daily goal (activities)", 1, 20, p["goal"])
        p["model"] = st.text_input("Groq model", p["model"]).strip() or config.GROQ_MODEL
        if st.form_submit_button("Save settings", type="primary"):
            ai.save_prefs(p)
            st.success("Settings saved.")
    if st.button("Test connection"):
        if reply := ai.ask("Reply with OK.", [{"role": "user", "content": "test"}]):
            st.success(f"Groq replied: {reply}")
    if st.button("Clear chat"):
        st.session_state.chat = []
        st.success("Chat cleared.")
    if st.checkbox("I want to erase my progress") and st.button("Erase progress"):
        db.run("DELETE FROM events")
        st.success("Progress erased.")