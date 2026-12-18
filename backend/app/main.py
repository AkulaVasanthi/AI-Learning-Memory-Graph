from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import bcrypt
from pypdf import PdfReader
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr

from jose import jwt
from datetime import datetime, timedelta, timezone
import sqlite3
from pathlib import Path
import re
import ollama
import chromadb
from transcription.transcriber import WhisperTranscriber
from transcription.chunk_processor import AudioChunkProcessor
from integrations.zoom.zoom_db import (
    init_zoom_tables,
    save_zoom_meeting,
    get_zoom_meeting
)
from integrations.zoom.zoom_processor import ZoomProcessor
from integrations.zoom.zoom_notes import ZoomMeetingNotes

from integrations.google_meet.google_meet_processor import GoogleMeetProcessor

from integrations.google_meet.google_meet_db import (
    init_google_meet_tables,
    save_google_meet_meeting,
    get_google_meet_meeting
)

from integrations.google_meet.google_meet_notes import (
    GoogleMeetMeetingNotes
)

from live_notes.live_notes_db import init_live_notes_tables
from live_notes.live_notes_api import router as live_notes_router

from knowledge_graph.knowledge_graph_api import router as knowledge_graph_router

#from ai_assistant.ai_assistant_api import router as ai_assistant_router

#from auth import get_current_user

from visual_learning.visual_learning_db import (
    create_visual_learning_tables
)

from quiz_flashcards.quiz_flashcards_db import (
    create_quiz_flashcard_tables
)



app = FastAPI(title="AI Learning Memory Graph API")

app.include_router(live_notes_router)

app.include_router(knowledge_graph_router)

#app.include_router(ai_assistant_router)

# --------------------------------------------------
# CORS
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# --------------------------------------------------
# Paths
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DB = BASE_DIR / "users.db"
UPLOAD_DIR = BASE_DIR / "uploads"

# ==================================================
# VECTOR DATABASE
# ==================================================

CHROMA_DIR = BASE_DIR / "chroma_db"
CHROMA_DIR.mkdir(exist_ok=True)

chroma_client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

document_collection = chroma_client.get_or_create_collection(
    name="document_chunks"
)

UPLOAD_DIR.mkdir(exist_ok=True)
whisper_transcriber = WhisperTranscriber()

audio_chunk_processor = AudioChunkProcessor(
    whisper_transcriber
)

zoom_processor = ZoomProcessor(audio_chunk_processor)
zoom_notes = ZoomMeetingNotes()

google_meet_processor = GoogleMeetProcessor(
    audio_chunk_processor
)
google_meet_notes = GoogleMeetMeetingNotes()



# --------------------------------------------------
# Password helpers
# --------------------------------------------------

def hash_password(password: str) -> str:
    password_bytes = password.encode("utf-8")

    if len(password_bytes) > 72:
        raise ValueError(
            "Password must be 72 bytes or fewer."
        )

    return bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt()
    ).decode("utf-8")


def verify_password(
    password: str,
    hashed_password: str
) -> bool:

    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )


# --------------------------------------------------
# JWT
# --------------------------------------------------

SECRET = "college-demo-change-me"


def token(uid):
    return jwt.encode(
        {
            "sub": str(uid),
            "exp": datetime.now(timezone.utc)
            + timedelta(hours=8)
        },
        SECRET,
        algorithm="HS256"
    )


def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


# --------------------------------------------------
# Database initialization
# --------------------------------------------------

@app.on_event("startup")
def init():

    with db() as c:

        # --------------------------------------------------
        # Users
        # --------------------------------------------------

        c.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT,
                email TEXT UNIQUE,
                password TEXT
            )
            """
        )

        # --------------------------------------------------
        # Resources
        # --------------------------------------------------

        c.execute(
            """
            CREATE TABLE IF NOT EXISTS resources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                resource_type TEXT NOT NULL,
                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id)
                    REFERENCES users(id)
            )
            """
        )

        # --------------------------------------------------
        # Phase 3:
        # Add content_text to old databases
        # --------------------------------------------------

        columns = c.execute(
            "PRAGMA table_info(resources)"
        ).fetchall()

        column_names = [
            column["name"]
            for column in columns
        ]

        if "content_text" not in column_names:

            c.execute(
                """
                ALTER TABLE resources
                ADD COLUMN content_text TEXT
                """
            )

        # --------------------------------------------------
        # Activities
        # --------------------------------------------------

        c.execute(
            """
            CREATE TABLE IF NOT EXISTS activities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                activity_type TEXT NOT NULL,
                resource_id INTEGER,
                quiz_score REAL,
                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id)
                    REFERENCES users(id),
                FOREIGN KEY (resource_id)
                    REFERENCES resources(id)
            )
            """
        )

        c.execute(
            """
            CREATE TABLE IF NOT EXISTS transcripts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                language TEXT,
                audio_filename TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
            """
        )

        c.execute(
            """
            CREATE TABLE IF NOT EXISTS transcript_segments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transcript_id INTEGER NOT NULL,
                start_time REAL NOT NULL,
                end_time REAL NOT NULL,
                text TEXT NOT NULL,
                FOREIGN KEY (transcript_id) REFERENCES transcripts(id)
            )
            """
        )

        init_zoom_tables()
        init_google_meet_tables()
        init_live_notes_tables()
        create_visual_learning_tables()
        create_quiz_flashcard_tables()


# --------------------------------------------------
# Pydantic models
# --------------------------------------------------

class Signup(BaseModel):
    name: str
    email: EmailStr
    password: str


class Login(BaseModel):
    email: EmailStr
    password: str


class ResourceCreate(BaseModel):
    title: str
    resource_type: str


class ActivityCreate(BaseModel):
    activity_type: str
    resource_id: int | None = None
    quiz_score: float | None = None

class RAGQuery(BaseModel):
    question: str
    resource_id: int | None = None

class TranscriptCreate(BaseModel):
    title: str
    language: str | None = None
    audio_filename: str | None = None

# --------------------------------------------------
# Authentication
# --------------------------------------------------

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials =
        Depends(security)
):

    token_value = credentials.credentials

    try:

        payload = jwt.decode(
            token_value,
            SECRET,
            algorithms=["HS256"]
        )

        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        return int(user_id)

    except Exception:

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

# ==================================================
# DOCUMENT CHUNKING
# ==================================================

def chunk_document(
    text: str,
    chunk_size: int = 3000,
    overlap: int = 300
) -> list[str]:

    if not text.strip():
        return []

    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    chunks = []

    start = 0
    text_length = len(text)

    while start < text_length:

        end = min(
            start + chunk_size,
            text_length
        )

        # Try to end the chunk at a sentence boundary
        if end < text_length:

            sentence_end = text.rfind(
                ". ",
                start,
                end
            )

            if sentence_end > start + 100:
                end = sentence_end + 1

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        next_start = end - overlap

        if next_start <= start:
            next_start = end

        start = next_start

    return chunks

# ==================================================
# LOCAL EMBEDDINGS
# ==================================================

def create_embedding(text: str) -> list[float]:
    if not text.strip():
        return []

    response = ollama.embed(
        model="nomic-embed-text",
        input=text
    )

    return response["embeddings"][0]


def search_document_chunks(
    query: str,
    user_id: int,
    top_k: int = 5
):
    if not query.strip():
        return []

    query_embedding = create_embedding(query)

    results = document_collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where={"user_id": user_id}
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    matches = []

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):
        matches.append(
            {
                "document": document,
                "metadata": metadata,
                "distance": distance
            }
        )

    return matches

def generate_rag_answer(
    question: str,
    matches: list
) -> str:

    if not matches:
        return "I could not find relevant information in the document."

    context_parts = []

    for match in matches:
        context_parts.append(match["document"])

    context = "\n\n---\n\n".join(context_parts)

    prompt = f"""
You are an AI learning assistant.

Answer the user's question using ONLY the information provided
in the document context below.

If the answer is not available in the context, say:
"I could not find that information in the document."

Do not invent facts.

Document context:
{context}

User question:
{question}

Give a clear and simple answer.
"""

    response = ollama.chat(
        model="llama3.2:3b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]

@app.post("/api/rag/search")
def rag_search(
    data: RAGQuery,
    user_id: int = Depends(get_current_user)
):
    matches = search_document_chunks(
        query=data.question,
        user_id=user_id,
        top_k=5
    )

    if data.resource_id is not None:
        matches = [
            match
            for match in matches
            if match["metadata"].get("resource_id") == data.resource_id
        ]

    answer = generate_rag_answer(
        question=data.question,
        matches=matches
    )

    return {
        "question": data.question,
        "answer": answer,
        "sources": matches
    }

@app.post("/api/transcriptions")
def create_transcription(
    data: TranscriptCreate,
    user_id: int = Depends(get_current_user)
):
    created_at = datetime.now(timezone.utc).isoformat()

    with db() as c:

        cur = c.execute(
            """
            INSERT INTO transcripts (
                user_id,
                title,
                language,
                audio_filename,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                data.title,
                data.language,
                data.audio_filename,
                created_at
            )
        )

        transcript_id = cur.lastrowid

    return {
        "message": "Transcript created successfully.",
        "transcript_id": transcript_id
    }


@app.get("/api/transcriptions")
def get_transcriptions(
    user_id: int = Depends(get_current_user)
):
    with db() as c:

        rows = c.execute(
            """
            SELECT
                id,
                title,
                language,
                audio_filename,
                created_at
            FROM transcripts
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,)
        ).fetchall()

    return {
        "transcriptions": [
            dict(row) for row in rows
        ]
    }


@app.get("/api/transcriptions/{transcript_id}")
def get_transcription(
    transcript_id: int,
    user_id: int = Depends(get_current_user)
):
    with db() as c:

        transcript = c.execute(
            """
            SELECT
                id,
                title,
                language,
                audio_filename,
                created_at
            FROM transcripts
            WHERE id = ?
            AND user_id = ?
            """,
            (
                transcript_id,
                user_id
            )
        ).fetchone()

        if transcript is None:
            raise HTTPException(
                status_code=404,
                detail="Transcript not found."
            )

        segments = c.execute(
            """
            SELECT
                id,
                start_time,
                end_time,
                text
            FROM transcript_segments
            WHERE transcript_id = ?
            ORDER BY start_time
            """,
            (transcript_id,)
        ).fetchall()

    return {
        "transcript": dict(transcript),
        "segments": [
            dict(segment) for segment in segments
        ]
    }


def save_transcript(
    user_id: int,
    title: str,
    language: str,
    audio_filename: str,
    segments: list
):
    created_at = datetime.now(timezone.utc).isoformat()

    with db() as c:

        cur = c.execute(
            """
            INSERT INTO transcripts (
                user_id,
                title,
                language,
                audio_filename,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                title,
                language,
                audio_filename,
                created_at
            )
        )

        transcript_id = cur.lastrowid

        for segment in segments:

            c.execute(
                """
                INSERT INTO transcript_segments (
                    transcript_id,
                    start_time,
                    end_time,
                    text
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    transcript_id,
                    segment["start"],
                    segment["end"],
                    segment["text"]
                )
            )

    return transcript_id

@app.post("/api/transcriptions/{transcript_id}/summary")
def summarize_transcription(
    transcript_id: int,
    user_id: int = Depends(get_current_user)
):
    # Get transcript belonging to the logged-in user
    with db() as c:

        transcript = c.execute(
            """
            SELECT
                id,
                title,
                language
            FROM transcripts
            WHERE id = ?
            AND user_id = ?
            """,
            (
                transcript_id,
                user_id
            )
        ).fetchone()

        if transcript is None:
            raise HTTPException(
                status_code=404,
                detail="Transcript not found."
            )

        segments = c.execute(
            """
            SELECT
                start_time,
                end_time,
                text
            FROM transcript_segments
            WHERE transcript_id = ?
            ORDER BY start_time
            """,
            (transcript_id,)
        ).fetchall()

    if not segments:
        raise HTTPException(
            status_code=400,
            detail="Transcript contains no text."
        )

    # Combine transcript segments
    transcript_text = "\n".join(
        [
            f"[{segment['start_time']:.2f}s - {segment['end_time']:.2f}s] "
            f"{segment['text']}"
            for segment in segments
        ]
    )

    prompt = f"""
You are an AI learning assistant.

Summarize the following lecture or meeting transcript.

Give the answer in this format:

Summary:
Write a short and simple summary.

Key Points:
- Point 1
- Point 2
- Point 3
- Point 4
- Point 5

Important:
- Use only information from the transcript.
- Do not invent information.
- Keep the explanation simple and useful for a student.

Transcript:
{transcript_text}
"""

    try:
        response = ollama.chat(
            model="llama3.2:3b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        summary = response["message"]["content"]

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI summarization failed: {str(e)}"
        )

    return {
        "transcript_id": transcript_id,
        "title": transcript["title"],
        "summary": summary
    }

@app.post("/api/transcriptions/process-audio")
async def process_complete_audio(
    file: UploadFile = File(...),
    user_id: int = Depends(get_current_user)
):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Audio filename is required."
        )

    allowed_extensions = {
        ".mp3",
        ".wav",
        ".m4a",
        ".mpeg",
        ".mp4",
        ".webm",
        ".ogg"
    }

    extension = Path(
        file.filename
    ).suffix.lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Unsupported audio format."
        )

    safe_filename = Path(
        file.filename
    ).name

    audio_path = UPLOAD_DIR / safe_filename

    with open(
        audio_path,
        "wb"
    ) as buffer:

        buffer.write(
            await file.read()
        )

    chunks_dir = (
        UPLOAD_DIR
        / "transcription_chunks"
        / Path(safe_filename).stem
    )

    try:

        result = audio_chunk_processor.process_audio(
            audio_path=str(audio_path),
            output_dir=str(chunks_dir),
            chunk_duration_seconds=30
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Audio processing failed: {str(e)}"
        )

    transcript_id = save_transcript(
        user_id=user_id,
        title=safe_filename,
        language=result["language"],
        audio_filename=safe_filename,
        segments=result["segments"]
    )

    return {
        "message": "Complete audio processed successfully.",
        "transcript_id": transcript_id,
        "filename": safe_filename,
        "language": result["language"],
        "chunk_count": result["chunk_count"],
        "segment_count": len(
            result["segments"]
        ),
        "segments": result["segments"]
    }

# ==================================================
# AI PROVIDER LAYER
# ==================================================

class AIProvider:

    def summarize(self, text: str) -> str:
        raise NotImplementedError


# --------------------------------------------------
# Development AI provider
# --------------------------------------------------
#
# This is intentionally NOT presented as a real LLM.
#
# It allows us to build and test the complete AI
# architecture without requiring an API key.
#
# Later we can replace this class with:
#
# OpenAIProvider
# GeminiProvider
# LocalAIProvider
#
# without changing the Documents API.
# --------------------------------------------------

class DevelopmentAIProvider(AIProvider):

    def summarize(self, text: str) -> str:

        if not text.strip():
            return "No document content is available."

        cleaned = re.sub(
            r"\s+",
            " ",
            text
        ).strip()

        # --------------------------------------------------
        # Extract likely section headings
        # --------------------------------------------------

        section_names = [
            "CAREER OBJECTIVE",
            "EDUCATION",
            "TECHNICAL SKILLS",
            "EXPERIENCE",
            "PROJECTS",
            "CERTIFICATIONS",
            "ACHIEVEMENTS",
            "INTERNSHIPS",
            "PUBLICATIONS",
            "LANGUAGES"
        ]

        found_sections = []

        upper_text = text.upper()

        for section in section_names:

            if section in upper_text:
                found_sections.append(section)

        # --------------------------------------------------
        # Create a short overview from the beginning
        # --------------------------------------------------

        sentences = re.split(
            r"(?<=[.!?])\s+",
            cleaned
        )

        useful_sentences = []

        for sentence in sentences:

            sentence = sentence.strip()

            if len(sentence) >= 30:
                useful_sentences.append(sentence)

            if len(useful_sentences) >= 4:
                break

        overview = " ".join(
            useful_sentences
        )

        if not overview:

            overview = cleaned[:500]

        # --------------------------------------------------
        # Identify technical keywords
        # --------------------------------------------------

        technologies = [
            "Python",
            "Java",
            "JavaScript",
            "C",
            "C++",
            "SQL",
            "HTML",
            "CSS",
            "React",
            "FastAPI",
            "Django",
            "Flask",
            "Node.js",
            "Machine Learning",
            "Artificial Intelligence",
            "DBMS",
            "Git",
            "GitHub",
            "Docker",
            "AWS"
        ]

        found_technologies = []

        for technology in technologies:

            if technology.lower() in cleaned.lower():

                found_technologies.append(
                    technology
                )

        # --------------------------------------------------
        # Build structured summary
        # --------------------------------------------------

        summary_parts = []

        summary_parts.append(
            "## Document Overview\n\n"
            + overview
        )

        if found_sections:

            summary_parts.append(
                "## Detected Sections\n\n"
                + ", ".join(found_sections)
            )

        if found_technologies:

            summary_parts.append(
                "## Technical Topics\n\n"
                + ", ".join(found_technologies)
            )

        summary_parts.append(
            "## Document Statistics\n\n"
            f"Approximately {len(text)} characters "
            "of extracted text were processed."
        )

        summary_parts.append(
            "## Development AI Note\n\n"
            "This summary was generated by the "
            "development AI provider. A real LLM provider "
            "can be connected later without changing "
            "the document API."
        )

        return "\n\n".join(
            summary_parts
        )

# --------------------------------------------------
# Local Ollama AI Provider
# --------------------------------------------------

class OllamaAIProvider(AIProvider):

    def summarize(self, text: str) -> str:

        if not text.strip():
            return "No document content is available."

        # Limit the text sent to the local model for now.
        # We will add proper document chunking in the next Phase 4 step.
        chunks = chunk_document(text)

        if not chunks:
            return "No document content is available."

        # For now, summarize the first few chunks.
        # Full multi-chunk RAG will be added in the next steps.

        chunks_to_process = chunks[:4]

        document_text = "\n\n--- DOCUMENT CHUNK ---\n\n".join(
            chunks_to_process
        )

        prompt = f"""
You are an AI learning assistant.

Summarize the following document clearly and accurately.

Use this structure:

## Document Overview
Give a short explanation of what the document is about.

## Key Points
List the most important points.

## Important Information
Mention important names, dates, technologies, concepts, or other useful details.

## Simple Explanation
Explain the document in simple language suitable for a student.

Document:

{document_text}
"""

        response = ollama.chat(
            model="llama3.2:3b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response["message"]["content"]


# --------------------------------------------------
# Select active AI provider
# --------------------------------------------------

#ai_provider = DevelopmentAIProvider()

ai_provider = OllamaAIProvider()


# ==================================================
# BASIC ROUTES
# ==================================================

@app.get("/")
def root():

    return {
        "project": "AI Learning Memory Graph",
        "status": "running"
    }


@app.get("/api/health")
def health():

    return {
        "status": "healthy"
    }


# ==================================================
# AUTHENTICATION
# ==================================================

@app.post("/api/auth/signup")
def signup(x: Signup):

    if len(x.password) < 6:

        raise HTTPException(
            status_code=400,
            detail="Password must be at least 6 characters"
        )

    try:

        with db() as c:

            cur = c.execute(
                """
                INSERT INTO users(
                    name,
                    email,
                    password
                )
                VALUES (?, ?, ?)
                """,
                (
                    x.name.strip(),
                    x.email.lower(),
                    hash_password(x.password)
                )
            )

            uid = cur.lastrowid

    except sqlite3.IntegrityError:

        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    return {
        "token": token(uid),
        "user": {
            "id": uid,
            "name": x.name,
            "email": x.email.lower()
        }
    }


@app.post("/api/auth/login")
def login(x: Login):

    with db() as c:

        u = c.execute(
            """
            SELECT *
            FROM users
            WHERE email = ?
            """,
            (x.email.lower(),)
        ).fetchone()

    if not u or not verify_password(
        x.password,
        u["password"]
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return {
        "token": token(u["id"]),
        "user": {
            "id": u["id"],
            "name": u["name"],
            "email": u["email"]
        }
    }


# ==================================================
# DASHBOARD
# ==================================================

@app.get("/api/dashboard")
def dashboard(
    user_id: int = Depends(get_current_user)
):

    with db() as c:

        total_resources = c.execute(
            """
            SELECT COUNT(*)
            FROM resources
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()[0]

        lectures_watched = c.execute(
            """
            SELECT COUNT(*)
            FROM activities
            WHERE user_id = ?
            AND activity_type = 'lecture'
            """,
            (user_id,)
        ).fetchone()[0]

        average_quiz_score = c.execute(
            """
            SELECT AVG(percentage)
            FROM quiz_attempts
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()[0]

        activity_dates = c.execute(
            """
            SELECT DISTINCT DATE(created_at)
                AS activity_date
            FROM activities
            WHERE user_id = ?
            ORDER BY activity_date DESC
            """,
            (user_id,)
        ).fetchall()

    if average_quiz_score is None:

        average_quiz_score = 0

    else:

        average_quiz_score = round(
            average_quiz_score,
            2
        )

    study_streak = 0

    if activity_dates:

        from datetime import date, timedelta

        dates = [
            date.fromisoformat(
                row["activity_date"]
            )
            for row in activity_dates
        ]

        today = date.today()

        if dates[0] == today:

            study_streak = 1

            expected_date = (
                today - timedelta(days=1)
            )

            for activity_date in dates[1:]:

                if activity_date == expected_date:

                    study_streak += 1

                    expected_date -= (
                        timedelta(days=1)
                    )

                else:

                    break

    return {
        "user_id": user_id,
        "total_resources": total_resources,
        "lectures_watched": lectures_watched,
        "average_quiz_score": average_quiz_score,
        "study_streak": study_streak
    }


# ==================================================
# RESOURCES
# ==================================================

@app.get("/api/resources")
def get_resources(
    user_id: int = Depends(get_current_user)
):

    with db() as c:

        rows = c.execute(
            """
            SELECT
                id,
                title,
                resource_type
            FROM resources
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,)
        ).fetchall()

    return {
        "resources": [
            {
                "id": row["id"],
                "title": row["title"],
                "resource_type": row["resource_type"]
            }
            for row in rows
        ]
    }


@app.get("/api/resources/{resource_id}")
def get_resource(
    resource_id: int,
    user_id: int = Depends(get_current_user)
):

    with db() as c:

        resource = c.execute(
            """
            SELECT
                id,
                title,
                resource_type,
                content_text,
                created_at
            FROM resources
            WHERE id = ?
            AND user_id = ?
            """,
            (
                resource_id,
                user_id
            )
        ).fetchone()

    if not resource:

        raise HTTPException(
            status_code=404,
            detail="Resource not found."
        )

    return {
        "resource": {
            "id": resource["id"],
            "title": resource["title"],
            "resource_type":
                resource["resource_type"],
            "content_text":
                resource["content_text"] or "",
            "created_at":
                resource["created_at"]
        }
    }


# ==================================================
# AI SUMMARY
# ==================================================

@app.post("/api/resources/{resource_id}/summary")
def generate_resource_summary(
    resource_id: int,
    user_id: int = Depends(get_current_user)
):

    # --------------------------------------------------
    # Retrieve the resource belonging to this user
    # --------------------------------------------------

    with db() as c:

        resource = c.execute(
            """
            SELECT
                id,
                title,
                resource_type,
                content_text
            FROM resources
            WHERE id = ?
            AND user_id = ?
            """,
            (
                resource_id,
                user_id
            )
        ).fetchone()

    if not resource:

        raise HTTPException(
            status_code=404,
            detail="Resource not found."
        )

    content = resource["content_text"] or ""

    if not content.strip():

        raise HTTPException(
            status_code=400,
            detail=(
                "This resource does not contain "
                "extracted text. Upload the document "
                "again before generating a summary."
            )
        )

    # --------------------------------------------------
    # Send document to active AI provider
    # --------------------------------------------------

    try:

        summary = ai_provider.summarize(
            content
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"AI summary generation failed: {str(e)}"
        )

    return {
        "resource_id": resource["id"],
        "title": resource["title"],
        "summary": summary,
        "provider": "ollama"
    }


# ==================================================
# CREATE RESOURCE
# ==================================================

@app.post("/api/resources")
def create_resource(
    resource: ResourceCreate,
    user_id: int = Depends(get_current_user)
):

    with db() as c:

        cur = c.execute(
            """
            INSERT INTO resources (
                user_id,
                title,
                resource_type
            )
            VALUES (?, ?, ?)
            """,
            (
                user_id,
                resource.title.strip(),
                resource.resource_type.strip()
            )
        )

        resource_id = cur.lastrowid

    return {
        "message": "Resource created successfully.",
        "resource": {
            "id": resource_id,
            "user_id": user_id,
            "title": resource.title.strip(),
            "resource_type":
                resource.resource_type.strip()
        }
    }


# ==================================================
# ACTIVITIES
# ==================================================

@app.post("/api/activities")
def create_activity(
    activity: ActivityCreate,
    user_id: int = Depends(get_current_user)
):

    if not activity.activity_type.strip():

        raise HTTPException(
            status_code=400,
            detail="Activity type is required."
        )

    with db() as c:

        if activity.resource_id is not None:

            resource = c.execute(
                """
                SELECT id
                FROM resources
                WHERE id = ?
                AND user_id = ?
                """,
                (
                    activity.resource_id,
                    user_id
                )
            ).fetchone()

            if not resource:

                raise HTTPException(
                    status_code=404,
                    detail=(
                        "Resource not found "
                        "for this user."
                    )
                )

        if activity.quiz_score is not None:

            if (
                activity.quiz_score < 0
                or activity.quiz_score > 100
            ):

                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Quiz score must be "
                        "between 0 and 100."
                    )
                )

        cur = c.execute(
            """
            INSERT INTO activities (
                user_id,
                activity_type,
                resource_id,
                quiz_score
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                activity.activity_type.strip(),
                activity.resource_id,
                activity.quiz_score
            )
        )

        activity_id = cur.lastrowid

    return {
        "message": "Activity recorded successfully.",
        "activity": {
            "id": activity_id,
            "user_id": user_id,
            "activity_type":
                activity.activity_type.strip(),
            "resource_id":
                activity.resource_id,
            "quiz_score":
                activity.quiz_score
        }
    }



# ==================================================
# PDF UPLOAD
# ==================================================

@app.post("/api/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    user_id: int = Depends(get_current_user)
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="No file selected."
        )

    if not file.filename.lower().endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail=(
                "Only PDF files are currently "
                "supported."
            )
        )

    safe_filename = Path(
        file.filename
    ).name

    file_path = UPLOAD_DIR / safe_filename

    try:

        # --------------------------------------------------
        # Read uploaded file
        # --------------------------------------------------

        contents = await file.read()

        # --------------------------------------------------
        # Save physical PDF
        # --------------------------------------------------

        with open(
            file_path,
            "wb"
        ) as f:

            f.write(contents)

        # --------------------------------------------------
        # Extract text
        # --------------------------------------------------

        reader = PdfReader(
            str(file_path)
        )

        text_parts = []

        for page in reader.pages:

            text_parts.append(
                page.extract_text() or ""
            )

        extracted_text = "\n".join(
            text_parts
        ).strip()

        # --------------------------------------------------
        # Validate extracted text
        # --------------------------------------------------

        if not extracted_text:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Could not extract text "
                    "from this PDF."
                )
            )

        # --------------------------------------------------
        # Save resource + extracted text
        # --------------------------------------------------

        with db() as c:

            cur = c.execute(
                """
                INSERT INTO resources (
                    user_id,
                    title,
                    resource_type,
                    content_text
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    user_id,
                    safe_filename,
                    "document",
                    extracted_text
                )
            )

            resource_id = cur.lastrowid





        # --------------------------------------------------
        # Create document chunks
        # --------------------------------------------------

        chunks = chunk_document(extracted_text)

        # --------------------------------------------------
        # Create embeddings for each chunk
        # --------------------------------------------------

        embeddings = []

        for chunk in chunks:

            embedding = create_embedding(chunk)

            embeddings.append(embedding)

        # --------------------------------------------------
        # Store chunks + embeddings in ChromaDB
        # --------------------------------------------------

        if chunks:

            document_collection.add(
                ids=[
                    f"resource_{resource_id}_chunk_{i}"
                    for i in range(len(chunks))
                ],
                documents=chunks,
                embeddings=embeddings,
                metadatas=[
                    {
                        "resource_id": resource_id,
                        "user_id": user_id,
                        "chunk_index": i,
                        "title": safe_filename
                    }
                    for i in range(len(chunks))
                ]
            )

            

        return {
            "message":
                "Document uploaded successfully.",
            "filename":
                safe_filename,
            "resource_id":
                resource_id,
            "pages":
                len(text_parts),
            "characters":
                len(extracted_text),
            "text_preview":
                extracted_text[:1000]
        }

    except HTTPException:

        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=(
                "Document processing failed: "
                f"{str(e)}"
            )
        )

def process_audio_transcription(
    audio_path: str,
    user_id: int,
    audio_filename: str
):
    # Run Whisper
    result = whisper_transcriber.transcribe(
        audio_path
    )

    # Save transcript and segments
    transcript_id = save_transcript(
        user_id=user_id,
        title=audio_filename,
        language=result["language"],
        audio_filename=audio_filename,
        segments=result["segments"]
    )

    return {
        "transcript_id": transcript_id,
        "filename": audio_filename,
        "language": result["language"],
        "language_probability": result["language_probability"],
        "segments": result["segments"]
    }


@app.post("/api/transcriptions/upload")
async def upload_transcription(
    file: UploadFile = File(...),
    user_id: int = Depends(get_current_user)
):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No audio file selected."
        )

    allowed_extensions = {
        ".mp3",
        ".wav",
        ".m4a",
        ".mpeg",
        ".mp4",
        ".webm",
        ".ogg"
    }

    extension = Path(file.filename).suffix.lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported audio format. "
                "Supported formats: MP3, WAV, M4A, MPEG, "
                "MP4, WEBM and OGG."
            )
        )

    safe_filename = Path(
        file.filename
    ).name

    file_path = UPLOAD_DIR / safe_filename

    try:

        # --------------------------------------------------
        # Read uploaded audio
        # --------------------------------------------------

        contents = await file.read()

        # --------------------------------------------------
        # Save physical audio file
        # --------------------------------------------------

        with open(
            file_path,
            "wb"
        ) as f:

            f.write(contents)

        # --------------------------------------------------
        # Process audio transcription
        # --------------------------------------------------

        result = process_audio_transcription(
            audio_path=str(file_path),
            user_id=user_id,
            audio_filename=safe_filename
        )


        # --------------------------------------------------
        # Return transcription result
        # --------------------------------------------------

        return {
            "message":
                "Audio transcribed successfully.",
            **result
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=(
                "Audio transcription failed: "
                f"{str(e)}"
            )
        )

@app.post("/api/transcriptions/{transcript_id}/process")
def process_transcript_with_ai(
    transcript_id: int,
    user_id: int = Depends(get_current_user)
):
    # Get transcript
    with db() as c:

        transcript = c.execute(
            """
            SELECT
                id,
                title,
                language,
                audio_filename
            FROM transcripts
            WHERE id = ?
            AND user_id = ?
            """,
            (
                transcript_id,
                user_id
            )
        ).fetchone()

        if transcript is None:
            raise HTTPException(
                status_code=404,
                detail="Transcript not found."
            )

        segments = c.execute(
            """
            SELECT
                start_time,
                end_time,
                text
            FROM transcript_segments
            WHERE transcript_id = ?
            ORDER BY start_time
            """,
            (transcript_id,)
        ).fetchall()

    if not segments:
        raise HTTPException(
            status_code=400,
            detail="Transcript contains no text."
        )

    # Build transcript text
    transcript_text = "\n".join(
        [
            f"[{segment['start_time']:.2f}s - "
            f"{segment['end_time']:.2f}s] "
            f"{segment['text']}"
            for segment in segments
        ]
    )

    # Send transcript to Ollama
    prompt = f"""
You are an AI learning assistant.

Analyze the following lecture or meeting transcript.

Return:

Summary:
A concise summary of the main content.

Key Points:
- Important point 1
- Important point 2
- Important point 3
- Important point 4
- Important point 5

Important:
- Use ONLY information from the transcript.
- Do not invent information.
- If the transcript is unclear, explicitly say that it is unclear.
- Keep the answer simple and useful for a student.

Transcript:
{transcript_text}
"""

    try:

        response = ollama.chat(
            model="llama3.2:3b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        ai_summary = response["message"]["content"]

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"AI processing failed: {str(e)}"
        )

    return {
        "message": "Transcript processed successfully.",
        "transcript_id": transcript_id,
        "title": transcript["title"],
        "language": transcript["language"],
        "audio_filename": transcript["audio_filename"],
        "segment_count": len(segments),
        "summary": ai_summary
    }


@app.get("/api/zoom/meetings/{meeting_id}")
def get_zoom_meeting_api(
    meeting_id: str,
    current_user: int = Depends(get_current_user)
):
    user_id = current_user

    meeting = get_zoom_meeting(
        user_id=user_id,
        meeting_id=meeting_id
    )

    if meeting is None:
        raise HTTPException(
            status_code=404,
            detail="Zoom meeting not found"
        )

    return meeting



@app.post("/api/zoom/process-recording")
def process_zoom_recording(
    meeting_id: str,
    topic: str,
    audio_path: str,
    current_user: int = Depends(get_current_user)
):
    user_id = current_user

    output_dir = str(
        BASE_DIR / "uploads" / "zoom_chunks" / meeting_id
    )

    result = zoom_processor.process_recording(
        meeting_id=meeting_id,
        recording_file=audio_path,
        output_dir=output_dir
    )

    transcript_id = save_transcript(
        user_id=user_id,
        title=topic,
        language=result["language"],
        audio_filename=result["recording_file"],
        segments=result["segments"]
    )

    zoom_id = save_zoom_meeting(
        user_id=user_id,
        meeting_id=meeting_id,
        topic=topic,
        recording_file=result["recording_file"],
        transcript_id=transcript_id,
        language=result["language"],
        chunk_count=result["chunk_count"]
    )

    return {
        "message": "Zoom recording processed successfully",
        "zoom_id": zoom_id,
        "meeting_id": meeting_id,
        "topic": topic,
        "transcript_id": transcript_id,
        "language": result["language"],
        "chunk_count": result["chunk_count"],
        "segment_count": len(result["segments"])
    }

@app.get("/api/zoom/meetings/{meeting_id}/transcript")
def get_zoom_transcript(
    meeting_id: str,
    current_user: int = Depends(get_current_user)
):
    user_id = current_user

    meeting = get_zoom_meeting(
        user_id=user_id,
        meeting_id=meeting_id
    )

    if meeting is None:
        raise HTTPException(
            status_code=404,
            detail="Zoom meeting not found"
        )

    transcript_id = meeting["transcript_id"]

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    transcript = conn.execute("""
        SELECT *
        FROM transcripts
        WHERE id = ?
        AND user_id = ?
    """, (transcript_id, user_id)).fetchone()

    if transcript is None:
        conn.close()
        raise HTTPException(
            status_code=404,
            detail="Transcript not found"
        )

    segments = conn.execute("""
        SELECT
            id,
            start_time,
            end_time,
            text
        FROM transcript_segments
        WHERE transcript_id = ?
        ORDER BY start_time
    """, (transcript_id,)).fetchall()

    conn.close()

    return {
        "meeting_id": meeting_id,
        "transcript_id": transcript["id"],
        "title": transcript["title"],
        "language": transcript["language"],
        "audio_filename": transcript["audio_filename"],
        "segments": [dict(segment) for segment in segments]
    }

@app.post("/api/zoom/meetings/{meeting_id}/notes")
def generate_zoom_notes(
    meeting_id: str,
    current_user: int = Depends(get_current_user)
):
    user_id = current_user

    meeting = get_zoom_meeting(
        user_id=user_id,
        meeting_id=meeting_id
    )

    if meeting is None:
        raise HTTPException(
            status_code=404,
            detail="Zoom meeting not found"
        )

    transcript_id = meeting["transcript_id"]

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    segments = conn.execute("""
        SELECT start_time, end_time, text
        FROM transcript_segments
        WHERE transcript_id = ?
        ORDER BY start_time
    """, (transcript_id,)).fetchall()

    conn.close()

    if not segments:
        raise HTTPException(
            status_code=404,
            detail="No transcript segments found"
        )

    transcript_text = "\n".join(
        f"[{segment['start_time']:.2f}s - "
        f"{segment['end_time']:.2f}s] "
        f"{segment['text']}"
        for segment in segments
    )

    notes = zoom_notes.generate_notes(
        transcript=transcript_text
    )

    return {
        "meeting_id": meeting_id,
        "transcript_id": transcript_id,
        "notes": notes
    }

@app.get("/api/google-meet/meetings/{meeting_id}")
def get_google_meet_meeting_api(
    meeting_id: str,
    current_user: int = Depends(get_current_user)
):
    user_id = current_user

    meeting = get_google_meet_meeting(
        user_id=user_id,
        meeting_id=meeting_id
    )

    if meeting is None:
        raise HTTPException(
            status_code=404,
            detail="Google Meet meeting not found"
        )

    return meeting


@app.post("/api/google-meet/process-recording")
def process_google_meet_recording(
    meeting_id: str,
    topic: str,
    audio_path: str,
    start_time: str | None = None,
    duration_minutes: int | None = None,
    current_user: int = Depends(get_current_user)
):
    user_id = current_user

    output_dir = str(
        BASE_DIR
        / "uploads"
        / "google_meet_chunks"
        / meeting_id
    )

    result = google_meet_processor.process_recording(
        meeting_id=meeting_id,
        recording_file=audio_path,
        output_dir=output_dir
    )

    transcript_id = save_transcript(
        user_id=user_id,
        title=topic,
        language=result["language"],
        audio_filename=result["recording_file"],
        segments=result["segments"]
    )

    google_meet_id = save_google_meet_meeting(
        user_id=user_id,
        meeting_id=meeting_id,
        topic=topic,
        recording_file=result["recording_file"],
        transcript_id=transcript_id,
        language=result["language"],
        chunk_count=result["chunk_count"],
        start_time=start_time,
        duration_minutes=duration_minutes
    )

    return {
        "message": "Google Meet recording processed successfully",
        "google_meet_id": google_meet_id,
        "meeting_id": meeting_id,
        "topic": topic,
        "transcript_id": transcript_id,
        "language": result["language"],
        "chunk_count": result["chunk_count"],
        "segment_count": len(result["segments"])
    }

@app.get("/api/google-meet/meetings/{meeting_id}/transcript")
def get_google_meet_transcript(
    meeting_id: str,
    current_user: int = Depends(get_current_user)
):
    user_id = current_user

    meeting = get_google_meet_meeting(
        user_id=user_id,
        meeting_id=meeting_id
    )

    if meeting is None:
        raise HTTPException(
            status_code=404,
            detail="Google Meet meeting not found"
        )

    transcript_id = meeting["transcript_id"]

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    transcript = conn.execute("""
        SELECT *
        FROM transcripts
        WHERE id = ?
        AND user_id = ?
    """, (transcript_id, user_id)).fetchone()

    if transcript is None:
        conn.close()
        raise HTTPException(
            status_code=404,
            detail="Transcript not found"
        )

    segments = conn.execute("""
        SELECT
            id,
            start_time,
            end_time,
            text
        FROM transcript_segments
        WHERE transcript_id = ?
        ORDER BY start_time
    """, (transcript_id,)).fetchall()

    conn.close()

    return {
        "meeting_id": meeting_id,
        "transcript_id": transcript["id"],
        "title": transcript["title"],
        "language": transcript["language"],
        "audio_filename": transcript["audio_filename"],
        "segments": [dict(segment) for segment in segments]
    }

@app.post("/api/google-meet/meetings/{meeting_id}/notes")
def generate_google_meet_notes(
    meeting_id: str,
    current_user: int = Depends(get_current_user)
):
    user_id = current_user

    meeting = get_google_meet_meeting(
        user_id=user_id,
        meeting_id=meeting_id
    )

    if meeting is None:
        raise HTTPException(
            status_code=404,
            detail="Google Meet meeting not found"
        )

    transcript_id = meeting["transcript_id"]

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    segments = conn.execute("""
        SELECT start_time, end_time, text
        FROM transcript_segments
        WHERE transcript_id = ?
        ORDER BY start_time
    """, (transcript_id,)).fetchall()

    conn.close()

    if not segments:
        raise HTTPException(
            status_code=404,
            detail="No transcript segments found"
        )

    transcript_text = "\n".join(
        f"[{segment['start_time']:.2f}s - "
        f"{segment['end_time']:.2f}s] "
        f"{segment['text']}"
        for segment in segments
    )

    notes = google_meet_notes.generate_notes(
        transcript=transcript_text
    )

    return {
        "meeting_id": meeting_id,
        "transcript_id": transcript_id,
        "notes": notes
    }

from ai_assistant.ai_assistant_api import router as ai_assistant_router

app.include_router(ai_assistant_router)

from visual_learning.visual_learning_api import router as visual_learning_router
app.include_router(visual_learning_router)

from quiz_flashcards.quiz_flashcards_api import (
    router as quiz_router
)

app.include_router(quiz_router)

from analytics.analytics_api import router as analytics_router

app.include_router(analytics_router)