from fastapi import APIRouter, Depends
from pydantic import BaseModel
import json

from app.main import (
    get_current_user,
    search_document_chunks
)

from visual_learning.visual_learning_db import (
    save_visual_content,
    get_visual_content,
    get_visual_content_by_id
)

from visual_learning.visual_learning_processor import (
    generate_visual_learning_content
)


router = APIRouter(
    prefix="/api/visual-learning",
    tags=["Visual Learning"]
)


class VisualLearningRequest(BaseModel):
    topic: str
    resource_id: int | None = None


@router.post("/generate")
def generate_visual_learning(
    data: VisualLearningRequest,
    user_id: int = Depends(get_current_user)
):
    if not data.topic or not data.topic.strip():
        return {
            "success": False,
            "message": "Topic cannot be empty."
        }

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

    visual_content = generate_visual_learning_content(
        topic=data.topic.strip(),
        context=document_context
    )

    content_id = save_visual_content(
        user_id=user_id,
        topic=data.topic.strip(),
        content_type="visual_learning",
        title=visual_content.get(
            "title",
            data.topic.strip()
        ),
        content=json.dumps(visual_content)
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
        "content_id": content_id,
        "topic": data.topic.strip(),
        "content": visual_content,
        "sources": sources
    }


@router.get("/")
def list_visual_learning_content(
    user_id: int = Depends(get_current_user)
):
    content = get_visual_content(
        user_id=user_id,
        limit=20
    )

    return {
        "success": True,
        "content": content
    }


@router.get("/{content_id}")
def get_visual_learning_item(
    content_id: int,
    user_id: int = Depends(get_current_user)
):
    content = get_visual_content_by_id(
        content_id=content_id,
        user_id=user_id
    )

    if content is None:
        return {
            "success": False,
            "message": "Visual learning content not found."
        }

    return {
        "success": True,
        "content": content
    }