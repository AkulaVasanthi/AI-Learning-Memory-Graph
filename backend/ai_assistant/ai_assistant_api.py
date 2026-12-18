from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional

from app.main import (
    get_current_user,
    search_document_chunks
)

from ai_assistant.ai_assistant_db import (
    save_conversation,
    get_conversation_history,
    get_conversation
)

from ai_assistant.ai_assistant_context import (
    build_combined_context
)

from ai_assistant.ai_assistant_processor import (
    generate_answer
)


router = APIRouter(
    prefix="/api/ai-assistant",
    tags=["AI Assistant"]
)


class AIAssistantRequest(BaseModel):
    question: str
    resource_id: Optional[int] = None


@router.post("/ask")
def ask_ai_assistant(
    data: AIAssistantRequest,
    user_id: int = Depends(get_current_user)
):
    if not data.question or not data.question.strip():
        return {
            "success": False,
            "question": data.question,
            "answer": "Please enter a question.",
            "sources": []
        }

    # -----------------------------------------
    # RAG RETRIEVAL
    # -----------------------------------------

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

    # -----------------------------------------
    # COMBINE RAG + KNOWLEDGE GRAPH
    # -----------------------------------------

    context_result = build_combined_context(
        user_id=user_id,
        question=data.question,
        rag_matches=matches
    )

    combined_context = context_result[
        "combined_context"
    ]

    # -----------------------------------------
    # AI ANSWER
    # -----------------------------------------

    answer = generate_answer(
        question=data.question,
        context=combined_context
    )

    # -----------------------------------------
    # SAVE CONVERSATION
    # -----------------------------------------

    conversation_id = save_conversation(
        user_id=user_id,
        question=data.question,
        answer=answer
    )

    # -----------------------------------------
    # SOURCES
    # -----------------------------------------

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

    # -----------------------------------------
    # RESPONSE
    # -----------------------------------------

    return {
        "success": True,
        "conversation_id": conversation_id,
        "question": data.question,
        "answer": answer,
        "sources": sources,
        "knowledge_graph": {
            "nodes": context_result[
                "graph"
            ].get("nodes", []),
            "edges": context_result[
                "graph"
            ].get("edges", [])
        }
    }


@router.get("/history")
def ai_assistant_history(
    user_id: int = Depends(get_current_user)
):
    history = get_conversation_history(
        user_id=user_id,
        limit=20
    )

    return {
        "success": True,
        "history": history
    }


@router.get("/history/{conversation_id}")
def ai_assistant_conversation(
    conversation_id: int,
    user_id: int = Depends(get_current_user)
):
    conversation = get_conversation(
        conversation_id=conversation_id,
        user_id=user_id
    )

    if conversation is None:
        return {
            "success": False,
            "message": "Conversation not found."
        }

    return {
        "success": True,
        "conversation": conversation
    }