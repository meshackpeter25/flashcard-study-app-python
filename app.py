import json
import random
from pathlib import Path

import streamlit as st
DATA_FILE =Path(__file__).parent/"flashcards.json"

SAMPLE_DECKS ={
    "Python Basics":[
        {"q": "Which keyword defines a function?", "a": "def"},
        {"q": "What does len([1,2,3]) return?", "a": "3"},
        {"q": "How do you start a comment in python?", "a": "with the # symbol"},
        {"q": "Which data type is immutable: list or tuple?", "a": "tuple"},
    ]
}

def load_decks():
    """load decks from disk, or fallback to the sample deck."""
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding ="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return json.loads(json.dumps(SAMPLE_DECKS))

def save_decks():
    DATA_FILE.write_text(
        json.dumps(st.session_state.decks, indent=2), encoding="utf-8"
    )

def start_session(deck_name, shuffle):
    cards =[dict(c) for c in st.session_state.decks[deck_name]]
    if shuffle:
        random.shuffle(cards)
        st.session_state.study={
            "deck": deck_name,
            "queue": cards,
            "total": len(cards),
            "known": 0,
            "show_answer": False,

        }

def mark_known():
    s=st.session_state.study
    s["queue"].pop(0)
    s["known"] +=1
    s["show_answer"] =False

def mark_again():
    s=st.session_state.study
    s["queue"].append(s["queue"].pop(0))
    s["show_answer"] =False

def reveal_answer():
    st.session_state.study["show_answer"] =True

st.set_page_config(page_title="Flashcards", page_icon="🃏", layout="centered")

if "decks" not in st.session_state:
    st.session_state.decks = load_decks()
if "study" not in st.session_state:
    st.session_state.study =None

decks = st.session_state.decks

st.title("🃏 Flashcards Study app")

with st.sidebar:
    st.header(decks)
    new_name =st.text_input("New deck name", key ="new_deck_name")
    if st.button("Create deck", use_container_width=True):
        name=new_name.strip()
        if not name:
            st.warning("Enter a deck name first")
        elif name in decks:
            st.warning("A deck with that name already exists.")
        else:
            decks[name]=[]
            save_decks()
            st.session_state.selected_deck =name
            st.rerun


if decks:
    st.divider()
    deck_names = list(decks.keys())
    if st.session_state.get("selected_deck") not in  deck_names:
        st.session_state.selected_deck =deck_names[0]
    selected = st.selectbox("current deck", deck_names, key="selected_deck")
    st.caption(f"{len(decks[selected])} cards in this deck")

    confirm = st.chheckbox("confirm delete")
    if st.button("Delete this deck", use_cotainer_width=True, disabled=not confirm):
        del decks[selected]
        save_decks()
        st.session_state.study =None
        st.rerun
if not decks:
    st.info("Create a new deck in the sidebar to get started.")
    st.stop()

if st.session_state.study and st.session_state.study["deck"]!= selected:
    st.session_state.study =None

study_tab, cards_tab =st.tabs(["study", "manage cards"])

with study_tab:
    s=st.session_state.study
    if not decks[selected]:
        st.info("This deck has no cards yet. Add some in the manage cards tab.")
    elif not s:
        st.subheader(selected)
        shuffle=st.checkbox("shuffle cards", value=True)
        if st.button("Start studying", type="primary"):
            start_session(selected, shuffle)
            st.rerun()

    elif not s["queue"]:
        st.balloons()
        st.success(f"Deck complete! You got all{s['total']} cards.")
        if st.button("study again"):
            st.session_state.study =None
            st.rerun()

    else:
     card =s["queue"][0]
     st.progress(s["known"] / s["total"], text=f"{s['known']} / {s['total']} learned")

     with st.container(border=True):
         st.caption("Question")    
         st.markdown(f"### {card['q']}")
         if s['show_answer']:
             st.divider()
             st.caption("ANSWER")
             st.markdown(f"### {card['a']}")
    if not s["show_answer"]:
        st.button("show_answer", on_click=reveal, use_container_width=True) 
    else:
        col1, col2=st.columns(2)
        col1.button("Again", on_click=mark_again, use_container_width=True)
        col2.button("Got it", on_click=mark_known, type="primary", use_container_width=True)

    if st.button("End session"):
        st.session_state.study =None
        st.rerun()

with cards_tab:
    st.subheader(f"Add a card to ""{selected}")
    with st.form("add_card", clear_on_submit=True):
        q=st.text_input("Question")
        a=st.text_area("Answer", height=80)
        if st.form_submit_button("Add card"):
            decks[selected].append({"q": q.strip(), "a":a.strip()})
            save_decks()
            st.session_state.study=None
            st.rerun()
        else:
            st.warning("Both a question and an answer are required")

    st.subheader("Cards in this deck")
    if not decks[selected]:
        st.caption("No cards yet")
    for i, c in enumerate(decks[selected]):
        with st.expander(f"(i+1), {c['q']}"):
            st.write("a")
            if st.button("Delete card", key=f"del_{selected}_{i}"):
                decks[selected].pop(i)
                save_decks()
                st.session_state.study=None
                st.rerun()
