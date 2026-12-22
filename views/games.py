import random
import streamlit as st
from modules import ai, db, files

GAMES = {
    "Quiz Challenge": "multiple choice, 4 options", "True or False Arena": "options True and False",
    "Fill the Missing Words": "sentence with ______, no options", "Who Am I?": "each q is 3 first-person clues (I ...) about a different concept from the topic, without naming it; no options",
    "Guess the Concept": "q is Which concept?, give 4 clues", "Story Mystery": "steps of one mystery, no options",
    "Match the Pairs": "", "Arrange the Steps": "", "Memory Cards": "", "Explain It Back": "",
}
SCHEMA = {
    "Match the Pairs": '{"pairs":[["term","meaning"]]} with 5 unique pairs',
    "Memory Cards": '{"pairs":[["term","meaning"]]} with 6 pairs',
    "Arrange the Steps": '{"steps":["first","second"]} in correct order',
}

def norm(s):
    return str(s).strip().lower().rstrip(".")

def render():
    st.title("Revision Games")
    game = st.selectbox("Game", list(GAMES))
    topic = st.text_input("Topic", st.session_state.subject)
    level = st.select_slider("Difficulty", ["Beginner", "Intermediate", "Advanced"])
    if game == "Explain It Back":
        text = st.text_area("Explain the topic in your own words")
        if st.button("Check my explanation") and topic and text:
            if a := ai.ask(f"Evaluate this {level} explanation of {topic}: understanding, keywords, missing points, accuracy. Be constructive.",
                           [{"role": "user", "content": text}]):
                st.markdown(a)
                db.log("game", st.session_state.subject, topic)
        return
    if st.button("Start game", type="primary") and topic:
        schema = SCHEMA.get(game, '{"items":[{"q":"","options":[],"clues":[],"answer":"","why":""}]} with 5 items, answers of 1-3 words')
        syl = files.relevant(st.session_state.get("syllabus", ""), topic, 4000)
        used = st.session_state.setdefault("used", {}).setdefault(f"{game}|{topic}", [])
        data = ai.ask(f"Every question must be specifically about the given topic. Do not reuse these answers: {used[-20:]}. Make a {level} game: {game}. {GAMES[game]}. Reply in JSON: {schema}",
                      [{"role": "user", "content": f"Topic: {topic}\nSyllabus: {syl}"}], as_json=True)
        if data:
            key = "pairs" if "pairs" in schema else "steps" if "steps" in schema else "items"
            if not data.get(key):
                st.error("The game came back empty. Try again.")
                return
            if key == "items":
                used += [str(i.get("answer", "")) for i in data[key]]
            mixed = [p[1] for p in data[key]] if key == "pairs" else list(data[key]) if key == "steps" else []
            random.shuffle(mixed)
            st.session_state.game = dict(name=game, topic=topic, data=data[key], mixed=mixed,
                                         n=st.session_state.get("game", {}).get("n", 0) + 1, done=False)
    g = st.session_state.get("game")
    if not g or g["name"] != game or g["topic"] != topic:
        return
    if game == "Memory Cards":
        for i, (term, meaning) in enumerate(g["data"]):
            with st.expander(f"Card {i + 1}: {term}"):
                st.write(meaning)
        return
    with st.form(f"g{g['n']}"):
        picks, k = [], f"{g['n']}_"
        if game == "Match the Pairs":
            for i, (term, _) in enumerate(g["data"]):
                picks.append(st.selectbox(term, g["mixed"], index=None, key=k + str(i)))
            answers = [p[1] for p in g["data"]]
        elif game == "Arrange the Steps":
            for i in range(len(g["data"])):
                picks.append(st.selectbox(f"Step {i + 1}", g["mixed"], index=None, key=k + str(i)))
            answers = g["data"]
        else:
            for i, it in enumerate(g["data"]):
                st.write(f"{i + 1}. {it['q']}")
                for c in it.get("clues") or []:
                    with st.expander("Show a clue"):
                        st.write(c)
                if it.get("options"):
                    picks.append(st.radio("Answer", it["options"], index=None, key=k + str(i)))
                else:
                    picks.append(st.text_input("Answer", key=k + str(i)))
            answers = [it["answer"] for it in g["data"]]
        sent = st.form_submit_button("Check answers")
    if sent:
        score = sum(norm(p) == norm(a) for p, a in zip(picks, answers))
        st.success(f"Score: {score} of {len(answers)}")
        for i, a in enumerate(answers):
            why = g["data"][i].get("why", "") if isinstance(g["data"][i], dict) else ""
            st.write(f"{i + 1}. {a}. {why}")
        if not g["done"]:
            db.log("game", st.session_state.subject, g["topic"], score, len(answers))
            g["done"] = True
