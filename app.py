# app.py

import streamlit as st

from models import Candidate
from config import STATES
from chat_logic import handle_user_message, is_exit_message
from llm_utils import evaluate_answer_from_question_obj
from storage import save_candidate, save_answer_and_evaluation


def init_session_state():
    """
    Initialize Streamlit session state variables if they do not exist.
    """
    if "state" not in st.session_state:
        st.session_state.state = STATES["GREETING"]
    if "candidate" not in st.session_state:
        st.session_state.candidate = Candidate()
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "tech_questions" not in st.session_state:
        st.session_state.tech_questions = None
    if "current_tech_index" not in st.session_state:
        st.session_state.current_tech_index = 0
    if "current_question_index" not in st.session_state:
        st.session_state.current_question_index = 0
    if "candidate_saved" not in st.session_state:
        st.session_state.candidate_saved = False


def display_chat_history():
    """
    Render the previous messages in the chat interface.
    """
    for role, msg in st.session_state.chat_history:
        if role == "assistant":
            st.chat_message("assistant").markdown(msg)
        else:
            st.chat_message("user").markdown(msg)


def ask_next_technical_question():
    """
    Ask the next technical question based on the current indices.
    Returns True if a question was asked, False if there are no more questions.
    """
    blocks = st.session_state.tech_questions
    ti = st.session_state.current_tech_index
    qi = st.session_state.current_question_index

    if not blocks or ti >= len(blocks):
        return False

    block = blocks[ti]
    questions = block.get("questions", [])

    if qi >= len(questions):
        ti += 1
        qi = 0
        st.session_state.current_tech_index = ti
        st.session_state.current_question_index = qi

        if ti >= len(blocks):
            return False

        block = blocks[ti]
        questions = block.get("questions", [])

    if not questions:
        return False

    qobj = questions[qi]
    question_text = qobj.get("question", "").strip()
    if question_text:
        st.session_state.chat_history.append(("assistant", question_text))
        return True

    return False


def maybe_save_candidate_once():
    """
    Save candidate details only once when the conversation ends.
    """
    if not st.session_state.candidate_saved:
        save_candidate(st.session_state.candidate)
        st.session_state.candidate_saved = True


def main():
    st.set_page_config(page_title="TalentScout Hiring Assistant")

    init_session_state()

    st.title("TalentScout Hiring Assistant")

    if (
        st.session_state.state == STATES["GREETING"]
        and not st.session_state.chat_history
    ):
        greeting_text = (
            "Hi, I hope you are doing well. I am TalentScout, your AI hiring assistant. "
            "I'll help you with your initial screening today. "
            "First, I'll collect some basic details about your profile, and then I'll ask a few technical questions based on your tech stack. "
            "Feel free to type 'exit' at any time if you need to leave. Let's get started!"
        )
        st.session_state.chat_history.append(("assistant", greeting_text))

    display_chat_history()

    if st.session_state.state == STATES["ENDED"]:
        maybe_save_candidate_once()
        st.info("The conversation has ended. Refresh the page to start a new session.")
        return

    user_input = st.chat_input("Type your message here...")
    if not user_input:
        return

    st.session_state.chat_history.append(("user", user_input))

    # If we are in the technical question phase, handle evaluation here
    if st.session_state.state == STATES["ASKING_TECH_QUESTIONS"]:
        if is_exit_message(user_input):
            farewell = (
                "Thank you so much for your time today. Your details and responses have been carefully recorded. "
                "Our team will review your profile and reach out to you if there's a suitable opportunity. "
                "Wishing you a great day ahead!"
            )
            st.session_state.chat_history.append(("assistant", farewell))
            st.session_state.state = STATES["ENDED"]
            maybe_save_candidate_once()
            st.rerun()
            return

        blocks = st.session_state.tech_questions
        ti = st.session_state.current_tech_index
        qi = st.session_state.current_question_index

        if blocks and ti < len(blocks):
            block = blocks[ti]
            technology = block.get("technology", "General")
            questions = block.get("questions", [])
            if questions and qi < len(questions):
                qobj = questions[qi]

                evaluation_result = evaluate_answer_from_question_obj(
                    qobj,
                    candidate_answer=user_input,
                    candidate=st.session_state.candidate,
                    technology=technology,
                )

                save_answer_and_evaluation(
                    st.session_state.candidate,
                    technology,
                    qobj.get("question", ""),
                    user_input,
                    evaluation_result,
                )

                st.session_state.current_question_index += 1

                asked = ask_next_technical_question()
                if not asked:
                    closing = (
                        "Excellent work! You've completed all the technical questions. "
                        "Your responses have been recorded and our team will review them carefully. "
                        "Thank you for taking the time to complete this assessment!"
                    )
                    st.session_state.chat_history.append(("assistant", closing))
                    st.session_state.state = STATES["ENDED"]
                    maybe_save_candidate_once()

                st.rerun()
                return

        closing = (
            "Thank you for your time today. Your responses have been saved and will be reviewed by our team."
        )
        st.session_state.chat_history.append(("assistant", closing))
        st.session_state.state = STATES["ENDED"]
        maybe_save_candidate_once()
        st.rerun()
        return

    # Otherwise, use generic handler for greeting and info collection
    new_state, updated_candidate, reply, questions = handle_user_message(
        st.session_state.state,
        user_input,
        st.session_state.candidate,
    )

    st.session_state.state = new_state
    st.session_state.candidate = updated_candidate

    if reply:
        st.session_state.chat_history.append(("assistant", reply))

    if questions is not None:
        st.session_state.tech_questions = questions
        st.session_state.current_tech_index = 0
        st.session_state.current_question_index = 0
        asked = ask_next_technical_question()
        if not asked:
            error_msg = (
                "I attempted to prepare technical questions but encountered an internal issue."
            )
            st.session_state.chat_history.append(("assistant", error_msg))
            st.session_state.state = STATES["WRAP_UP"]

    if st.session_state.state == STATES["WRAP_UP"]:
        final_msg = (
            "Thank you for providing your details. "
            "There was an issue generating technical questions. "
            "Our team will still review your profile and contact you if there is a suitable opportunity."
        )
        st.session_state.chat_history.append(("assistant", final_msg))
        st.session_state.state = STATES["ENDED"]
        maybe_save_candidate_once()

    st.rerun()


if __name__ == "__main__":
    main()
