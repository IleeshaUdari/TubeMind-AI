# TubeMind AI — YouTube Video Intelligence Studio

Full-stack AI video intelligence studio combining a **FastAPI** async backend, **LangChain + OpenAI** structured analysis, **YouTube transcript & oEmbed extraction**, and an interactive **Streamlit** dashboard.

## Features
- **FastAPI Backend (`fastapi_youtube_video_analyzer.py`)**: `/health`, `/metadata`, `/analyzer`, `/analyzer/deep`, and `/chat` endpoints with Pydantic v2 schemas.
- **Interactive Streamlit Studio (`streamlit_app.py`)**:
  - Executive Brief with topic, summary, insights, takeaways checklist & concepts
  - Visual Analytics with Plotly quality rubric & keyword frequency charts
  - Grounded Video Q&A Chat (`POST /chat`)
  - Interactive Comprehension Quiz & Flashcards
  - Searchable Transcript Explorer & Export (`.md`, `.html`, `.json`)

## Quick Start (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Add your OPENAI_API_KEY inside .env
.\run_studio.ps1
```
