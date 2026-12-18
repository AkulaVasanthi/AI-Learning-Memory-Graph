from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.main import (
    get_current_user,
    search_document_chunks
)

from quiz_flashcards.quiz_flashcards_db import (
    save_quiz,
    get_quizzes,
    save_flashcard,
    get_flashcards,
    save_quiz_attempt,
    get_quiz_attempts,
    get_quiz_progress
)

from quiz_flashcards.quiz_flashcards_processor import (
    generate_quiz,
    generate_flashcards
)

import json


router = APIRouter(
    prefix="/api/quizzes",
    tags=["Quizzes"]
)


class QuizRequest(BaseModel):
    topic: str
    resource_id: int | None = None
    question_count: int = 5


@router.post("/generate")
def generate_quiz_api(
    data: QuizRequest,
    user_id: int = Depends(get_current_user)
):

    if not data.topic or not data.topic.strip():
        return {
            "success": False,
            "message": "Topic cannot be empty."
        }

    question_count = data.question_count

    if question_count < 1:
        question_count = 5

    if question_count > 10:
        question_count = 10

    matches = search_document_chunks(
        query=data.topic.strip(),
        user_id=user_id,
        top_k=5
    )

    if data.resource_id is not None:
        matches = [
            match
            for match in matches
            if match.get("metadata", {}).get("resource_id")
            == data.resource_id
        ]

    context_parts = []

    for match in matches:
        document = match.get("document", "")

        if document:
            context_parts.append(document)

    document_context = "\n\n---\n\n".join(
        context_parts
    )

    quiz = generate_quiz(
        topic=data.topic.strip(),
        context=document_context,
        question_count=question_count
    )

    quiz_id = save_quiz(
        user_id=user_id,
        topic=data.topic.strip(),
        resource_id=data.resource_id,
        title=quiz.get(
            "title",
            f"{data.topic.strip()} Quiz"
        ),
        questions=json.dumps(
            quiz.get("questions", [])
        )
    )

    sources = []

    for match in matches:
        metadata = match.get("metadata", {})

        sources.append({
            "resource_id": metadata.get("resource_id"),
            "title": metadata.get("title"),
            "chunk_index": metadata.get("chunk_index"),
            "distance": match.get("distance")
        })

    return {
        "success": True,
        "quiz_id": quiz_id,
        "topic": data.topic.strip(),
        "title": quiz.get(
            "title",
            f"{data.topic.strip()} Quiz"
        ),
        "questions": quiz.get(
            "questions",
            []
        ),
        "sources": sources
    }


@router.get("/")
def list_quizzes(
    user_id: int = Depends(get_current_user)
):

    quizzes = get_quizzes(
        user_id=user_id,
        limit=20
    )

    for quiz in quizzes:
        try:
            quiz["questions"] = json.loads(
                quiz["questions"]
            )
        except Exception:
            quiz["questions"] = []

    return {
        "success": True,
        "quizzes": quizzes
    }

class QuizAttemptRequest(BaseModel):
    quiz_id: int
    score: int
    total_questions: int

@router.post("/attempt")
def save_quiz_attempt_api(
    data: QuizAttemptRequest,
    user_id: int = Depends(get_current_user)
):
    if data.total_questions < 1:
        return {
            "success": False,
            "message": "Total questions must be at least 1."
        }

    if data.score < 0 or data.score > data.total_questions:
        return {
            "success": False,
            "message": "Invalid score."
        }

    attempt_id = save_quiz_attempt(
        user_id=user_id,
        quiz_id=data.quiz_id,
        score=data.score,
        total_questions=data.total_questions
    )

    percentage = (
        data.score / data.total_questions
    ) * 100

    return {
        "success": True,
        "attempt_id": attempt_id,
        "quiz_id": data.quiz_id,
        "score": data.score,
        "total_questions": data.total_questions,
        "percentage": percentage
    }

@router.get("/attempts")
def list_quiz_attempts(
    user_id: int = Depends(get_current_user)
):
    attempts = get_quiz_attempts(
        user_id=user_id,
        limit=20
    )

    return {
        "success": True,
        "attempts": attempts
    }

@router.get("/progress")
def quiz_progress(
    user_id: int = Depends(get_current_user)
):
    progress = get_quiz_progress(
        user_id=user_id
    )

    return {
        "success": True,
        "progress": progress
    }


class FlashcardRequest(BaseModel):
    topic: str
    resource_id: int | None = None
    card_count: int = 5


@router.post("/flashcards/generate")
def generate_flashcards_api(
    data: FlashcardRequest,
    user_id: int = Depends(get_current_user)
):

    if not data.topic or not data.topic.strip():
        return {
            "success": False,
            "message": "Topic cannot be empty."
        }

    card_count = data.card_count

    if card_count < 1:
        card_count = 5

    if card_count > 10:
        card_count = 10

    matches = search_document_chunks(
        query=data.topic.strip(),
        user_id=user_id,
        top_k=5
    )

    if data.resource_id is not None:
        matches = [
            match
            for match in matches
            if match.get("metadata", {}).get("resource_id")
            == data.resource_id
        ]

    context_parts = []

    for match in matches:
        document = match.get("document", "")

        if document:
            context_parts.append(document)

    document_context = "\n\n---\n\n".join(
        context_parts
    )

    flashcard_result = generate_flashcards(
        topic=data.topic.strip(),
        context=document_context,
        card_count=card_count
    )

    flashcards = flashcard_result.get(
        "flashcards",
        []
    )

    flashcard_ids = []

    for card in flashcards:

        flashcard_id = save_flashcard(
            user_id=user_id,
            topic=data.topic.strip(),
            resource_id=data.resource_id,
            question=card.get("question", ""),
            answer=card.get("answer", "")
        )

        flashcard_ids.append(
            flashcard_id
        )

    sources = []

    for match in matches:

        metadata = match.get(
            "metadata",
            {}
        )

        sources.append({
            "resource_id": metadata.get(
                "resource_id"
            ),
            "title": metadata.get(
                "title"
            ),
            "chunk_index": metadata.get(
                "chunk_index"
            ),
            "distance": match.get(
                "distance"
            )
        })

    return {
        "success": True,
        "topic": data.topic.strip(),
        "title": flashcard_result.get(
            "title",
            f"{data.topic.strip()} Flashcards"
        ),
        "flashcards": flashcards,
        "flashcard_ids": flashcard_ids,
        "sources": sources
    }


@router.get("/flashcards")
def list_flashcards(
    user_id: int = Depends(get_current_user)
):

    flashcards = get_flashcards(
        user_id=user_id,
        limit=50
    )

    return {
        "success": True,
        "flashcards": flashcards
    }