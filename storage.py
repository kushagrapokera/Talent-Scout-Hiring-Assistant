# storage.py

import json
from pathlib import Path

from models import Candidate, candidate_to_dict


DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

CANDIDATES_FILE = DATA_DIR / "candidates.jsonl"
EVALUATIONS_FILE = DATA_DIR / "evaluations.jsonl"


def save_candidate(candidate: Candidate) -> None:
    """
    Save basic candidate information as a JSON line.
    """
    record = candidate_to_dict(candidate)
    with CANDIDATES_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def save_answer_and_evaluation(
    candidate: Candidate,
    technology: str,
    question: str,
    answer: str,
    evaluation_result: dict,
) -> None:
    """
    Save one answer and its evaluation result as a JSON line.
    Visible to admin/root only.
    """
    record = {
        "candidate": {
            "full_name": candidate.full_name,
            "email": candidate.email,
            "phone": candidate.phone,
        },
        "technology": technology,
        "question": question,
        "answer": answer,
        "evaluation": evaluation_result,
    }
    with EVALUATIONS_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
