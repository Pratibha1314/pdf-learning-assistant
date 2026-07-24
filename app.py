"""
app.py
------
The main entry point. This file is intentionally thin - it just wires
together the pieces that live in the other files:
  database.py   -> storage
  auth.py       -> login
  pdf_utils.py  -> reading PDFs
  ai_utils.py   -> calling Gemini
  quiz_logic.py -> the adaptive quiz
"""

import os
import streamlit as st
from dotenv import load_dotenv

from database import init_db, save_upload, get_user_history
from auth import login_form, logout_button
from pdf_utils import extract_text_from_pdf
from ai_utils import generate_study_materials
from quiz_logic import run_adaptive_quiz

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

st.set_page_config(page_title="PDF Learning Assistant", layout="wide")
init_db()

# --- Login gate: nothing below this runs until the user is logged in ---
if not login_form():
    st.stop()

st.sidebar.write(f"Logged in as **{st.session_state.username}**")
logout_button()

st.title("PDF Learning Assistant")

tab_upload, tab_history = st.tabs(["Upload & Study", "History"])

with tab_upload:
    uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"])

    if uploaded_file is not None:
        if not GEMINI_API_KEY:
            st.error("No GEMINI_API_KEY found. Add it to your .env file and restart the app.")
            st.stop()

        # Only reprocess if this is a new file (avoids re-calling the API on every click)
        already_processed = st.session_state.get("processed_filename") == uploaded_file.name

        if not already_processed:
            try:
                with st.spinner("Reading PDF..."):
                    document_text = extract_text_from_pdf(uploaded_file)

                with st.spinner("Generating summary, keywords, questions, and quiz..."):
                    materials = generate_study_materials(document_text, GEMINI_API_KEY)

                st.session_state.materials = materials
                st.session_state.processed_filename = uploaded_file.name

                save_upload(
                    st.session_state.username,
                    uploaded_file.name,
                    materials["summary"],
                    ", ".join(materials["keywords"]),
                    "; ".join(materials["important_questions"]),
                )

                # Clear any previous quiz state so a new document starts fresh
                for key in ["quiz_pool", "current_difficulty", "wrong_topics",
                            "answered_count", "quiz_finished", "current_question"]:
                    st.session_state.pop(key, None)

            except ValueError as e:
                st.error(str(e))
                st.stop()
            except Exception as e:
                st.error(f"Something went wrong while processing this PDF: {e}")
                st.stop()

        materials = st.session_state.materials

        st.subheader("Summary")
        st.write(materials["summary"])

        st.subheader("Keywords")
        st.write(", ".join(materials["keywords"]))

        st.subheader("Important Questions")
        for q in materials["important_questions"]:
            st.markdown(f"- {q}")

        st.divider()
        st.subheader("Adaptive Quiz")
        run_adaptive_quiz(materials["quiz"])

with tab_history:
    st.subheader("Your Past Uploads")
    history = get_user_history(st.session_state.username)

    if not history:
        st.info("No uploads yet — process a PDF in the first tab to see it here.")
    else:
        for filename, summary, created_at in history:
            with st.expander(f"{filename} — {created_at}"):
                st.write(summary)
