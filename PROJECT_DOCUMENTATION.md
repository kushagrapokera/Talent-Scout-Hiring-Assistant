# TalentScout Hiring Assistant - Project Documentation

## Executive Summary

The TalentScout Hiring Assistant is an AI-powered conversational chatbot designed to streamline the initial screening process for technology recruitment. Built with Python, Streamlit, and powered by Llama 3 LLM via Ollama, it automates candidate information collection and technical assessment.

---

## 1. Project Architecture

### High-Level Design

```
┌──────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                            │
│                     (Streamlit - app.py)                         │
└─────────────────────────────┬────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────────┐
│                    CONVERSATION ENGINE                           │
│                   (chat_logic.py + config.py)                    │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │  GREETING   │──│ COLLECTING  │──│   TECH_QUESTIONS        │  │
│  │   STATE     │  │    INFO     │  │      STATE              │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
└─────────────────────────────┬────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────────┐
│                        LLM LAYER                                 │
│                      (llm_utils.py)                              │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────────┐   │
│  │ Question       │  │ Answer         │  │ JSON Extraction  │   │
│  │ Generation     │  │ Evaluation     │  │ & Parsing        │   │
│  └────────────────┘  └────────────────┘  └──────────────────┘   │
└─────────────────────────────┬────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────────┐
│                     DATA PERSISTENCE                             │
│                      (storage.py)                                │
│  ┌────────────────────────┐  ┌──────────────────────────────┐   │
│  │  candidates.jsonl      │  │  evaluations.jsonl           │   │
│  └────────────────────────┘  └──────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
```

---

## 2. Core Components

### 2.1 User Interface (app.py)

**Purpose:** Main entry point and Streamlit UI handler

**Key Features:**
- Session state management for conversation persistence
- Chat history display with user/assistant message formatting
- Dynamic question progression during technical interview
- Graceful conversation ending with exit keyword detection

**Key Functions:**
- `main()` - Application entry point and state orchestration
- `display_chat_history()` - Renders conversation history
- `ask_next_technical_question()` - Manages question flow

---

### 2.2 Conversation Logic (chat_logic.py)

**Purpose:** State machine for managing conversation flow

**States:**
| State | Description |
|-------|-------------|
| GREETING | Initial greeting and purpose explanation |
| COLLECTING_INFO | Gathering candidate details (name, email, etc.) |
| TECH_QUESTIONS | Technical interview phase |
| ENDED | Conversation concluded |

**Key Functions:**
- `handle_user_message()` - Routes inputs based on current state
- `is_exit_message()` - Detects conversation-ending keywords
- `FIELD_QUESTIONS` - Defines prompts for each info field

---

### 2.3 LLM Utilities (llm_utils.py)

**Purpose:** Interface with Ollama Llama 3 API

**Key Functions:**

| Function | Purpose |
|----------|---------|
| `call_local_llm()` | Makes API calls to Ollama |
| `extract_json()` | Parses JSON from LLM responses |
| `generate_tech_questions()` | Creates technical questions based on tech stack |
| `evaluate_answer_from_question_obj()` | Assesses candidate answers as PASS/FAIL |

**Technical Details:**
- Uses regex to parse multiple tech stack formats (comma, slash, "and")
- Balanced brace counting for reliable JSON extraction
- Robust error handling for API failures

---

### 2.4 Data Models (models.py)

**Purpose:** Data structures using Python dataclasses

**Classes:**

```python
@dataclass
class Candidate:
    full_name: str
    email: str
    phone: str
    years_experience: str
    current_location: str
    desired_positions: str
    tech_stack: str
```

---

### 2.5 Prompt Templates (prompts.py)

**Purpose:** LLM prompt engineering

**Prompts:**

1. **SYSTEM_PROMPT** - Defines chatbot personality
   - Warm, professional tone
   - Step-by-step information collection
   - Exit keyword recognition

2. **TECH_QUESTION_PROMPT** - Question generation
   - Parses tech stack
   - Generates 3-5 questions per technology
   - Includes expected answers and evaluation criteria

3. **EVALUATION_PROMPT** - Answer assessment
   - Compares candidate answer to expected answer
   - Returns PASS/FAIL with confidence and reasoning

---

### 2.6 Configuration (config.py)

**Purpose:** Centralized constants and settings

**Contains:**
- Conversation states enum
- Field collection order
- Exit keywords list
- Application settings

---

### 2.7 Data Storage (storage.py)

**Purpose:** JSON Lines file persistence

**Functions:**
- `save_candidate()` - Stores candidate info to candidates.jsonl
- `save_answer_and_evaluation()` - Stores Q&A with evaluation to evaluations.jsonl

---

## 3. Conversation Flow

```
START
  │
  ▼
┌─────────────────┐
│    GREETING     │ ──"Hi! I'm your interview assistant..."
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────────────────────┐
│ COLLECTING_INFO │ ──▶ │ Collect: name, email, phone, │
└────────┬────────┘     │ experience, location,        │
         │              │ positions, tech_stack        │
         ▼              └──────────────────────────────┘
┌─────────────────┐
│ Generate        │
│ Tech Questions  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────────────────────┐
│ TECH_QUESTIONS  │ ──▶ │ For each question:           │
└────────┬────────┘     │   - Display question         │
         │              │   - Get candidate answer     │
         │              │   - Evaluate with LLM        │
         │              │   - Store result             │
         ▼              └──────────────────────────────┘
┌─────────────────┐
│     ENDED       │ ──"Thank you! We'll be in touch..."
└─────────────────┘
```

---

## 4. Data Schemas

### candidates.jsonl
```json
{
  "full_name": "John Doe",
  "email": "john@example.com",
  "phone": "1234567890",
  "years_experience": "5",
  "current_location": "New York",
  "desired_positions": "Backend Developer",
  "tech_stack": "Python, Django, PostgreSQL"
}
```

### evaluations.jsonl
```json
{
  "candidate": {
    "full_name": "John Doe",
    "email": "john@example.com",
    "phone": "1234567890"
  },
  "technology": "Python",
  "question": "What is a list comprehension?",
  "answer": "A concise way to create lists...",
  "evaluation": {
    "result": "PASS",
    "confidence_level": "high",
    "reason": "Demonstrates understanding of list comprehensions"
  }
}
```

---

## 5. Prompt Engineering Details

### Information Gathering Approach
- One question at a time for natural flow
- Clear, friendly language
- Validation through conversation context

### Technical Question Generation
- Explicit requirements for each technology
- Structured JSON output format
- Includes expected answers for evaluation

### Answer Evaluation
- Comparison against expected answer
- Multi-criteria assessment
- Confidence levels (high/medium/low)

---

## 6. Error Handling

| Scenario | Handling |
|----------|----------|
| LLM API unavailable | Graceful error message to user |
| Invalid JSON response | Balanced brace extraction fallback |
| Unexpected user input | Fallback responses, redirect to interview |
| Empty tech stack | Prompt to re-enter |

---

## 7. Security & Privacy

- **Local Storage**: All data stored locally, not cloud
- **No External Transmission**: LLM runs locally via Ollama
- **Data Minimization**: Only necessary fields collected
- **Easy Deletion**: JSONL format allows simple record removal

---

## 8. Deployment

### Local Deployment (Current)
```bash
# Start LLM server
ollama serve

# Run application
streamlit run app.py
```

### Requirements
- Python 3.8+
- Ollama with Llama 3 model
- ~8GB RAM for LLM

---

## 9. Future Roadmap

1. **Multi-language Support** - Interview in multiple languages
2. **Resume Parsing** - Auto-extract tech stack from PDF
3. **Recruiter Dashboard** - Admin interface for reviewing candidates
4. **Cloud Deployment** - AWS/GCP hosting for public access
5. **Larger LLM Models** - GPT-4 or Llama 70B for better responses

---

## 10. Conclusion

The TalentScout Hiring Assistant demonstrates effective use of LLMs for recruitment automation. The modular architecture ensures maintainability, while the prompt engineering techniques enable reliable information gathering and technical assessment.

**Repository:** https://github.com/kushagrapokera/Talent-Scout-Hiring-Assistant
