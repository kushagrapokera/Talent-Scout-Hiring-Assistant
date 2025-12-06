# TalentScout Hiring Assistant

An intelligent AI-powered chatbot for **TalentScout**, a recruitment agency specializing in technology placements. This chatbot assists in initial candidate screening by gathering essential information and generating tailored technical questions based on the candidate's declared tech stack.

## Table of Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [Installation](#installation)
- [Usage Guide](#usage-guide)
- [Project Structure](#project-structure)
- [Technical Details](#technical-details)
- [Prompt Design](#prompt-design)
- [Data Handling & Privacy](#data-handling--privacy)
- [Challenges & Solutions](#challenges--solutions)
- [Future Improvements](#future-improvements)

---

## Project Overview

The TalentScout Hiring Assistant is a conversational AI chatbot built with **Streamlit** and powered by **Ollama's Llama 3** LLM. It streamlines the initial screening process by:

1. **Greeting candidates** and explaining the interview process
2. **Collecting essential information** (name, email, phone, experience, location, desired positions, tech stack)
3. **Generating technical questions** tailored to the candidate's declared technologies
4. **Evaluating responses** and storing results for recruiter review
5. **Gracefully ending conversations** with appropriate next-step guidance

---

## Features

### Core Functionality
- **Conversational UI**: Clean, intuitive Streamlit interface for natural interactions
- **Information Gathering**: Systematic collection of candidate details
- **Dynamic Question Generation**: AI-generated technical questions based on declared tech stack
- **Answer Evaluation**: Automated PASS/FAIL assessment of candidate responses
- **Context Handling**: Maintains conversation flow and handles follow-up naturally
- **Fallback Mechanism**: Graceful handling of unexpected inputs
- **Exit Detection**: Recognizes conversation-ending keywords (bye, exit, quit, etc.)

### Technical Highlights
- Modular, well-documented codebase
- JSON-based data persistence
- Robust error handling and logging
- Regex-based tech stack parsing for flexible input formats

---

## Installation

### Prerequisites

- Python 3.8 or higher
- [Ollama](https://ollama.ai/) installed and running locally
- Llama 3 model downloaded (`ollama pull llama3:8b`)

### Step-by-Step Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/talent_scout_hiring_assistant.git
   cd talent_scout_hiring_assistant
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start Ollama** (in a separate terminal)
   ```bash
   ollama serve
   ```

5. **Run the application**
   ```bash
   streamlit run app.py
   ```

6. **Access the chatbot**
   Open your browser and navigate to `http://localhost:8501`

---

## Usage Guide

### Starting a Conversation

1. Launch the application using `streamlit run app.py`
2. The chatbot will greet you and ask for your name
3. Provide the requested information step by step:
   - Full Name
   - Email Address
   - Phone Number
   - Years of Experience
   - Current Location
   - Desired Position(s)
   - Tech Stack (e.g., "Python, Django, PostgreSQL")

### Technical Interview

After collecting your information, the chatbot will:
1. Generate 3-5 technical questions for each technology in your stack
2. Present questions one at a time
3. Evaluate your answers against expected criteria
4. Provide a summary upon completion

### Ending the Conversation

Use any of these keywords to exit:
- "bye", "goodbye", "exit", "quit", "stop", "end", "thank you", "thanks"

---

## Project Structure

```
talent_scout_hiring_assistant/
├── app.py              # Main Streamlit application entry point
├── chat_logic.py       # Conversation state management and flow control
├── config.py           # Application configuration constants
├── llm_utils.py        # LLM interaction utilities and API calls
├── models.py           # Data models (Candidate, ConversationState)
├── prompts.py          # System prompts and prompt templates
├── storage.py          # Data persistence layer (JSON storage)
├── requirements.txt    # Python dependencies
├── README.md           # Project documentation
└── data/
    ├── candidates.jsonl     # Stored candidate information
    └── evaluations.jsonl    # Technical question evaluations
```

### File Descriptions

| File | Purpose |
|------|---------|
| **app.py** | Main entry point. Handles Streamlit UI, session state, chat display, and orchestrates the conversation flow. |
| **chat_logic.py** | Manages conversation states (GREETING → COLLECTING_INFO → TECH_QUESTIONS → ENDED). Contains logic for transitioning between states and handling user inputs. |
| **config.py** | Centralized configuration including conversation states, field definitions, exit keywords, and application settings. |
| **llm_utils.py** | Interfaces with Ollama's Llama 3 API. Contains functions for calling the LLM, generating technical questions, evaluating answers, and parsing JSON responses. |
| **models.py** | Defines data structures using Python dataclasses: `Candidate` (stores candidate info) and `ConversationState` (tracks conversation progress). |
| **prompts.py** | Contains carefully crafted prompt templates: `SYSTEM_PROMPT` (chatbot personality), `TECH_QUESTION_PROMPT` (question generation), and `EVALUATION_PROMPT` (answer assessment). |
| **storage.py** | Handles data persistence using JSONL format. Provides functions to save candidates and evaluations to disk. |

---

## Technical Details

### Technology Stack

| Component | Technology |
|-----------|------------|
| Frontend | Streamlit |
| Backend | Python 3.8+ |
| LLM | Llama 3 (8B) via Ollama |
| Data Storage | JSON Lines (.jsonl) |
| HTTP Client | Requests |

### Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Streamlit     │────▶│   Chat Logic     │────▶│   LLM Utils     │
│   (app.py)      │     │ (chat_logic.py)  │     │ (llm_utils.py)  │
└─────────────────┘     └──────────────────┘     └─────────────────┘
        │                        │                        │
        ▼                        ▼                        ▼
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Session       │     │    Models        │     │   Ollama API    │
│   State         │     │  (models.py)     │     │   (Llama 3)     │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                                │
                                ▼
                        ┌──────────────────┐
                        │    Storage       │
                        │  (storage.py)    │
                        └──────────────────┘
```

### Key Design Decisions

1. **State Machine Pattern**: Conversation flow is managed using explicit states (GREETING, COLLECTING_INFO, TECH_QUESTIONS, ENDED) for predictable behavior.

2. **Modular Architecture**: Each component has a single responsibility, making the codebase maintainable and testable.

3. **JSON Lines Storage**: Using JSONL format allows appending records without loading entire files, suitable for production scaling.

4. **Balanced JSON Extraction**: Custom parser handles LLM responses that may include extra text around JSON output.

---

## Prompt Design

### System Prompt (Personality)

The `SYSTEM_PROMPT` defines the chatbot's personality and behavior:
- Warm, friendly, and professional tone
- Step-by-step information collection
- Context-aware responses
- Graceful handling of off-topic questions
- Recognition of exit keywords

### Technical Question Generation

The `TECH_QUESTION_PROMPT` instructs the LLM to:
1. Parse the candidate's tech stack
2. Generate 3-5 questions per technology
3. Include expected answers and evaluation criteria
4. Return structured JSON output

**Key prompt engineering techniques:**
- Explicit formatting requirements
- Example output structures
- Role-based instructions ("You are generating technical interview questions...")
- Constraint specifications (number of questions, difficulty level)

### Answer Evaluation

The `EVALUATION_PROMPT` provides:
- The original question and expected answer
- Candidate's response
- Evaluation criteria
- Instructions to return PASS/FAIL with confidence and reasoning

---

## Data Handling & Privacy

### Data Storage

All data is stored in the `data/` directory using JSON Lines format (one JSON object per line):

#### candidates.jsonl
Stores candidate profile information collected during the interview.

**Structure:**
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

#### evaluations.jsonl
Stores each technical question, candidate's answer, and the AI evaluation result.

**Structure:**
```json
{
  "candidate": {
    "full_name": "John Doe",
    "email": "john@example.com",
    "phone": "1234567890"
  },
  "technology": "Python",
  "question": "What is a decorator in Python?",
  "answer": "A decorator is a function that wraps another function...",
  "evaluation": {
    "result": "PASS",
    "confidence_level": "high",
    "reason": "Answer demonstrates good understanding of decorators"
  }
}
```

### Privacy Considerations

1. **Local Storage**: All data is stored locally, not transmitted to external servers
2. **Minimal Data Collection**: Only necessary information is collected
3. **No PII in Logs**: Sensitive information is not logged
4. **Easy Data Deletion**: JSONL format allows easy record removal if requested

### GDPR Compliance Notes

- Data minimization principle followed
- Clear purpose for each data point collected
- Local storage gives full control over data
- No third-party data sharing

---

## Challenges & Solutions

### Challenge 1: LLM Response Formatting

**Problem**: The LLM sometimes wraps JSON output with explanatory text, causing parsing errors.

**Solution**: Implemented a balanced-brace JSON extractor that finds valid JSON objects regardless of surrounding text.

```python
def extract_json(text: str):
    # Finds matching braces to extract valid JSON
    # Handles cases where LLM adds preamble or postamble
```

### Challenge 2: Multi-Technology Question Generation

**Problem**: When users enter multiple technologies (e.g., "Python, SQL"), the LLM sometimes only generates questions for one.

**Solution**: 
- Added regex-based parsing to split tech stack by various separators (commas, slashes, "and")
- Created explicit numbered requirements for each technology
- Added validation to ensure all technologies are covered

### Challenge 3: Evaluation Accuracy

**Problem**: Initial evaluations sometimes returned "ERROR" due to inconsistent LLM output format.

**Solution**: 
- Redesigned evaluation prompt to request complete structured records
- Added fallback parsing for multiple response formats
- Included explicit "NO explanations" instructions

### Challenge 4: Context Maintenance

**Problem**: Maintaining conversation context across multiple interactions.

**Solution**: Used Streamlit's session state to persist:
- Current conversation state
- Candidate information
- Generated questions
- Current question index
- Chat history

---

## Future Improvements

1. **Upgrade LLM Model**: Use larger models (llama3:70b or GPT-4) for better instruction following
2. **Sentiment Analysis**: Gauge candidate confidence/stress during interview
3. **Multilingual Support**: Extend to support non-English candidates
4. **Cloud Deployment**: Deploy on AWS/GCP for broader accessibility
5. **Recruiter Dashboard**: Add admin interface to review evaluations
6. **Resume Parsing**: Auto-extract tech stack from uploaded resumes

---

## Dependencies

```
streamlit>=1.28.0
requests>=2.31.0
```

---
