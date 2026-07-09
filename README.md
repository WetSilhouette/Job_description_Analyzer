# Job Description Analyzer

A small FastAPI app that compares your resume against a job description using a local LLM (via [Ollama](https://ollama.com)) and reports how well you match — matched/missing skills, strengths, gaps, and application tips. It can also generate a tailored cover letter, and keeps a history of past analyses in SQLite.

## Features

- Upload a resume PDF and paste a job description to get a structured fit analysis (match score, matched/missing skills, strengths, gaps, application tips, summary).
- Generate a tailored cover letter based on the analysis.
- Browse past analyses from a local history view.
- Runs entirely locally — resume/job text is sent only to your local Ollama instance.

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) for dependency management
- [Ollama](https://ollama.com) running locally with a chat-capable model pulled (the model name is set in `MODEL` at the top of [main.py](main.py))

## Setup

```bash
uv sync
```

Make sure Ollama is running and the model referenced in `MODEL` (in `main.py`) is available, e.g.:

```bash
ollama pull <model-name>
```

## Running

```bash
uv run uvicorn app:app --reload
```

Then open `http://127.0.0.1:8000` in your browser.

## API

- `POST /analyze` — form fields `job_description` (text) and `resume` (PDF file). Returns the fit analysis and saves it to history.
- `POST /cover-letter` — JSON body with `job_description`, `resume_text`, and `match_analysis`. Returns a generated cover letter.
- `GET /history` — list of past analyses.
- `GET /history/{analysis_id}` — full details of a specific past analysis.

## Project structure

- `main.py` — PDF parsing and LLM prompts/calls (fit analysis, cover letter generation).
- `app.py` — FastAPI routes and static file serving.
- `db.py` — SQLite (aiosqlite) storage for analysis history.
- `static/` — frontend (`index.html` for analysis, `history.html` for past results).
