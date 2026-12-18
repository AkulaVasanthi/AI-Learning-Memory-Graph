from .knowledge_graph_processor import build_knowledge_graph


def process_learning_content(
    user_id: int,
    content: str,
    source_type: str = "learning"
):
    """
    Convert existing learning content
    into knowledge graph nodes and edges.
    """

    if not content or not content.strip():
        return {
            "success": False,
            "message": "No learning content provided.",
            "nodes_created": 0,
            "edges_created": 0
        }

    result = build_knowledge_graph(
        user_id=user_id,
        text=content
    )

    return {
        "success": True,
        "source_type": source_type,
        "nodes_created": result["nodes_created"],
        "edges_created": result["edges_created"],
        "graph": result["graph"]
    }