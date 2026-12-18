# AI Learning Memory Graph

An Intelligent Knowledge Capture, Visualization, and Personalized Learning Platform

## Project Description

AI-powered learning platform that combines document processing,
RAG, AI assistance, knowledge graphs, visual learning,
quizzes, flashcards, live AI notes, and analytics.

## Technologies

Backend:
- Python
- FastAPI
- SQLite
- ChromaDB
- Ollama
- faster-whisper

Frontend:
- React
- Vite
- JavaScript

## Project Structure

backend/
frontend/

## ollama
(.venv-phase4) PS C:\Users\advsa\Downloads\ai-learning-memory-graph-phase2\backend> ollama ps  
(.venv-phase4) PS C:\Users\advsa\Downloads\ai-learning-memory-graph-phase2\backend> ollama run llama3.2:3b

## Backend Setup

cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

## Start Backend

python -m uvicorn app.main:app --host 127.0.0.1 --port 9200

## Backend

http://127.0.0.1:9200

## Swagger

http://127.0.0.1:9200/docs

## Frontend Setup

cd frontend
npm install

## Start Frontend

npm run dev

## Frontend

http://localhost:5173/

## Production Build

npm run build

## Production Preview

npm run preview




# Authentication
POST /api/auth/signup
POST /api/auth/login


# Documents / RAG
POST /api/rag/search
GET /api/dashboard
GET /api/resources
POST /api/resources
GET /api/resources/{resource_id}
POST /api/resources/{resource_id}/summary
POST /api/activities
POST /api/documents/upload
Document upload and RAG-related endpoints already implemented in your backend.
# transcriptions
GET /api/transcriptions
POST /api/transcriptions
GET /api/transcriptions/{transcript_id}
POST /api/transcriptions/{transcript_id}/summary
POST /api/transcriptions/process-audio
POST /api/transcriptions/upload
POST /api/transcriptions/{transcript_id}/process


# Live AI Notes
GET /api/live-notes/sessions
POST /api/live-notes/sessions
POST /api/live-notes/sessions/{id}/notes
GET /api/live-notes/sessions/{session_id}
POST /api/live-notes/sessions/{id}/finish


# Zoom
POST /api/zoom/process-recording
GET /api/zoom/meetings/{meeting_id}
GET /api/zoom/meetings/{meeting_id}/transcript
POST /api/zoom/meetings/{meeting_id}/notes


# Google Meet
POST /api/google-meet/process-recording
GET /api/google-meet/meetings/{meeting_id}
GET /api/google-meet/meetings/{meeting_id}/transcript
POST /api/google-meet/meetings/{meeting_id}/notes


# Knowledge Graph
POST /api/knowledge-graph/generate
GET /api/knowledge-graph
POST /api/knowledge-graph/process-content


# AI Assistant
POST /api/ai-assistant/ask
GET /api/ai-assistant/history
GET /api/ai-assistant/history/{conversation_id}


# Visual Learning
POST /api/visual-learning/generate
GET /api/visual-learning/
GET /api/visual-learning/{content_id}


# Quizzes / Flashcards
POST /api/quizzes/generate
GET /api/quizzes/
POST /api/quizzes/attempt
GET /api/quizzes/attempts
GET /api/quizzes/progress
POST /api/quizzes/flashcards/generate
GET /api/quizzes/flashcards

Also document the quiz-generation endpoints already present in your backend.

# Analytics
GET /api/analytics/summary
GET /api/analytics/attempts
GET /api/analytics/quiz-performance
GET /api/analytics/resources
GET /api/analytics/resource-statistics
GET /api/analytics/quiz-score-trend
GET /api/analytics/study-trends
Document the analytics endpoints already implemented.


# Health
GET /api/health
