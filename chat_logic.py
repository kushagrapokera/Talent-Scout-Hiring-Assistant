# chat_logic.py

from typing import Optional, Tuple, List, Dict

from models import Candidate
from config import STATES, EXIT_KEYWORDS
from llm_utils import generate_tech_questions


# Fields that must be collected from the candidate (in order)
REQUIRED_FIELDS = [
    "full_name",
    "email",
    "phone",
    "years_experience",
    "desired_positions",
    "current_location",
    "tech_stack",
]

# Mapping of each field to the question the bot will ask
FIELD_QUESTIONS = {
    "full_name": "To get started, may I know your full name?",
    "email": "Great! What's your email address?",
    "phone": "And your phone number? (Please include the country code if possible)",
    "years_experience": "How many years of experience do you have in the tech industry?",
    "desired_positions": "What position or role are you interested in applying for?",
    "current_location": "Where are you currently located? (City and country would be helpful)",
    "tech_stack": "Perfect! Now, could you please share your primary tech stack? This includes programming languages, frameworks, databases, and any tools you work with.",
}


def get_next_missing_field(candidate: Candidate) -> Optional[str]:
    """
    Returns the next field that has not been filled yet.
    If all fields are filled, returns None.
    """
    for field_name in REQUIRED_FIELDS:
        value = getattr(candidate, field_name)
        if not value:
            return field_name
    return None


def is_exit_message(text: str) -> bool:
    """
    Returns True if the user's message contains any exit keyword.
    """
    lowered = text.lower().strip()
    return any(keyword in lowered for keyword in EXIT_KEYWORDS)


def handle_info_collection(
    user_message: str,
    candidate: Candidate,
) -> Tuple[Candidate, Optional[str], bool]:
    """
    Stores the user's answer in the next missing field and returns:
        - updated candidate object
        - the next question to ask (or None if info collection is complete)
        - a boolean flag indicating whether info collection is finished
    """

    current_field = get_next_missing_field(candidate)

    if current_field is None:
        return candidate, None, True

    setattr(candidate, current_field, user_message.strip())

    next_field = get_next_missing_field(candidate)

    if next_field is None:
        return candidate, None, True

    return candidate, FIELD_QUESTIONS[next_field], False


def handle_user_message(
    state: str,
    user_message: str,
    candidate: Candidate,
) -> Tuple[str, Candidate, Optional[str], Optional[List[Dict]]]:
    """
    Central dispatcher for user input in non-technical-question states.

    Returns:
        - new state
        - updated candidate
        - bot reply (string to send back to user)
        - technical questions (list or None)
    """

    if is_exit_message(user_message):
        farewell = (
            "Thank you so much for your time. Your details and responses have been recorded. "
            "Our team will review your profile and get in touch if there's a good match. "
            "Have a wonderful day!"
        )
        return STATES["ENDED"], candidate, farewell, None

    if state == STATES["GREETING"]:
        reply = FIELD_QUESTIONS["full_name"]
        return STATES["COLLECTING_INFO"], candidate, reply, None

    if state == STATES["COLLECTING_INFO"]:
        candidate, next_question, finished = handle_info_collection(
            user_message, candidate
        )

        if not finished:
            return STATES["COLLECTING_INFO"], candidate, next_question, None

        questions, error = generate_tech_questions(candidate)

        if questions is None:
            print(f"[DEBUG] Error generating questions: {error}")
            message = (
                "I have collected your details, but I encountered an issue while generating technical questions. "
                f"Error: {error[:200]}"  # Show first 200 chars of error
            )
            return STATES["WRAP_UP"], candidate, message, None

        intro = (
            "Great! I have all your details now. Thank you for sharing that information with me. "
            "Next, I'll ask you a few technical questions based on your tech stack. Take your time with each answer!"
        )

        return STATES["ASKING_TECH_QUESTIONS"], candidate, intro, questions

    if state in (STATES["WRAP_UP"], STATES["ENDED"]):
        return state, candidate, None, None

    fallback = (
        "I'm sorry, I didn't quite understand that. "
        "Could you please continue answering the questions, or type 'exit' if you'd like to finish?"
    )
    return state, candidate, fallback, None
