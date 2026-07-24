"""
quiz_logic.py
-------------
This is the "wow factor": an adaptive quiz. Instead of just showing 10 fixed
questions in order, we track difficulty as the user goes:
  - answer correctly -> next question gets harder
  - answer wrong -> next question gets easier, and we note the topic as "weak"
At the end, we show a short list of topics to review, based on what they
actually got wrong.
"""

import streamlit as st

DIFFICULTY_ORDER = ["easy", "medium", "hard"]


def run_adaptive_quiz(quiz_questions):
    _init_quiz_state(quiz_questions)

    if st.session_state.quiz_finished:
        _show_quiz_summary()
        return

    question = st.session_state.current_question
    if question is None:
        st.session_state.quiz_finished = True
        st.rerun()
        return

    question_number = st.session_state.answered_count + 1
    st.write(f"**Question {question_number} of 10** — difficulty: {question['difficulty']}")
    st.write(question["question"])

    answer_key = f"quiz_choice_{st.session_state.answered_count}"
    choice = st.radio("Choose an answer:", question["options"], key=answer_key)

    submit_key = f"quiz_submit_{st.session_state.answered_count}"
    if st.button("Submit Answer", key=submit_key):
        is_correct = choice.strip() == question["correct_answer"].strip()

        if is_correct:
            st.success("Correct!")
            _adjust_difficulty(harder=True)
        else:
            st.error(f"Not quite. Correct answer: {question['correct_answer']}")
            st.session_state.wrong_topics.append(question["topic"])
            _adjust_difficulty(harder=False)

        st.session_state.answered_count += 1
        st.session_state.current_question = _pick_next_question()

        if st.session_state.answered_count >= 10 or st.session_state.current_question is None:
            st.session_state.quiz_finished = True

        st.rerun()


def _init_quiz_state(quiz_questions):
    """Sets up quiz state once per document. Skips re-running if already set up."""
    if "quiz_pool" in st.session_state:
        return

    st.session_state.quiz_pool = {
        "easy": [q for q in quiz_questions if q["difficulty"] == "easy"],
        "medium": [q for q in quiz_questions if q["difficulty"] == "medium"],
        "hard": [q for q in quiz_questions if q["difficulty"] == "hard"],
    }
    st.session_state.current_difficulty = "medium"
    st.session_state.wrong_topics = []
    st.session_state.answered_count = 0
    st.session_state.quiz_finished = False
    st.session_state.current_question = _pick_next_question()


def _adjust_difficulty(harder):
    idx = DIFFICULTY_ORDER.index(st.session_state.current_difficulty)
    if harder:
        idx = min(idx + 1, len(DIFFICULTY_ORDER) - 1)
    else:
        idx = max(idx - 1, 0)
    st.session_state.current_difficulty = DIFFICULTY_ORDER[idx]


def _pick_next_question():
    """Pulls a question matching the current difficulty, falling back to any remaining one."""
    pool = st.session_state.quiz_pool
    preferred = st.session_state.current_difficulty

    for level in [preferred] + DIFFICULTY_ORDER:
        if pool[level]:
            return pool[level].pop(0)

    return None


def _show_quiz_summary():
    st.success(f"Quiz complete! You answered {st.session_state.answered_count} questions.")

    if st.session_state.wrong_topics:
        st.write("**Topics to review:**")
        for topic in sorted(set(st.session_state.wrong_topics)):
            st.markdown(f"- {topic}")
    else:
        st.write("No weak topics detected — nice work!")

    if st.button("Retake Quiz"):
        for key in ["quiz_pool", "current_difficulty", "wrong_topics",
                    "answered_count", "quiz_finished", "current_question"]:
            st.session_state.pop(key, None)
        st.rerun()
