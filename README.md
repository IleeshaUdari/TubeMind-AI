# 🎬 TubeMind AI — YouTube Video Intelligence Studio

## AI-Powered YouTube Video Analytics, Grounded Q&A & Study Studio

An AI-powered YouTube video intelligence studio that extracts video transcripts and delivers structured summaries, grounded Q&A, key insights, and interactive study flashcards through a modern web studio interface.

The system combines:

- High-performance backend API developed using Python and FastAPI
- Grounded LLM reasoning and transcript processing powered by LangChain & OpenAI
- Interactive intelligence studio UI built with Streamlit

---

# 📌 Project Overview

Learning and researching from long YouTube videos takes significant time due to:

- Lengthy lectures, tutorials, and podcasts
- Difficulty locating specific concepts or timestamps
- Manual note-taking and revision effort
- Risk of generic or ungrounded AI answers

This system analyzes YouTube video transcripts and transforms them into structured knowledge, grounded answers, and study materials.

The intelligence output is generated using:

- Automated YouTube transcript extraction (`fastapi_youtube_video_analyzer.py`)
- Transcript chunking and context grounding pipelines
- LangChain & OpenAI reasoning chains
- Interactive Streamlit studio interface (`streamlit_app.py`)

---

# 🎯 Project Objectives

The objectives of this system are:

- Extract and analyze YouTube video transcripts automatically
- Generate clear, structured video summaries and key takeaways
- Provide grounded Q&A strictly based on video content
- Create interactive flashcards for fast learning and revision
- Eliminate manual note-taking from long video content

---

# 🧠 AI & Backend Architecture

## Core Intelligence Engine

### FastAPI + LangChain + OpenAI

The system uses a decoupled FastAPI and LangChain architecture because:

- Separates transcript extraction and AI reasoning from the Streamlit UI
- Ensures grounded responses anchored to actual video transcript segments
- Handles multi-mode generation (Summaries, Q&A, Flashcards) cleanly
- Supports easy launcher automation across Windows environments

---

# 🔍 Transcript & Intelligence Pipeline

The studio processes video content across multiple stages.

## Transcript Extraction & Cleaning

Includes:

- YouTube URL parsing and Video ID extraction
- Automated caption/transcript retrieval
- Text cleaning and segment formatting
- Context window preparation

---

## Grounded Video Q&A

Video transcripts are indexed and queried so users can ask targeted questions:

- Context-aware question answering
- Transcript-grounded responses to minimize hallucinations
- Topic-specific explanations from video discussions

---

## Automated Study & Flashcard Generation

Video insights are converted into active learning assets:

- Structured executive summary & key bullet points
- Concept-based question & answer flashcards
- Quick revision notes for students and researchers

---

## Hallucination & Context Control

The intelligence pipeline maintains response accuracy by:

- Restricting LLM answers to retrieved video transcript context
- Validating YouTube URLs and transcript availability before inference
- Separating backend analysis logic (`fastapi_youtube_video_analyzer.py`) from UI rendering (`streamlit_app.py`)

---

# 🏗 System Architecture

```text
User
 ↓
Streamlit Intelligence Studio (streamlit_app.py)
 ↓
FastAPI Backend Service (main.py / fastapi_youtube_video_analyzer.py)
 ↓
YouTube Transcript Extractor
 ↓
Text Cleaning & Context Grounding
 ↓
LangChain + OpenAI LLM Pipeline
 ↓
Summaries, Grounded Q&A & Flashcards
```

---

# 🖥 User Interface (Streamlit)

The frontend studio was developed using:

## Streamlit

The UI allows users to analyze any supported YouTube video without running backend scripts manually.

Users can:

- Paste a YouTube video URL
- Generate structured video summaries and insights
- Ask custom questions grounded in the video transcript
- Review generated flashcards for study and revision

---

# ✨ UI Features

## Video Input & Control Panel

The user can provide:

- YouTube video URL
- Analysis mode selection (Summary, Q&A, Flashcards)
- Custom follow-up questions

---

## Intelligence Generation Process

The application:

1. Receives YouTube URL in Streamlit (`streamlit_app.py`)
2. Sends request to the FastAPI backend (`main.py`)
3. Fetches and cleans the video transcript (`fastapi_youtube_video_analyzer.py`)
4. Runs LangChain + OpenAI grounded prompts
5. Displays structured summaries, Q&A responses, and flashcards

---

## Output

The application displays:

- Structured video overview & key insights
- Grounded answers to user questions
- Interactive study flashcards
- Clean transcript breakdown

---

# 🛠 Technology Stack

## Programming

- Python

## Backend & API

- FastAPI
- Uvicorn

## AI & LLM Orchestration

- LangChain
- OpenAI API

## Frontend

- Streamlit

## Automation & Development Tools

- PowerShell & Batch Scripts (`launch_app.ps1`, `launch_app.bat`, `run_studio.ps1`, `run_studio.bat`)
- Visual Studio Code

---

# 📂 Project Structure

```text
TubeMind-AI/
│
├── .streamlit/
│     Streamlit configuration & theme settings
│
├── streamlit_app.py
│     Main Streamlit Video Intelligence Studio UI
│
├── main.py
│     FastAPI application entry point
│
├── fastapi_youtube_video_analyzer.py
│     YouTube transcript extraction & LangChain/OpenAI analysis engine
│
├── launch_app.ps1 / launch_app.bat
│     Quick launch scripts for starting the application
│
├── run_studio.ps1 / run_studio.bat
│     One-click studio runner scripts for backend & frontend
│
├── .env.example
│     Environment variable template for OpenAI API key
│
├── requirements.txt
│     Project dependencies
│
└── README.md
```

---

# ⚙ Installation

## 1. Install dependencies

```bash
pip install -r requirements.txt
```

## 2. Configure environment variables

Copy `.env.example` to `.env` and add your OpenAI API key:

```bash
cp .env.example .env
```

---

# ▶ Run Application

## Option 1: One-Click Studio Launcher (Windows)

Run via PowerShell:

```powershell
.\run_studio.ps1
```

Or double-click `run_studio.bat` / `launch_app.bat`.

## Option 2: Manual Start

Start the FastAPI backend:

```bash
uvicorn main:app --reload
```

Start the Streamlit frontend:

```bash
streamlit run streamlit_app.py
```

The application will open in your browser.

---

# 🔄 System Workflow

```text
YouTube Video URL
        ↓
Transcript Extraction & Cleaning
        ↓
Context Grounding & Chunking
        ↓
LangChain + OpenAI Processing
        ↓
Structured Summary / Q&A / Flashcards
        ↓
Streamlit Studio Interface
        ↓
Interactive Learning Output
```

---

# 📊 System Evaluation

The studio performance is evaluated using:

## Answer Groundedness

Verifies that Q&A responses strictly reflect information present in the video transcript.

---

## Response Latency

Measures end-to-end transcript extraction and LLM generation turnaround time.

---

## Content Coverage

Ensures summaries and flashcards capture core topics across the full video duration.

---

# 🌐 Repository Visibility

This is a **Public Repository**.

The source code, FastAPI analyzer, LangChain pipelines, launcher scripts, and Streamlit studio UI are open for portfolio review and demonstration.

---

# 🚀 Future Improvements

Future upgrades:

- Timestamp-linked citations for every Q&A answer
- Multi-video playlist synthesis and comparison
- Exportable flashcards (Anki / PDF / Markdown)
- Audio/Whisper fallback for videos without captions
- Cloud deployment with Docker
- User study history and authentication

---

# 👨‍💻 Developed By

>>> Public Project >>> FastAPI + LangChain + OpenAI + Streamlit Application Built ❤️ by <a href="https://github.com/IleeshaUdari"><strong>M.G.Ileesha Udari Sasmitha</strong></a>
