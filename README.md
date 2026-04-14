# GenAI Portfolio Project: Book Summary Bot

A practical GenAI demo that summarizes long book excerpts into structured output and supports grounded Q&A:
- TL;DR
- Core ideas
- Actionable takeaways
- Memorable concepts/quotes (only if present in source text)
- Context-grounded Q&A from uploaded book content

## Why this project is good for portfolio
- Shows prompt engineering and anti-hallucination constraints.
- Uses multi-step summarization (chunk -> partial summary -> final reduce summary).
- Includes a mini retrieval pipeline for grounded Q&A.
- Supports TXT/PDF uploads for realistic demo workflows.
- Includes a clean UI for recruiter/client demos.
- Can work with any OpenAI-compatible provider.

## Tech stack
- Python
- Streamlit (UI)
- OpenAI Python SDK (OpenAI-compatible API)
- dotenv for environment config

## Project structure
- app.py: Streamlit UI
- src/config.py: app settings and environment loading
- src/guardrails.py: input sanitization and validation
- src/ingestion.py: TXT/PDF extraction
- src/qa.py: retrieval + grounded Q&A
- src/summarizer.py: map-reduce summarization pipeline
- prompts/system_prompt.txt: system prompt with strict rules
- prompts/qa_system_prompt.txt: grounded Q&A system prompt

## Setup
1. Create a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Create `.env` from `.env.example` and set your key:
   ```env
   GENAI_API_KEY=your_api_key_here
   GENAI_BASE_URL=https://api.openai.com/v1
   GENAI_MODEL=gpt-4.1-mini
   DEFAULT_OUTPUT_LANGUAGE=Vietnamese
   MAX_INPUT_CHARS=50000
   ```
4. Run app:
   streamlit run app.py

## Features
- Paste text or upload TXT/PDF.
- Generate structured summary in multiple styles.
- Ask questions and get context-grounded answers.

## Deploy on Streamlit Cloud (production-ready)
1. Push this project to GitHub.
2. In Streamlit Cloud, create a new app pointing to app.py.
3. Add secrets in Streamlit Cloud app settings (or copy from .streamlit/secrets.toml.example):
   - GENAI_API_KEY
   - GENAI_BASE_URL
   - GENAI_MODEL
   - DEFAULT_OUTPUT_LANGUAGE
   - MAX_INPUT_CHARS
4. Deploy. Streamlit Cloud will install from requirements.txt and use runtime.txt.

## Stability and safety notes
- Input validation blocks low-quality/non-text input.
- Summary and Q&A prompts explicitly prevent hallucination.
- Q&A answers only from retrieved contexts and reports low-confidence cases.

## Suggested demo script
1. Paste a 2-3 chapter excerpt.
2. Run in style `Executive`, length `Medium`.
3. Switch to `Storytelling` and compare outputs.
4. Explain guardrails and chunked summarization design.

## Next upgrades (for stronger portfolio)
- Add embedding-based retrieval for better Q&A accuracy.
- Add summary quality scoring and confidence signals.
- Save summaries and Q&A history to SQLite/Postgres.
- Add user authentication and usage analytics.
