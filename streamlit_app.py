import html
import json
import os
import re
import socket
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, urlparse

import plotly.graph_objects as go
import requests
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
DEFAULT_API_PORT = 8002
DEFAULT_API_URL = os.getenv("TUBEMIND_API_URL", f"http://127.0.0.1:{DEFAULT_API_PORT}")

SAMPLE_VIDEOS = [
    {
        "label": "🤖 AI Essentials Review",
        "title": "99% of Beginners Don't Know the Basics of AI",
        "url": "https://youtu.be/nVyD6THcvDQ?si=7Gv92L8PHPtt-rPD",
        "tag": "AI & Career",
    },
    {
        "label": "🧠 Intro to LLMs (Karpathy)",
        "title": "[1hr Talk] Intro to Large Language Models",
        "url": "https://www.youtube.com/watch?v=zjkBMFhNj_g",
        "tag": "Deep Tech",
    },
    {
        "label": "⚡ Neural Networks (3B1B)",
        "title": "But what is a neural network? | Deep learning",
        "url": "https://www.youtube.com/watch?v=aircAruvnKk",
        "tag": "Visual Math",
    },
]

ANALYSIS_MODES = [
    "Executive Brief",
    "Deep Technical Breakdown",
    "Study & Interview Prep",
    "Creator Audit",
]

OUTPUT_LANGUAGES = [
    "English",
    "Sinhala",
    "Tamil",
    "Hindi",
    "Spanish",
    "French",
]


# ---------------------------------------------------------------------------
# Page Setup & Custom Theme CSS
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="TubeMind AI — YouTube Video Intelligence Studio",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

        :root {
            --bg-main: #060913;
            --bg-card: rgba(15, 23, 42, 0.72);
            --bg-card-hover: rgba(20, 30, 54, 0.88);
            --border-glass: rgba(148, 163, 184, 0.16);
            --accent-indigo: #6366F1;
            --accent-cyan: #22D3EE;
            --accent-violet: #A855F7;
            --accent-emerald: #10B981;
            --text-primary: #F8FAFC;
            --text-muted: #94A3B8;
        }

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        code, pre, .mono {
            font-family: 'JetBrains Mono', monospace !important;
        }

        .stApp {
            background:
                radial-gradient(circle at 12% 8%, rgba(99, 102, 241, 0.16) 0%, transparent 38%),
                radial-gradient(circle at 88% 12%, rgba(34, 211, 238, 0.12) 0%, transparent 36%),
                radial-gradient(circle at 50% 90%, rgba(168, 85, 247, 0.10) 0%, transparent 45%),
                #060913;
            color: var(--text-primary);
        }

        .block-container {
            padding-top: 1.6rem;
            padding-bottom: 3rem;
            max-width: 1380px;
        }

        #MainMenu { visibility: hidden; }
        footer { visibility: hidden; }

        /* Hero Banner */
        .hero-banner {
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.90) 0%, rgba(30, 27, 75, 0.78) 55%, rgba(12, 34, 58, 0.85) 100%);
            border: 1px solid rgba(99, 102, 241, 0.30);
            border-radius: 22px;
            padding: 1.75rem 2rem;
            margin-bottom: 1.35rem;
            position: relative;
            overflow: hidden;
            box-shadow: 0 20px 50px rgba(2, 6, 23, 0.55);
        }

        .hero-pill {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 5px 13px;
            border-radius: 999px;
            background: rgba(99, 102, 241, 0.18);
            border: 1px solid rgba(129, 140, 248, 0.42);
            color: #C7D2FE;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.03em;
            margin-bottom: 0.75rem;
        }

        .hero-title {
            font-size: 2.25rem;
            font-weight: 800;
            line-height: 1.15;
            margin: 0 0 0.45rem 0;
            background: linear-gradient(90deg, #FFFFFF 0%, #C7D2FE 48%, #67E8F9 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .hero-sub {
            color: #CBD5E1;
            font-size: 0.98rem;
            line-height: 1.55;
            margin: 0;
            max-width: 820px;
        }

        /* Glass Card */
        .glass-card {
            background: var(--bg-card);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid var(--border-glass);
            border-radius: 18px;
            padding: 1.25rem 1.35rem;
            margin-bottom: 1rem;
            transition: transform 0.18s ease, border-color 0.18s ease, background 0.18s ease;
            box-shadow: 0 10px 30px rgba(2, 6, 23, 0.35);
        }

        .glass-card:hover {
            border-color: rgba(99, 102, 241, 0.42);
            background: var(--bg-card-hover);
            transform: translateY(-2px);
        }

        .kpi-card {
            background: linear-gradient(160deg, rgba(15, 23, 42, 0.9) 0%, rgba(17, 24, 39, 0.75) 100%);
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 16px;
            padding: 1rem 1.15rem;
            position: relative;
            overflow: hidden;
            min-height: 112px;
        }

        .kpi-accent-bar {
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
        }

        .kpi-label {
            font-size: 0.74rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #94A3B8;
            font-weight: 700;
            margin-bottom: 0.35rem;
        }

        .kpi-value {
            font-size: 1.6rem;
            font-weight: 800;
            color: #F8FAFC;
            line-height: 1.2;
        }

        .kpi-sub {
            font-size: 0.80rem;
            color: #94A3B8;
            margin-top: 0.25rem;
        }

        .insight-card {
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.84), rgba(30, 41, 59, 0.56));
            border: 1px solid rgba(99, 102, 241, 0.24);
            border-left: 4px solid #6366F1;
            border-radius: 14px;
            padding: 1rem 1.15rem;
            margin-bottom: 0.8rem;
            transition: all 0.2s ease;
        }

        .insight-card:hover {
            border-left-color: #22D3EE;
            transform: translateX(3px);
        }

        .insight-num {
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 700;
            padding: 2px 9px;
            border-radius: 999px;
            background: rgba(99, 102, 241, 0.22);
            color: #A5B4FC;
            margin-bottom: 0.4rem;
            letter-spacing: 0.05em;
        }

        .chip-row {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 0.45rem;
        }

        .concept-chip {
            display: inline-flex;
            align-items: center;
            padding: 5px 12px;
            border-radius: 999px;
            background: rgba(34, 211, 238, 0.11);
            border: 1px solid rgba(34, 211, 238, 0.32);
            color: #A5F3FC;
            font-size: 0.82rem;
            font-weight: 600;
        }

        .status-badge-online {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            padding: 5px 12px;
            border-radius: 999px;
            background: rgba(16, 185, 129, 0.14);
            border: 1px solid rgba(16, 185, 129, 0.45);
            color: #6EE7B7;
            font-size: 0.80rem;
            font-weight: 700;
        }

        .status-badge-offline {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            padding: 5px 12px;
            border-radius: 999px;
            background: rgba(244, 63, 94, 0.14);
            border: 1px solid rgba(244, 63, 94, 0.45);
            color: #FDA4AF;
            font-size: 0.80rem;
            font-weight: 700;
        }

        .pulse-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #10B981;
            box-shadow: 0 0 10px #10B981;
            display: inline-block;
        }

        .chapter-card {
            background: rgba(15, 23, 42, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 14px;
            padding: 0.95rem 1.15rem;
            margin-bottom: 0.75rem;
        }

        .highlight-mark {
            background: rgba(250, 204, 21, 0.28);
            color: #FEF08A;
            padding: 1px 4px;
            border-radius: 4px;
            font-weight: 600;
        }

        .transcript-box {
            background: rgba(2, 6, 23, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.2);
            border-radius: 14px;
            padding: 1.2rem;
            max-height: 440px;
            overflow-y: auto;
            line-height: 1.7;
            color: #E2E8F0;
            font-size: 0.93rem;
        }

        /* Tabs styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background: rgba(15, 23, 42, 0.6);
            padding: 6px;
            border-radius: 14px;
            border: 1px solid rgba(148, 163, 184, 0.14);
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 10px;
            padding: 8px 16px;
            font-weight: 600;
            color: #94A3B8;
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(90deg, rgba(99, 102, 241, 0.35), rgba(34, 211, 238, 0.22)) !important;
            color: #F8FAFC !important;
            border: 1px solid rgba(129, 140, 248, 0.45) !important;
        }

        /* Primary buttons */
        div.stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #6366F1 0%, #4F46E5 50%, #06B6D4 100%);
            border: none;
            color: white;
            font-weight: 700;
            border-radius: 12px;
            padding: 0.62rem 1.25rem;
            box-shadow: 0 8px 24px rgba(99, 102, 241, 0.35);
            transition: all 0.2s ease;
        }

        div.stButton > button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 12px 28px rgba(34, 211, 238, 0.35);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Backend Connectivity & Helper Utilities
# ---------------------------------------------------------------------------
def extract_video_id_local(url: str) -> Optional[str]:
    cleaned = (url or "").strip()
    if not cleaned:
        return None
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", cleaned):
        return cleaned
    parsed = urlparse(cleaned)
    host = parsed.netloc.lower()
    path = parsed.path
    vid = None
    if "youtu.be" in host:
        vid = path.lstrip("/").split("/")[0]
    elif "youtube.com" in host or "youtube-nocookie.com" in host:
        if path == "/watch":
            vid = parse_qs(parsed.query).get("v", [None])[0]
        elif path.startswith(("/embed/", "/shorts/", "/live/", "/v/")):
            parts = [p for p in path.split("/") if p]
            if len(parts) >= 2:
                vid = parts[1]
    if vid and re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
        return vid
    return None


def is_port_open(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=0.6):
            return True
    except OSError:
        return False


def check_api_health(api_url: str) -> Dict[str, Any]:
    start = time.perf_counter()
    try:
        resp = requests.get(f"{api_url.rstrip('/')}/health", timeout=2.5)
        latency = int((time.perf_counter() - start) * 1000)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("service") == "tubemind-youtube-analyzer":
                data["online"] = True
                data["latency_ms"] = latency
                return data
    except Exception:
        pass
    return {"online": False, "latency_ms": None, "model": "gpt-4o-mini", "api_key_configured": False}


def start_local_fastapi_server() -> bool:
    """Spawn uvicorn for fastapi_youtube_video_analyzer:app if not already listening on DEFAULT_API_PORT."""
    if is_port_open("127.0.0.1", DEFAULT_API_PORT):
        return True

    creationflags = 0
    if sys.platform == "win32":
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)

    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "fastapi_youtube_video_analyzer:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(DEFAULT_API_PORT),
        ],
        cwd=str(APP_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
    )
    st.session_state["backend_pid"] = proc.pid

    for _ in range(45):
        if is_port_open("127.0.0.1", DEFAULT_API_PORT):
            return True
        time.sleep(0.4)
    return False


@st.cache_data(ttl=300, show_spinner=False)
def fetch_preview_metadata(api_url: str, url: str) -> Optional[Dict[str, Any]]:
    try:
        resp = requests.post(f"{api_url.rstrip('/')}/metadata", json={"url": url}, timeout=8)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    vid = extract_video_id_local(url)
    if not vid:
        return None
    return {
        "video_id": vid,
        "normalized_url": f"https://www.youtube.com/watch?v={vid}",
        "title": f"YouTube Video ({vid})",
        "author_name": "YouTube Creator",
        "thumbnail_url": f"https://img.youtube.com/vi/{vid}/hqdefault.jpg",
        "embed_url": f"https://www.youtube.com/embed/{vid}",
    }


def call_deep_analyze(api_url: str, url: str, mode: str, language: str) -> Dict[str, Any]:
    resp = requests.post(
        f"{api_url.rstrip('/')}/analyzer/deep",
        json={"url": url, "analysis_mode": mode, "target_language": language},
        timeout=120,
    )
    if resp.status_code != 200:
        detail = resp.json().get("detail", resp.text) if resp.headers.get("content-type", "").startswith("application/json") else resp.text
        raise RuntimeError(detail)
    return resp.json()


def call_basic_analyze(api_url: str, url: str) -> Dict[str, Any]:
    resp = requests.post(
        f"{api_url.rstrip('/')}/analyzer",
        json={"url": url},
        timeout=90,
    )
    if resp.status_code != 200:
        detail = resp.json().get("detail", resp.text) if resp.headers.get("content-type", "").startswith("application/json") else resp.text
        raise RuntimeError(detail)
    return resp.json()


def call_video_chat(api_url: str, transcript: str, question: str, topic: str, history: List[Dict[str, str]]) -> Dict[str, Any]:
    resp = requests.post(
        f"{api_url.rstrip('/')}/chat",
        json={
            "transcript": transcript,
            "question": question,
            "topic": topic,
            "history": history,
        },
        timeout=60,
    )
    if resp.status_code != 200:
        detail = resp.json().get("detail", resp.text) if resp.headers.get("content-type", "").startswith("application/json") else resp.text
        raise RuntimeError(detail)
    return resp.json()


# ---------------------------------------------------------------------------
# Export Generators
# ---------------------------------------------------------------------------
def build_markdown_report(result: Dict[str, Any]) -> str:
    a = result["analysis"]
    m = result["metadata"]
    s = result["stats"]
    q = a["quality_scores"]

    lines = [
        f"# {m['title']}",
        "",
        f"- **Channel:** {m['author_name']}",
        f"- **URL:** {m['normalized_url']}",
        f"- **Analysis Mode:** {result['analysis_mode']} | **Language:** {result['target_language']}",
        f"- **Model:** {result['model']} | **Difficulty:** {a['difficulty_level']} | **Tone:** {a['tone']}",
        f"- **Overall Value Score:** {q['overall_value']}/100",
        f"- **Transcript Stats:** {s['word_count']} words (~{s['estimated_reading_minutes']} min read)",
        "",
        "## Main Topic",
        a["topic"],
        "",
        "## Executive Summary",
        a["summary"],
        "",
        "## Positive Insights",
        *[f"{i}. {item}" for i, item in enumerate(a["insights"], 1)],
        "",
        "## Actionable Takeaways",
        *[f"- [ ] {item}" for item in a["key_takeaways"]],
        "",
        "## Target Audience",
        a["audience"],
        "",
        "## Thematic Chapters",
        *[f"### {ch['title']}\n{ch['summary']}\n" for ch in a["chapters"]],
        "## Core Concepts",
        ", ".join(a["key_concepts"]),
    ]
    return "\n".join(lines)


def build_html_report(result: Dict[str, Any]) -> str:
    a = result["analysis"]
    m = result["metadata"]
    q = a["quality_scores"]
    insights_html = "".join(f"<li>{html.escape(item)}</li>" for item in a["insights"])
    takeaways_html = "".join(f"<li>{html.escape(item)}</li>" for item in a["key_takeaways"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>{html.escape(m['title'])} — TubeMind AI Report</title>
<style>
  body {{ font-family: Arial, sans-serif; background: #0f172a; color: #f8fafc; padding: 32px; max-width: 900px; margin: auto; line-height: 1.6; }}
  .card {{ background: #1e293b; border: 1px solid #334155; border-radius: 14px; padding: 20px; margin-bottom: 18px; }}
  h1, h2 {{ color: #a5b4fc; }}
  .badge {{ display: inline-block; background: #312e81; color: #c7d2fe; padding: 4px 10px; border-radius: 999px; font-size: 13px; margin-right: 6px; }}
</style>
</head>
<body>
  <div class="card">
    <h1>{html.escape(m['title'])}</h1>
    <p><strong>Channel:</strong> {html.escape(m['author_name'])} | <a style="color:#67e8f9" href="{html.escape(m['normalized_url'])}">Watch on YouTube</a></p>
    <span class="badge">Value Score: {q['overall_value']}/100</span>
    <span class="badge">{html.escape(a['difficulty_level'])}</span>
    <span class="badge">{html.escape(a['tone'])}</span>
  </div>
  <div class="card"><h2>Main Topic</h2><p>{html.escape(a['topic'])}</p></div>
  <div class="card"><h2>Executive Summary</h2><p>{html.escape(a['summary'])}</p></div>
  <div class="card"><h2>Positive Insights</h2><ol>{insights_html}</ol></div>
  <div class="card"><h2>Actionable Takeaways</h2><ul>{takeaways_html}</ul></div>
  <div class="card"><h2>Recommended Audience</h2><p>{html.escape(a['audience'])}</p></div>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Charts (Plotly)
# ---------------------------------------------------------------------------
def make_quality_radar(scores: Dict[str, int], title_label: str = "Selected Video") -> go.Figure:
    categories = ["Clarity", "Technical Depth", "Actionability", "Engagement", "Overall Value"]
    vals = [
        scores["clarity"],
        scores["depth"],
        scores["actionability"],
        scores["engagement"],
        scores["overall_value"],
    ]
    categories_closed = categories + [categories[0]]
    vals_closed = vals + [vals[0]]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=vals_closed,
            theta=categories_closed,
            fill="toself",
            name=title_label,
            line=dict(color="#22D3EE", width=2.5),
            fillcolor="rgba(99, 102, 241, 0.30)",
            marker=dict(size=7, color="#818CF8"),
        )
    )
    fig.update_layout(
        polar=dict(
            bgcolor="rgba(15, 23, 42, 0.55)",
            radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(148,163,184,0.2)", tickfont=dict(color="#94A3B8", size=10)),
            angularaxis=dict(gridcolor="rgba(148,163,184,0.2)", tickfont=dict(color="#E2E8F0", size=12)),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=45, r=45, t=30, b=30),
        height=360,
        showlegend=False,
    )
    return fig


def make_comparison_radar(res_a: Dict[str, Any], res_b: Dict[str, Any]) -> go.Figure:
    categories = ["Clarity", "Depth", "Actionability", "Engagement", "Overall Value"]
    cats_closed = categories + [categories[0]]

    def extract_vals(r: Dict[str, Any]) -> List[int]:
        q = r["analysis"]["quality_scores"]
        v = [q["clarity"], q["depth"], q["actionability"], q["engagement"], q["overall_value"]]
        return v + [v[0]]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=extract_vals(res_a),
            theta=cats_closed,
            fill="toself",
            name=res_a["metadata"]["title"][:32],
            line=dict(color="#6366F1", width=2.5),
            fillcolor="rgba(99, 102, 241, 0.25)",
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=extract_vals(res_b),
            theta=cats_closed,
            fill="toself",
            name=res_b["metadata"]["title"][:32],
            line=dict(color="#22D3EE", width=2.5),
            fillcolor="rgba(34, 211, 238, 0.20)",
        )
    )
    fig.update_layout(
        polar=dict(
            bgcolor="rgba(15, 23, 42, 0.55)",
            radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(148,163,184,0.2)", tickfont=dict(color="#94A3B8")),
            angularaxis=dict(gridcolor="rgba(148,163,184,0.2)", tickfont=dict(color="#E2E8F0")),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=-0.18, xanchor="center", x=0.5, font=dict(color="#E2E8F0")),
        margin=dict(l=40, r=40, t=25, b=55),
        height=390,
    )
    return fig


def make_keyword_bar(top_keywords: List[Dict[str, Any]]) -> go.Figure:
    if not top_keywords:
        return go.Figure()
    words = [item["keyword"] for item in reversed(top_keywords)]
    counts = [item["count"] for item in reversed(top_keywords)]

    fig = go.Figure(
        go.Bar(
            x=counts,
            y=words,
            orientation="h",
            marker=dict(
                color=counts,
                colorscale=[[0, "#4F46E5"], [0.5, "#6366F1"], [1, "#22D3EE"]],
                line=dict(width=0),
            ),
            text=counts,
            textposition="outside",
            textfont=dict(color="#E2E8F0"),
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15, 23, 42, 0.45)",
        xaxis=dict(title="Mentions in Transcript", gridcolor="rgba(148,163,184,0.12)", tickfont=dict(color="#94A3B8"), title_font=dict(color="#94A3B8")),
        yaxis=dict(tickfont=dict(color="#F1F5F9", size=12)),
        margin=dict(l=15, r=35, t=15, b=35),
        height=360,
    )
    return fig


# ---------------------------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------------------------
def init_session_state() -> None:
    defaults = {
        "api_url": DEFAULT_API_URL,
        "url_input": SAMPLE_VIDEOS[0]["url"],
        "current_result": None,
        "basic_result": None,
        "history": [],
        "chat_histories": {},  # video_id -> list of {role, content}
        "auto_boot_attempted": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_session_state()
inject_custom_css()

# Auto-boot local FastAPI server seamlessly once on startup if pointing to default local port
if (
    st.session_state["api_url"].rstrip("/") == DEFAULT_API_URL
    and not st.session_state["auto_boot_attempted"]
):
    st.session_state["auto_boot_attempted"] = True
    if not is_port_open("127.0.0.1", DEFAULT_API_PORT):
        start_local_fastapi_server()

health = check_api_health(st.session_state["api_url"])


# ---------------------------------------------------------------------------
# Sidebar — Control Center, Telemetry & History
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🎛️ Studio Control Center")

    if health["online"]:
        st.markdown(
            f"""
            <div class="status-badge-online">
                <span class="pulse-dot"></span>
                FastAPI Online • {health['latency_ms']} ms
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="status-badge-offline">
                ● FastAPI Offline
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🚀 Launch FastAPI Backend", width="stretch", type="primary"):
            with st.spinner(f"Starting Uvicorn FastAPI server on port {DEFAULT_API_PORT}..."):
                ok = start_local_fastapi_server()
            if ok:
                st.success(f"FastAPI is live on {DEFAULT_API_URL}")
                st.rerun()
            else:
                st.error("Failed to start FastAPI automatically. Run uvicorn manually.")

    st.caption(
        f"Model: `{health.get('model', 'gpt-4o-mini')}` | "
        f"OpenAI Key: {'✅ Ready' if health.get('api_key_configured') else '⚠️ Check .env'}"
    )

    with st.expander("🔌 Backend Connection", expanded=False):
        api_input = st.text_input("FastAPI Base URL", value=st.session_state["api_url"])
        if api_input.strip() != st.session_state["api_url"]:
            st.session_state["api_url"] = api_input.strip()
            st.rerun()
        st.markdown(f"[📖 Open FastAPI Swagger Docs]({st.session_state['api_url'].rstrip('/')}/docs)")

    st.divider()
    st.markdown("### ⚡ Quick-Demo Presets")
    st.caption("One-click verified videos for live interview demos:")
    for sample in SAMPLE_VIDEOS:
        if st.button(f"{sample['label']}", key=f"preset_{sample['url']}", width="stretch"):
            st.session_state["url_input"] = sample["url"]
            st.rerun()

    st.divider()
    st.markdown("### 🕘 Session History")
    if not st.session_state["history"]:
        st.caption("Analyzed videos will appear here for instant switching and comparison.")
    else:
        for idx, item in enumerate(reversed(st.session_state["history"])):
            real_idx = len(st.session_state["history"]) - 1 - idx
            score = item["analysis"]["quality_scores"]["overall_value"]
            short_title = item["metadata"]["title"][:34] + ("..." if len(item["metadata"]["title"]) > 34 else "")
            if st.button(
                f"🎬 {short_title} ({score}/100)",
                key=f"hist_{real_idx}_{item['metadata']['video_id']}",
                width="stretch",
            ):
                st.session_state["current_result"] = item
                st.session_state["url_input"] = item["metadata"]["normalized_url"]
                st.rerun()


# ---------------------------------------------------------------------------
# Hero Header
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-pill">✨ FASTAPI + LANGCHAIN + OPENAI GPT-4O-MINI</div>
        <h1 class="hero-title">TubeMind AI — YouTube Video Intelligence Studio</h1>
        <p class="hero-sub">
            Transform any YouTube video into structured executive intelligence, visual quality analytics,
            interactive study flashcards, and transcript-grounded AI Q&amp;A in seconds.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Input & Live Video Preview Studio
# ---------------------------------------------------------------------------
col_input, col_preview = st.columns([1.35, 1.0], gap="large")

with col_input:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("#### 🔗 Video Source & Analysis Configuration")

    url_val = st.text_input(
        "YouTube Video URL",
        key="url_input",
        placeholder="Paste any youtube.com/watch?v=..., youtu.be/..., or /shorts/... link",
    )

    cfg_col1, cfg_col2 = st.columns(2)
    with cfg_col1:
        analysis_mode = st.selectbox("🎯 Analysis Lens", ANALYSIS_MODES, index=0)
    with cfg_col2:
        target_language = st.selectbox("🌍 Output Language", OUTPUT_LANGUAGES, index=0)

    btn_col1, btn_col2 = st.columns([1.6, 1.0])
    with btn_col1:
        run_deep = st.button("✨ Analyze Video with AI", type="primary", width="stretch")
    with btn_col2:
        run_basic = st.button("⚡ Test Classic /analyzer", width="stretch", help="Calls the original POST /analyzer endpoint for direct API verification")

    st.markdown("</div>", unsafe_allow_html=True)

with col_preview:
    vid = extract_video_id_local(url_val)
    if vid:
        meta = fetch_preview_metadata(st.session_state["api_url"], url_val) if health["online"] else None
        title_txt = meta["title"] if meta else f"YouTube Video ({vid})"
        author_txt = meta["author_name"] if meta else "YouTube Creator"
        norm_url = meta["normalized_url"] if meta else f"https://www.youtube.com/watch?v={vid}"

        st.markdown(
            f"""
            <div class="glass-card" style="padding: 1rem 1.15rem;">
                <div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.08em; color:#22D3EE; font-weight:700;">
                    📺 Live Video Preview • ID: {html.escape(vid)}
                </div>
                <div style="font-size:1.03rem; font-weight:700; color:#F8FAFC; margin:0.3rem 0 0.15rem 0;">
                    {html.escape(title_txt)}
                </div>
                <div style="font-size:0.84rem; color:#94A3B8; margin-bottom:0.55rem;">
                    Channel: {html.escape(author_txt)}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.video(norm_url)
    else:
        st.markdown(
            """
            <div class="glass-card" style="min-height: 235px; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center;">
                <div style="font-size:2.2rem; margin-bottom:0.4rem;">🎬</div>
                <div style="font-weight:700; font-size:1.05rem; color:#E2E8F0;">Ready for a YouTube Link</div>
                <div style="color:#94A3B8; font-size:0.88rem; max-width:300px; margin-top:0.25rem;">
                    Paste a URL on the left or click a Quick-Demo Preset in the sidebar to preview &amp; analyze.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Trigger Analysis Flows
# ---------------------------------------------------------------------------
if run_deep:
    if not health["online"]:
        st.error("FastAPI backend is offline. Click 'Launch FastAPI Backend' in the sidebar first.")
    elif not extract_video_id_local(url_val):
        st.warning("Please enter a valid YouTube URL before running analysis.")
    else:
        with st.status("🚀 Running TubeMind AI Pipeline...", expanded=True) as status:
            st.write("1️⃣ Extracting YouTube metadata & normalizing video URL...")
            time.sleep(0.15)
            st.write("2️⃣ Fetching caption transcript via `YoutubeLoader`...")
            st.write(f"3️⃣ Generating structured `{analysis_mode}` intelligence in `{target_language}` via FastAPI `/analyzer/deep`...")
            try:
                result = call_deep_analyze(st.session_state["api_url"], url_val, analysis_mode, target_language)
                result["analyzed_at"] = datetime.now().strftime("%H:%M:%S")
                st.session_state["current_result"] = result

                # Deduplicate or update history by video_id + mode + language
                existing = [
                    h for h in st.session_state["history"]
                    if not (
                        h["metadata"]["video_id"] == result["metadata"]["video_id"]
                        and h["analysis_mode"] == result["analysis_mode"]
                        and h["target_language"] == result["target_language"]
                    )
                ]
                existing.append(result)
                st.session_state["history"] = existing[-10:]

                vid_id = result["metadata"]["video_id"]
                if vid_id not in st.session_state["chat_histories"]:
                    st.session_state["chat_histories"][vid_id] = []

                st.write(f"4️⃣ Completed in **{result['processing_time_ms']} ms**! Rendering interactive workspace...")
                status.update(label=f"✅ Analysis Complete ({result['processing_time_ms']} ms)", state="complete", expanded=False)
            except Exception as exc:
                status.update(label="❌ Analysis Failed", state="error", expanded=True)
                st.error(f"Backend error: {exc}")

if run_basic:
    if not health["online"]:
        st.error("FastAPI backend is offline. Click 'Launch FastAPI Backend' in the sidebar first.")
    elif not extract_video_id_local(url_val):
        st.warning("Please enter a valid YouTube URL.")
    else:
        with st.spinner("Calling classic POST /analyzer endpoint..."):
            try:
                basic = call_basic_analyze(st.session_state["api_url"], url_val)
                st.session_state["basic_result"] = basic
                st.toast("Classic /analyzer endpoint responded with 200 OK!", icon="⚡")
            except Exception as exc:
                st.error(f"/analyzer error: {exc}")

if st.session_state.get("basic_result"):
    with st.expander("⚡ Classic Endpoint (`POST /analyzer`) Live Response", expanded=True):
        st.json(st.session_state["basic_result"])


# ---------------------------------------------------------------------------
# Main Interactive Results Workspace
# ---------------------------------------------------------------------------
res = st.session_state.get("current_result")

if not res:
    st.markdown(
        """
        <div class="glass-card" style="margin-top: 0.75rem;">
            <div style="font-size:0.8rem; color:#818CF8; font-weight:700; text-transform:uppercase; letter-spacing:0.08em;">
                What You Get When You Click Analyze
            </div>
            <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; margin-top: 0.85rem;">
                <div>
                    <div style="font-weight:700; color:#F8FAFC;">🎯 Executive Brief</div>
                    <div style="color:#94A3B8; font-size:0.86rem;">Topic, positive insights, summary, interactive takeaways &amp; target audience.</div>
                </div>
                <div>
                    <div style="font-weight:700; color:#F8FAFC;">📊 Visual Analytics</div>
                    <div style="color:#94A3B8; font-size:0.86rem;">Interactive Plotly quality radar, keyword frequency &amp; chapter progression.</div>
                </div>
                <div>
                    <div style="font-weight:700; color:#F8FAFC;">💬 Ask the Video AI</div>
                    <div style="color:#94A3B8; font-size:0.86rem;">Live conversational Q&amp;A strictly grounded in the video's transcript.</div>
                </div>
                <div>
                    <div style="font-weight:700; color:#F8FAFC;">🧠 Quiz &amp; Architecture</div>
                    <div style="color:#94A3B8; font-size:0.86rem;">Self-check flashcards, transcript search, video comparison &amp; live API JSON.</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    analysis = res["analysis"]
    metadata = res["metadata"]
    stats = res["stats"]
    scores = analysis["quality_scores"]
    vid_id = metadata["video_id"]

    # KPI Strip
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-accent-bar" style="background: linear-gradient(90deg, #6366F1, #22D3EE);"></div>
                <div class="kpi-label">Overall Value Score</div>
                <div class="kpi-value">{scores['overall_value']} / 100</div>
                <div class="kpi-sub">Clarity {scores['clarity']} • Depth {scores['depth']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-accent-bar" style="background: linear-gradient(90deg, #22D3EE, #10B981);"></div>
                <div class="kpi-label">Difficulty &amp; Tone</div>
                <div class="kpi-value">{html.escape(analysis['difficulty_level'])}</div>
                <div class="kpi-sub">{html.escape(analysis['tone'])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-accent-bar" style="background: linear-gradient(90deg, #A855F7, #EC4899);"></div>
                <div class="kpi-label">Transcript Footprint</div>
                <div class="kpi-value">{stats['word_count']:,} words</div>
                <div class="kpi-sub">~{stats['estimated_reading_minutes']} min read • {stats['sentence_count']} sentences</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-accent-bar" style="background: linear-gradient(90deg, #F59E0B, #EF4444);"></div>
                <div class="kpi-label">Pipeline Telemetry</div>
                <div class="kpi-value">{res['processing_time_ms']} ms</div>
                <div class="kpi-sub">{html.escape(res['analysis_mode'])} • {html.escape(res['target_language'])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 12px'></div>", unsafe_allow_html=True)

    tab_brief, tab_analytics, tab_chat, tab_quiz, tab_transcript, tab_arch = st.tabs(
        [
            "🎯 Executive Brief",
            "📊 Visual Analytics",
            "💬 Ask the Video",
            "🧠 Quiz & Flashcards",
            "📜 Transcript Explorer",
            "⚙️ Compare, Export & API",
        ]
    )

    # ------------------------------------------------------------------
    # TAB 1: Executive Brief
    # ------------------------------------------------------------------
    with tab_brief:
        left_b, right_b = st.columns([1.45, 1.0], gap="large")

        with left_b:
            st.markdown(
                f"""
                <div class="glass-card">
                    <div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.08em; color:#22D3EE; font-weight:700;">
                        📌 Main Topic Covered
                    </div>
                    <div style="font-size:1.32rem; font-weight:800; color:#F8FAFC; margin-top:0.35rem; line-height:1.35;">
                        {html.escape(analysis['topic'])}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown(
                f"""
                <div class="glass-card">
                    <div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.08em; color:#A5B4FC; font-weight:700;">
                        📝 Executive Summary
                    </div>
                    <div style="font-size:0.98rem; color:#E2E8F0; margin-top:0.45rem; line-height:1.7;">
                        {html.escape(analysis['summary'])}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown("#### ✨ Positive Insights")
            for idx, insight in enumerate(analysis["insights"], 1):
                st.markdown(
                    f"""
                    <div class="insight-card">
                        <div class="insight-num">INSIGHT 0{idx}</div>
                        <div style="color:#F1F5F9; font-size:0.96rem; line-height:1.55;">
                            {html.escape(insight)}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with right_b:
            st.markdown(
                f"""
                <div class="glass-card">
                    <div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.08em; color:#34D399; font-weight:700;">
                        👥 Recommended Audience
                    </div>
                    <div style="font-size:0.95rem; color:#E2E8F0; margin-top:0.45rem; line-height:1.6;">
                        {html.escape(analysis['audience'])}
                    </div>
                    <div style="margin-top:0.8rem; font-size:0.8rem; color:#94A3B8;">
                        Sentiment Profile: <strong style="color:#F8FAFC;">{html.escape(analysis['sentiment_label'])}</strong>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("#### ✅ Actionable Takeaways")
            st.caption("Interactive checklist — track actions from this video:")
            for idx, tk in enumerate(analysis["key_takeaways"]):
                st.checkbox(tk, key=f"takeaway_{vid_id}_{res['analysis_mode']}_{idx}")
            st.markdown("</div>", unsafe_allow_html=True)

            chips_html = "".join(
                f'<span class="concept-chip">#{html.escape(c)}</span>'
                for c in analysis["key_concepts"]
            )
            st.markdown(
                f"""
                <div class="glass-card">
                    <div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.08em; color:#22D3EE; font-weight:700;">
                        🏷️ Core Concepts Extracted
                    </div>
                    <div class="chip-row">{chips_html}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # ------------------------------------------------------------------
    # TAB 2: Visual Analytics
    # ------------------------------------------------------------------
    with tab_analytics:
        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("#### 🕸️ Content Quality Rubric")
            st.caption("Multi-dimensional evaluation scored by GPT-4o-mini from the transcript")
            st.plotly_chart(make_quality_radar(scores, metadata["title"]), width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("#### 📊 Top Transcript Keywords")
            st.caption("Most frequent meaningful terms extracted directly from the video transcript")
            st.plotly_chart(make_keyword_bar(stats["top_keywords"]), width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("#### 🧭 Thematic Content Flow")
        ch_cols = st.columns(min(len(analysis["chapters"]), 3) or 1)
        for i, ch in enumerate(analysis["chapters"]):
            with ch_cols[i % len(ch_cols)]:
                st.markdown(
                    f"""
                    <div class="chapter-card">
                        <div style="font-size:0.74rem; color:#818CF8; font-weight:700; letter-spacing:0.06em;">
                            SECTION 0{i+1}
                        </div>
                        <div style="font-size:1.02rem; font-weight:700; color:#F8FAFC; margin:0.25rem 0 0.35rem 0;">
                            {html.escape(ch['title'])}
                        </div>
                        <div style="font-size:0.89rem; color:#CBD5E1; line-height:1.55;">
                            {html.escape(ch['summary'])}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    # ------------------------------------------------------------------
    # TAB 3: Ask the Video (Grounded AI Q&A)
    # ------------------------------------------------------------------
    with tab_chat:
        st.markdown("#### 💬 Ask the Video — Grounded Conversational Q&A")
        st.caption("Every response is answered by FastAPI `POST /chat` using only the extracted transcript.")

        if vid_id not in st.session_state["chat_histories"]:
            st.session_state["chat_histories"][vid_id] = []

        chat_log = st.session_state["chat_histories"][vid_id]

        # Quick suggestion prompt pills
        st.markdown("**Quick Prompts:**")
        s_cols = st.columns(4)
        suggestions = [
            "Summarize the core message in 3 bullets.",
            "What are the best practical tips in this video?",
            "Generate 3 interview questions from this talk.",
            "Who might NOT find this video useful and why?",
        ]
        selected_prompt = None
        for idx, s_text in enumerate(suggestions):
            if s_cols[idx].button(s_text, key=f"sugg_{vid_id}_{idx}", width="stretch"):
                selected_prompt = s_text

        # Render existing chat messages
        for msg in chat_log:
            with st.chat_message(msg["role"], avatar="🧑‍💻" if msg["role"] == "user" else "🤖"):
                st.markdown(msg["content"])

        user_q = st.chat_input("Ask anything about this video...", key=f"chat_in_{vid_id}")
        prompt_to_send = selected_prompt or user_q

        if prompt_to_send:
            chat_log.append({"role": "user", "content": prompt_to_send})
            with st.chat_message("user", avatar="🧑‍💻"):
                st.markdown(prompt_to_send)

            with st.chat_message("assistant", avatar="🤖"):
                with st.spinner("Thinking over the video transcript..."):
                    try:
                        reply = call_video_chat(
                            st.session_state["api_url"],
                            transcript=res["transcript"],
                            question=prompt_to_send,
                            topic=analysis["topic"],
                            history=chat_log[:-1],
                        )
                        ans_text = reply["answer"]
                        st.markdown(ans_text)
                        st.caption(f"Answered in {reply['processing_time_ms']} ms via `{reply['model']}`")
                        chat_log.append({"role": "assistant", "content": ans_text})
                    except Exception as exc:
                        err_msg = f"Could not get response: {exc}"
                        st.error(err_msg)
                        chat_log.append({"role": "assistant", "content": err_msg})

        if chat_log:
            if st.button("🧹 Clear Chat History", key=f"clear_chat_{vid_id}"):
                st.session_state["chat_histories"][vid_id] = []
                st.rerun()

    # ------------------------------------------------------------------
    # TAB 4: Interactive Quiz & Flashcards
    # ------------------------------------------------------------------
    with tab_quiz:
        st.markdown("#### 🧠 Interactive Comprehension & Interview Flashcards")
        st.caption("Test understanding or demonstrate AI-generated study aids live to the interview panel.")

        for i, q_item in enumerate(analysis["quiz_questions"], 1):
            st.markdown(
                f"""
                <div class="glass-card" style="margin-bottom:0.45rem;">
                    <div style="font-size:0.75rem; color:#22D3EE; font-weight:700; letter-spacing:0.06em;">
                        FLASHCARD 0{i}
                    </div>
                    <div style="font-size:1.06rem; font-weight:700; color:#F8FAFC; margin-top:0.3rem;">
                        {html.escape(q_item['question'])}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            with st.expander(f"👁️ Reveal Answer & Transcript Context (Card {i})"):
                st.success(f"**Answer:** {q_item['answer']}")
                st.info(f"**Why / Context:** {q_item['explanation']}")

    # ------------------------------------------------------------------
    # TAB 5: Transcript Explorer
    # ------------------------------------------------------------------
    with tab_transcript:
        st.markdown("#### 📜 Interactive Transcript Explorer & Keyword Highlighter")
        t_col1, t_col2 = st.columns([2.2, 1.0])
        with t_col1:
            search_term = st.text_input(
                "🔍 Search & Highlight in Transcript",
                placeholder="Type any keyword or phrase (e.g. model, data, learning)...",
                key=f"search_{vid_id}",
            )
        with t_col2:
            st.download_button(
                "⬇️ Download Transcript (.txt)",
                data=res["transcript"],
                file_name=f"{vid_id}_transcript.txt",
                mime="text/plain",
                width="stretch",
            )

        raw_t = res["transcript"]
        safe_t = html.escape(raw_t)
        if search_term.strip():
            pattern = re.compile(re.escape(html.escape(search_term.strip())), re.IGNORECASE)
            matches = len(pattern.findall(safe_t))
            highlighted = pattern.sub(lambda m: f'<span class="highlight-mark">{m.group(0)}</span>', safe_t)
            st.caption(f"Found **{matches}** matching occurrence(s) for `{search_term.strip()}`.")
        else:
            highlighted = safe_t

        st.markdown(f'<div class="transcript-box">{highlighted}</div>', unsafe_allow_html=True)

    # ------------------------------------------------------------------
    # TAB 6: Compare, Export & Architecture Inspector
    # ------------------------------------------------------------------
    with tab_arch:
        st.markdown("#### 📥 Export Executive Reports")
        ex1, ex2, ex3 = st.columns(3)
        with ex1:
            st.download_button(
                "📄 Download Markdown Brief (.md)",
                data=build_markdown_report(res),
                file_name=f"tubemind_{vid_id}.md",
                mime="text/markdown",
                width="stretch",
            )
        with ex2:
            st.download_button(
                "🌐 Download HTML Report (.html)",
                data=build_html_report(res),
                file_name=f"tubemind_{vid_id}.html",
                mime="text/html",
                width="stretch",
            )
        with ex3:
            st.download_button(
                "🧾 Download Structured JSON (.json)",
                data=json.dumps(res, indent=2),
                file_name=f"tubemind_{vid_id}.json",
                mime="application/json",
                width="stretch",
            )

        st.divider()
        st.markdown("#### ⚖️ Side-by-Side Video Comparison")
        history_items = st.session_state["history"]
        if len(history_items) < 2:
            st.info("Analyze at least **2 videos** in this session to unlock the interactive side-by-side radar & metric comparison.")
        else:
            labels = [f"{i+1}. {h['metadata']['title'][:42]} ({h['analysis_mode']})" for i, h in enumerate(history_items)]
            cmp_c1, cmp_c2 = st.columns(2)
            with cmp_c1:
                idx_a = st.selectbox("Video A", range(len(labels)), format_func=lambda i: labels[i], index=0)
            with cmp_c2:
                idx_b = st.selectbox("Video B", range(len(labels)), format_func=lambda i: labels[i], index=len(labels) - 1)

            item_a, item_b = history_items[idx_a], history_items[idx_b]
            st.plotly_chart(make_comparison_radar(item_a, item_b), width="stretch")

            m_c1, m_c2 = st.columns(2)
            for col, item in [(m_c1, item_a), (m_c2, item_b)]:
                with col:
                    sc = item["analysis"]["quality_scores"]["overall_value"]
                    st.markdown(
                        f"""
                        <div class="glass-card">
                            <div style="font-weight:700; color:#F8FAFC;">{html.escape(item['metadata']['title'])}</div>
                            <div style="color:#94A3B8; font-size:0.85rem; margin:0.25rem 0;">
                                Score: <strong>{sc}/100</strong> • {html.escape(item['analysis']['difficulty_level'])} • {item['stats']['word_count']:,} words
                            </div>
                            <div style="color:#CBD5E1; font-size:0.88rem;">{html.escape(item['analysis']['topic'])}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        st.divider()
        st.markdown("#### 🏗️ Interview Mode: System Architecture & Live FastAPI Payload")
        st.markdown(
            """
            <div class="glass-card">
                <div style="font-family: 'JetBrains Mono', monospace; font-size: 0.86rem; color: #C7D2FE; line-height: 1.7;">
                    <strong>[Streamlit Interactive Studio]</strong> (UI, Plotly, Chat, State)<br/>
                    &nbsp;&nbsp;&nbsp;↳ <em>HTTP POST /analyzer/deep | /metadata | /chat | /analyzer</em><br/>
                    <strong>[FastAPI REST Backend]</strong> (Pydantic v2 Validation, CORS, Async Handlers)<br/>
                    &nbsp;&nbsp;&nbsp;↳ <em>YoutubeLoader + YouTube oEmbed + NLP Keyword Stats</em><br/>
                    <strong>[LangChain Pipeline]</strong> (ChatPromptTemplate | llm.with_structured_output)<br/>
                    &nbsp;&nbsp;&nbsp;↳ <em>OpenAI GPT-4o-mini Structured Schema Output</em>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.expander("🔍 Inspect Live Raw FastAPI JSON Response"):
            payload_preview = {k: v for k, v in res.items() if k != "transcript"}
            payload_preview["transcript_preview"] = res["transcript"][:350] + "..."
            st.json(payload_preview)
