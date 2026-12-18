from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from .knowledge_graph_processor import (
    build_knowledge_graph
)

from .knowledge_graph_db import (
    get_nodes,
    get_edges
)

from .knowledge_graph_integration import (
    process_learning_content
)


router = APIRouter(
    prefix="/api/knowledge-graph",
    tags=["Knowledge Graph"]
)


class KnowledgeGraphRequest(BaseModel):
    user_id: int
    text: str


@router.post("/generate")
def generate_knowledge_graph(
    request: KnowledgeGraphRequest
):
    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Text cannot be empty."
        )

    try:
        result = build_knowledge_graph(
            user_id=request.user_id,
            text=request.text
        )

        return {
            "success": True,
            "message": "Knowledge graph generated successfully.",
            **result
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.get("")
def get_knowledge_graph(
    user_id: int
):
    nodes = get_nodes(user_id)
    edges = get_edges(user_id)

    formatted_nodes = []

    for node in nodes:
        formatted_nodes.append({
            "id": node[0],
            "name": node[1],
            "node_type": node[2],
            "description": node[3],
            "created_at": node[4]
        })

    formatted_edges = []

    for edge in edges:
        formatted_edges.append({
            "id": edge[0],
            "source": edge[1],
            "target": edge[2],
            "relationship": edge[3],
            "created_at": edge[4]
        })

    return {
        "success": True,
        "nodes": formatted_nodes,
        "edges": formatted_edges
    }

class LearningContentRequest(BaseModel):
    user_id: int
    content: str
    source_type: str = "learning"


@router.post("/process-content")
def process_content(
    request: LearningContentRequest
):
    if not request.content.strip():
        raise HTTPException(
            status_code=400,
            detail="Learning content cannot be empty."
        )

    try:
        return process_learning_content(
            user_id=request.user_id,
            content=request.content,
            source_type=request.source_type
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )