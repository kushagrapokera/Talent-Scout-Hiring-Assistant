# llm_utils.py

import os
import json
import re
import requests

from typing import List, Tuple, Optional, Dict
from models import Candidate
from prompts import SYSTEM_PROMPT, TECH_QUESTION_PROMPT, EVALUATION_PROMPT


def call_local_llm(system_prompt: str, user_prompt: str) -> str:
    """
    Calls a locally running LLM HTTP API (Ollama) and returns the response text.

    Expects Ollama to run at http://localhost:11434 by default.

    You can override with environment variables:
      LLM_API_URL  (default: http://localhost:11434/api/chat)
      LLM_MODEL    (default: llama3:8b)

    Ollama /api/chat returns JSON like:
    {
      "model": "llama3:8b",
      "created_at": "...",
      "message": {
        "role": "assistant",
        "content": "..."
      },
      "done": true,
      ...
    }
    """

    api_url = os.getenv("LLM_API_URL", "http://localhost:11434/api/chat")
    model_name = os.getenv("LLM_MODEL", "llama3:8b")

    payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
    }

    try:
        response = requests.post(api_url, json=payload, timeout=120)
        response.raise_for_status()
        data = response.json()

        # Ollama: the main answer is in data["message"]["content"]
        if "message" in data and isinstance(data["message"], dict):
            content = data["message"].get("content")
            if content is not None:
                return content

        # Fallbacks if format changes
        if "response" in data:
            return data["response"]

        return json.dumps(data)
    except requests.exceptions.ConnectionError as e:
        raise Exception(f"Cannot connect to LLM at {api_url}. Is Ollama running? Error: {str(e)}")
    except requests.exceptions.Timeout as e:
        raise Exception(f"LLM request timed out after 120 seconds. Error: {str(e)}")
    except requests.exceptions.HTTPError as e:
        raise Exception(f"LLM API returned HTTP error: {str(e)}")
    except Exception as e:
        raise Exception(f"Unexpected error calling LLM: {str(e)}")


def extract_json(text: str):
    """
    Extract the first valid JSON object found inside any text.
    Returns the parsed Python object, or None if no JSON object is found.
    
    Uses balanced brace counting instead of regex to properly handle
    cases where the LLM adds extra text before or after the JSON.
    """
    # Find all positions where '{' appears
    start_positions = [i for i, char in enumerate(text) if char == '{']
    
    for start in start_positions:
        # Try to parse from this position by counting braces
        brace_count = 0
        for end in range(start, len(text)):
            if text[end] == '{':
                brace_count += 1
            elif text[end] == '}':
                brace_count -= 1
                if brace_count == 0:
                    # Found matching closing brace
                    try:
                        json_str = text[start:end+1]
                        return json.loads(json_str)
                    except json.JSONDecodeError:
                        # This wasn't valid JSON, try next starting position
                        break
    
    return None


def generate_tech_questions(candidate: Candidate) -> Tuple[Optional[List[Dict]], str]:
    """
    Uses the local LLM to generate technical questions based on
    the candidate's tech stack, years of experience, and desired positions.

    Returns:
        (questions, error_message)

    questions will be a list like:
    [
      {
        "technology": "Python",
        "questions": [
          {
            "question": "Question text?",
            "expected_answer": "Expected answer.",
            "evaluation_criteria": [ "Criterion 1", ... ]
          },
          ...
        ]
      },
      ...
    ]
    """

    # Parse the tech stack using regex to handle various separators
    tech_stack_str = candidate.tech_stack or ""
    
    # Split by commas, slashes, 'and', or 'AND'
    technologies = re.split(r'[,/;]|\s+and\s+|\s+AND\s+', tech_stack_str)
    technologies = [tech.strip() for tech in technologies if tech.strip()]
    
    # Create explicit requirements for each technology  
    if technologies:
        tech_requirements = []
        for i, tech in enumerate(technologies, 1):
            tech_requirements.append(f"   REQUIREMENT #{i}: Generate 3-5 questions for **{tech}**")
        technology_list = "\n" + "\n".join(tech_requirements) + f"\n\n   TOTAL: {len(technologies)} technologies\n   YOU MUST RETURN {len(technologies)} SEPARATE JSON OBJECTS."
    else:
        technology_list = "\n   (No technologies specified)"

    user_prompt = TECH_QUESTION_PROMPT.format(
        tech_stack=candidate.tech_stack,
        years_experience=candidate.years_experience,
        desired_positions=candidate.desired_positions,
        technology_list=technology_list,
    )

    try:
        raw_output = call_local_llm("", user_prompt)
    except Exception as e:
        return None, f"Error calling LLM API: {str(e)}"

    try:
        data = extract_json(raw_output)
        if data is None:
            return None, f"Failed to find JSON in LLM response. Raw output was:\n{raw_output}"

        # Handle both list and dict responses
        if isinstance(data, list):
            return data, ""
        elif isinstance(data, dict):
            # If it's a single technology object, wrap it in a list
            if "technology" in data and "questions" in data:
                return [data], ""
            else:
                return None, f"The LLM response JSON was a dict but missing required keys. Got keys: {list(data.keys())}"
        else:
            return None, f"The LLM response JSON was neither a list nor a dict. Got type: {type(data).__name__}"
    except json.JSONDecodeError:
        return None, f"Failed to parse LLM JSON. Raw output was:\n{raw_output}"
    except Exception as e:
        return None, f"Unexpected error while parsing LLM JSON: {e}"


def evaluate_answer_from_question_obj(
    question_obj: Dict,
    candidate_answer: str,
    candidate,
    technology: str = "General",
) -> Dict:
    """
    Given a question object (with question, expected_answer, evaluation_criteria),
    candidate info, and a candidate's answer string, call the local LLM to classify PASS/FAIL.

    question_obj example:
    {
      "question": "What is a decorator in Python?",
      "expected_answer": "A decorator is ...",
      "evaluation_criteria": ["...", "..."]
    }

    Returns a dict like:
    {
      "result": "PASS" or "FAIL" or "ERROR",
      "confidence_level": "...",
      "reason": "..."
    }
    """

    question_text = question_obj.get("question", "")
    expected_answer = question_obj.get("expected_answer", "")
    criteria = question_obj.get("evaluation_criteria", [])

    # Include candidate information in the payload
    evaluation_payload = {
        "candidate": {
            "full_name": candidate.full_name or "",
            "email": candidate.email or "",
            "phone": candidate.phone or "",
        },
        "technology": technology,
        "question": question_text,
        "answer": candidate_answer,
        "expected_answer": expected_answer,
        "evaluation_criteria": criteria,
    }

    evaluation_json_str = json.dumps(evaluation_payload, indent=2)

    user_prompt = EVALUATION_PROMPT.format(evaluation_json=evaluation_json_str)

    raw = call_local_llm(system_prompt="", user_prompt=user_prompt)

    try:
        data = extract_json(raw)
        if data is None:
            raise ValueError("No JSON object found in evaluator response.")
        
        # Extract just the evaluation part from the full record
        if "evaluation" in data:
            return data["evaluation"]
        else:
            # If it returned just the evaluation (backward compatible)
            return data
    except Exception:
        # Store a short preview of what the model actually returned
        return {
            "result": "ERROR",
            "confidence_level": "unknown",
            "reason": raw[:300],
        }
