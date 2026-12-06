# Requirements Review Agent

An AI agent that reviews engineering requirements the way a systems engineer would. It flags requirements that are vague, untestable, or written incorrectly, and suggests better rewrites.

Built by a systems engineer moving into AI engineering, to apply requirements-quality practices (unambiguous, singular, verifiable) with an LLM agent.

## Why this matters

Unclear requirements are one of the most common causes of rework, schedule slips, and failed verification. Requirement reviews are usually manual and slow. This agent automates the first pass so engineers can focus on the hard judgment calls.

## What it does

1. **Reads** a requirements document (one requirement per line).
2. **Runs rule-based checks** for common problems:
   - Missing "shall", or weak verbs like "should", "can", "may"
   - Vague terms like "quickly", "user-friendly", "as needed", "reliable"
   - Unresolved placeholders (TBD, TBR)
   - Compound requirements (more than one "shall")
   - Performance requirements with no number or unit
   - Negative requirements ("shall not") that are hard to verify
3. **Reviews each requirement with an LLM** (Claude) that confirms or dismisses each finding, catches issues the rules miss, rates severity, and suggests a measurable rewrite.
4. **Returns a structured report** (validated with Pydantic) and saves a Markdown review file.

## How it works

```
requirements.txt
      │
      ▼
 LangChain tool-calling agent (Claude)
      ├── read_requirements_file  → loads the document
      ├── check_requirements      → rule-based quality checks (req_checker.py)
      └── save_review             → writes requirements_review.md
      │
      ▼
 Structured ReviewReport (Pydantic) → printed summary + saved review
```

Combining deterministic rules with LLM judgment keeps results consistent and explainable, while the LLM adds the context a keyword check can't.

## Example

Input:

```
REQ-001: The system shall respond to user commands quickly.
REQ-003: The mobile app should be user-friendly.
REQ-004: The system shall log temperature data and shall send alerts to the user.
```

Rule-check output:

```
[ISSUES] REQ-001: The system shall respond to user commands quickly.
    - Vague term(s): 'quickly'
    - Performance requirement with no number or unit (not measurable)
[ISSUES] REQ-003: The mobile app should be user-friendly.
    - Weak verb 'should' used instead of 'shall' (not binding)
    - Vague term(s): 'user-friendly'
[ISSUES] REQ-004: The system shall log temperature data and shall send alerts to the user.
    - More than one 'shall' (not singular; split into separate requirements)
```

The agent then suggests rewrites, for example: *"The system shall respond to user commands within <X seconds>."*

## Tech stack

Python · LangChain (tool-calling agent) · Anthropic Claude API · Pydantic · python-dotenv

## Run it

```bash
git clone https://github.com/msindytech/ai-agent.git
cd ai-agent
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then add your Anthropic API key
```

```bash
python requirements_agent.py                      # review the sample requirements
python requirements_agent.py my_requirements.txt  # review your own file
python requirements_agent.py --rules-only         # rule checks only, no API key needed
```

## Project files

| File | What it does |
| --- | --- |
| `requirements_agent.py` | The agent: tools, prompt, structured output |
| `req_checker.py` | Rule-based requirements checker (no dependencies) |
| `sample_requirements.txt` | Demo requirements for a smart thermostat |
| `main.py`, `tools.py` | My first agent: a research assistant with web search, Wikipedia, and file-saving tools |

## What I'd add next

- An evaluation set of labeled requirements to measure the agent's accuracy
- Support for PDF and Word requirement documents
- Traceability checks (does every requirement have a verification method?)
- A simple web interface with Streamlit

## About me

Systems engineer with 10+ years in engineering, now building applied AI tools in Python. [LinkedIn](https://www.linkedin.com/in/indiahuguely)
