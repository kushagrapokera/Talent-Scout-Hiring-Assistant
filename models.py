# models.py

from dataclasses import dataclass, asdict, field
from typing import Dict


@dataclass
class Candidate:
    """
    Represents a candidate interacting with the TalentScout hiring assistant.
    """
    full_name: str = ""
    email: str = ""
    phone: str = ""
    years_experience: str = ""
    desired_positions: str = ""
    current_location: str = ""
    tech_stack: str = ""

    # Free-form storage if you later want to keep in-memory answers etc.
    technical_answers: Dict[str, str] = field(default_factory=dict)


def candidate_to_dict(candidate: "Candidate") -> Dict:
    """
    Convert Candidate object to a dictionary, useful for saving as JSON.
    """
    return asdict(candidate)
