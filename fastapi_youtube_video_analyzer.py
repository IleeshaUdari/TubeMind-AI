import os
import re
import time
from collections import Counter
from typing import List, Optional
from urllib.parse import parse_qs, urlparse

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_community.document_loaders import YoutubeLoader
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

# Load environment variables (.env)
load_dotenv()

MODEL_NAME = "gpt-4o-mini"

STOPWORDS = {
    "the", "and", "that", "have", "for", "not", "with", "you", "this", "but",
    "his", "from", "they", "say", "her", "she", "will", "one", "all", "would",
    "there", "their", "what", "out", "about", "who", "get", "which", "when",
    "make", "can", "like", "time", "just", "him", "know", "take", "people",
    "into", "year", "your", "good", "some", "could", "them", "see", "other",
    "than", "then", "now", "look", "only", "come", "its", "over", "think",
    "also", "back", "after", "use", "two", "how", "our", "work", "first",
    "well", "way", "even", "new", "want", "because", "any", "these", "give",
    "day", "most", "are", "was", "were", "been", "being", "has", "had",
    "did", "does", "doing", "very", "more", "here", "really", "actually",
    "going", "thing", "things", "something", "much", "many", "such", "where",
    "why", "should", "need", "right", "still", "through", "those", "every",
    "don", "didn", "doesn", "isn", "aren", "wasn", "weren", "won", "can",
    "couldn", "shouldn", "wouldn", "youre", "thats", "ive", "im", "lets",
    "gonna", "wanna", "kind", "sort", "lot", "bit", "pretty", "able",
}


# ---------------------------------------------------------------------------
# Pydantic Schemas
# ---------------------------------------------------------------------------
class AnalysisRequest(BaseModel):
    url: str


class AnalysisResponse(BaseModel):
    topic: str = Field(description="Main Topic Covered in the video transcript")
    insights: List[str] = Field(description="3 positive insights from the video transcript")
    summary: str = Field(description="Summary of the video")
    audience: str = Field(description="Audience this video is recommended for")


class DeepAnalysisRequest(BaseModel):
    url: str
    analysis_mode: str = Field(
        default="Executive Brief",
        description="Focus style: Executive Brief, Deep Technical Breakdown, Study & Interview Prep, or Creator Audit",
    )
    target_language: str = Field(
        default="English",
        description="Output language for the generated analysis",
    )


class ChapterOutline(BaseModel):
    title: str = Field(description="Concise section or theme title")
    summary: str = Field(description="1-2 sentence summary of what this part covers")


class QuizQuestion(BaseModel):
    question: str = Field(description="Thoughtful comprehension or interview question based on the video")
    answer: str = Field(description="Clear, concise answer grounded in the transcript")
    explanation: str = Field(description="Brief context from the video supporting the answer")


class QualityScores(BaseModel):
    clarity: int = Field(ge=0, le=100, description="How clear and structured the explanation is (0-100)")
    depth: int = Field(ge=0, le=100, description="Technical or conceptual depth of the content (0-100)")
    actionability: int = Field(ge=0, le=100, description="How practical and actionable the insights are (0-100)")
    engagement: int = Field(ge=0, le=100, description="Storytelling, pacing, and viewer engagement quality (0-100)")
    overall_value: int = Field(ge=0, le=100, description="Overall educational/viewer value score (0-100)")


class DeepAnalysisStructured(BaseModel):
    topic: str = Field(description="Main topic covered in the video transcript")
    insights: List[str] = Field(description="4 distinct, high-value positive insights from the transcript")
    summary: str = Field(description="Well-structured 3-4 sentence executive summary of the video")
    audience: str = Field(description="Ideal target audience and why they will benefit")
    key_takeaways: List[str] = Field(description="4-5 concrete, actionable takeaways")
    key_concepts: List[str] = Field(description="6-8 short topic tags or core concepts mentioned")
    chapters: List[ChapterOutline] = Field(description="3-5 logical thematic sections covered in the video")
    quiz_questions: List[QuizQuestion] = Field(description="3 interactive comprehension/interview prep questions")
    quality_scores: QualityScores = Field(description="Evaluated content quality rubric scores (0-100)")
    tone: str = Field(description="2-3 word tone description, e.g. 'Educational & Practical'")
    difficulty_level: str = Field(description="One of: Beginner, Intermediate, Advanced")
    sentiment_label: str = Field(description="One of: Positive, Informative, Analytical, Inspirational, Critical")


class VideoMetadata(BaseModel):
    video_id: str
    normalized_url: str
    title: str
    author_name: str
    thumbnail_url: str
    embed_url: str


class KeywordStat(BaseModel):
    keyword: str
    count: int


class TranscriptStats(BaseModel):
    word_count: int
    char_count: int
    sentence_count: int
    estimated_reading_minutes: float
    top_keywords: List[KeywordStat]


class DeepAnalysisResponse(BaseModel):
    analysis: DeepAnalysisStructured
    metadata: VideoMetadata
    stats: TranscriptStats
    transcript: str
    model: str
    analysis_mode: str
    target_language: str
    processing_time_ms: int


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class VideoChatRequest(BaseModel):
    transcript: str
    question: str
    topic: str = ""
    history: List[ChatMessage] = Field(default_factory=list)


class VideoChatResponse(BaseModel):
    answer: str
    model: str
    processing_time_ms: int


# ---------------------------------------------------------------------------
# LLM & Prompts
# ---------------------------------------------------------------------------
llm = ChatOpenAI(model=MODEL_NAME, temperature=0.2)

analysis_prompt = ChatPromptTemplate.from_template("""
You are an expert content analyst.

Analyze the following YouTube video transcript.

Provide:
- Main topic covered
- Positive insights from the video
- Summary
- Who would benefit from watching

Transcript:

{transcript}
""")

deep_analysis_prompt = ChatPromptTemplate.from_template("""
You are an expert AI content strategist, educator, and technical analyst.

Analyze the following YouTube video transcript carefully.
Analysis Mode: {analysis_mode}
Target Output Language: {target_language}

Tailor the emphasis of your analysis to the requested Analysis Mode:
- "Executive Brief": focus on high-level strategic clarity, key decisions, and business/career impact.
- "Deep Technical Breakdown": focus on architecture, tools, workflows, nuances, and technical precision.
- "Study & Interview Prep": focus on core concepts, memorable mental models, and sharp comprehension questions.
- "Creator Audit": focus on narrative structure, hooks, audience fit, clarity, and delivery strengths.

Write all generated text fields in {target_language}. Keep scores grounded strictly in the transcript quality.
Do not invent facts not present in the transcript.

Video Title (if available): {video_title}

Transcript:
{transcript}
""")

video_chat_prompt = ChatPromptTemplate.from_template("""
You are TubeMind AI, an intelligent video assistant. Answer the user's question strictly using the provided YouTube video transcript and conversation context.
If the answer is not directly supported by the transcript, clearly say so and point to what the video actually discusses instead.
Be concise, insightful, and well-formatted (use bullet points when helpful).

Video Topic: {topic}

Recent Conversation History:
{history_text}

Video Transcript (excerpt/full):
{transcript}

User Question: {question}
""")


# ---------------------------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------------------------
def extract_youtube_video_id(url: str) -> str:
    """Extract a YouTube video ID from standard, short, embed, or shorts URLs."""
    cleaned = url.strip()
    if not cleaned:
        raise HTTPException(status_code=400, detail="Please enter a YouTube URL.")

    # Direct 11-char ID fallback
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", cleaned):
        return cleaned

    parsed = urlparse(cleaned)
    host = parsed.netloc.lower()
    path = parsed.path

    video_id: Optional[str] = None
    if "youtu.be" in host:
        video_id = path.lstrip("/").split("/")[0]
    elif "youtube.com" in host or "youtube-nocookie.com" in host:
        if path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [None])[0]
        elif path.startswith(("/embed/", "/shorts/", "/live/", "/v/")):
            parts = [p for p in path.split("/") if p]
            if len(parts) >= 2:
                video_id = parts[1]

    if not video_id or not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid YouTube URL. Please provide a valid youtube.com/watch?v=..., youtu.be/..., or /shorts/ link.",
        )
    return video_id


async def fetch_video_metadata(url: str) -> VideoMetadata:
    """Fetch public video title, channel name, and thumbnail via YouTube oEmbed."""
    video_id = extract_youtube_video_id(url)
    normalized_url = f"https://www.youtube.com/watch?v={video_id}"
    thumbnail_url = f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"
    embed_url = f"https://www.youtube.com/embed/{video_id}"
    title = f"YouTube Video ({video_id})"
    author_name = "YouTube Creator"

    oembed_url = f"https://www.youtube.com/oembed?url={normalized_url}&format=json"
    try:
        async with httpx.AsyncClient(timeout=6.0) as client:
            resp = await client.get(oembed_url)
            if resp.status_code == 200:
                data = resp.json()
                title = data.get("title") or title
                author_name = data.get("author_name") or author_name
                thumbnail_url = data.get("thumbnail_url") or thumbnail_url
    except Exception:
        pass

    return VideoMetadata(
        video_id=video_id,
        normalized_url=normalized_url,
        title=title,
        author_name=author_name,
        thumbnail_url=thumbnail_url,
        embed_url=embed_url,
    )


def compute_transcript_stats(transcript: str) -> TranscriptStats:
    """Compute word count, reading time, and top non-stopword keywords."""
    words = re.findall(r"[A-Za-z0-9']+", transcript.lower())
    word_count = len(words)
    char_count = len(transcript)
    sentences = [s for s in re.split(r"[.!?]+", transcript) if s.strip()]
    sentence_count = max(len(sentences), 1)
    estimated_reading_minutes = round(max(word_count / 200.0, 0.2), 1)

    filtered = [
        w.strip("'") for w in words
        if len(w.strip("'")) >= 4 and w.strip("'") not in STOPWORDS and not w.isdigit()
    ]
    top_counts = Counter(filtered).most_common(12)
    top_keywords = [KeywordStat(keyword=k, count=v) for k, v in top_counts]

    return TranscriptStats(
        word_count=word_count,
        char_count=char_count,
        sentence_count=sentence_count,
        estimated_reading_minutes=estimated_reading_minutes,
        top_keywords=top_keywords,
    )


async def get_transcript(url: str) -> str:
    try:
        video_id = extract_youtube_video_id(url)
        normalized_url = f"https://www.youtube.com/watch?v={video_id}"
        loader = YoutubeLoader.from_youtube_url(normalized_url, add_video_info=False)
        docs = loader.load()
        if not docs:
            raise HTTPException(status_code=400, detail="No transcription found for this video.")
        transcript_text = " ".join([doc.page_content for doc in docs]).strip()
        if not transcript_text:
            raise HTTPException(status_code=400, detail="Video transcript was empty.")
        return transcript_text
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not load transcript: {str(e)}")


async def analyze_video(url: str) -> AnalysisResponse:
    transcript = await get_transcript(url)
    # Keep prompt within reasonable context budget for very long videos
    bounded_transcript = transcript[:60000]
    analysis_chain = analysis_prompt | llm.with_structured_output(AnalysisResponse)
    result = await analysis_chain.ainvoke({"transcript": bounded_transcript})
    return result


async def analyze_video_deep(request: DeepAnalysisRequest) -> DeepAnalysisResponse:
    start = time.perf_counter()
    metadata = await fetch_video_metadata(request.url)
    transcript = await get_transcript(metadata.normalized_url)
    stats = compute_transcript_stats(transcript)

    bounded_transcript = transcript[:60000]
    deep_chain = deep_analysis_prompt | llm.with_structured_output(DeepAnalysisStructured)
    analysis = await deep_chain.ainvoke(
        {
            "analysis_mode": request.analysis_mode,
            "target_language": request.target_language,
            "video_title": metadata.title,
            "transcript": bounded_transcript,
        }
    )

    elapsed_ms = int((time.perf_counter() - start) * 1000)
    return DeepAnalysisResponse(
        analysis=analysis,
        metadata=metadata,
        stats=stats,
        transcript=transcript,
        model=MODEL_NAME,
        analysis_mode=request.analysis_mode,
        target_language=request.target_language,
        processing_time_ms=elapsed_ms,
    )


# ---------------------------------------------------------------------------
# FastAPI App & Routes
# ---------------------------------------------------------------------------
app = FastAPI(
    title="TubeMind AI — YouTube Video Analyzer API",
    description="FastAPI + LangChain + OpenAI backend for structured YouTube video intelligence and grounded Q&A.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {"message": "YouTube Video Analyzer API is running. Go to /docs to test the API."}


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "tubemind-youtube-analyzer",
        "model": MODEL_NAME,
        "api_key_configured": bool(os.getenv("OPENAI_API_KEY")),
    }


@app.post("/metadata", response_model=VideoMetadata)
async def get_metadata(request: AnalysisRequest):
    return await fetch_video_metadata(request.url)


@app.post("/analyzer", response_model=AnalysisResponse)
@app.post("/amalyzer", response_model=AnalysisResponse)
async def analyze(request: AnalysisRequest):
    return await analyze_video(request.url)


@app.post("/analyzer/deep", response_model=DeepAnalysisResponse)
async def analyze_deep(request: DeepAnalysisRequest):
    return await analyze_video_deep(request)


@app.post("/chat", response_model=VideoChatResponse)
async def chat_with_video(request: VideoChatRequest):
    if not request.transcript.strip():
        raise HTTPException(status_code=400, detail="Transcript is required for video Q&A.")
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Please provide a question.")

    start = time.perf_counter()
    recent_history = request.history[-6:]
    history_text = (
        "\n".join([f"{m.role.upper()}: {m.content}" for m in recent_history])
        if recent_history
        else "No prior messages."
    )

    chat_chain = video_chat_prompt | llm
    ai_msg = await chat_chain.ainvoke(
        {
            "topic": request.topic or "YouTube Video",
            "history_text": history_text,
            "transcript": request.transcript[:55000],
            "question": request.question,
        }
    )
    elapsed_ms = int((time.perf_counter() - start) * 1000)
    return VideoChatResponse(
        answer=str(ai_msg.content),
        model=MODEL_NAME,
        processing_time_ms=elapsed_ms,
    )
