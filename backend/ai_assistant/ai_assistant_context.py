from knowledge_graph.knowledge_graph_db import (
    search_knowledge_graph
)


def build_combined_context(
    user_id: int,
    question: str,
    rag_matches: list
):
    """
    Combine document RAG context and Knowledge Graph context.
    """

    # -----------------------------------------
    # RAG CONTEXT
    # -----------------------------------------

    rag_context_parts = []

    for match in rag_matches:
        document = match.get("document", "")

        if document:
            rag_context_parts.append(document)

    rag_context = "\n\n---\n\n".join(
        rag_context_parts
    )


    # -----------------------------------------
    # KNOWLEDGE GRAPH CONTEXT
    # -----------------------------------------

    graph_result = search_knowledge_graph(
        user_id=user_id,
        query=question
    )

    graph_context_parts = []

    nodes = graph_result.get(
        "nodes",
        []
    )

    edges = graph_result.get(
        "edges",
        []
    )


    # Create node lookup
    node_lookup = {
        node["id"]: node["name"]
        for node in nodes
    }


    # Add node information
    for node in nodes:

        name = node.get(
            "name",
            ""
        )

        node_type = node.get(
            "node_type",
            "concept"
        )

        description = node.get(
            "description",
            ""
        )

        if description:

            graph_context_parts.append(
                f"Concept: {name}\n"
                f"Type: {node_type}\n"
                f"Description: {description}"
            )

        else:

            graph_context_parts.append(
                f"Concept: {name}\n"
                f"Type: {node_type}"
            )


    # Add relationships
    for edge in edges:

        source = node_lookup.get(
            edge["source_node_id"],
            f"Node {edge['source_node_id']}"
        )

        target = node_lookup.get(
            edge["target_node_id"],
            f"Node {edge['target_node_id']}"
        )

        relationship = edge.get(
            "relationship",
            ""
        )

        graph_context_parts.append(
            f"Relationship: "
            f"{source} "
            f"{relationship} "
            f"{target}"
        )


    graph_context = "\n".join(
        graph_context_parts
    )


    # -----------------------------------------
    # COMBINED CONTEXT
    # -----------------------------------------

    combined_context = ""

    if rag_context:

        combined_context += (
            "DOCUMENT CONTEXT:\n"
            f"{rag_context}\n\n"
        )


    if graph_context:

        combined_context += (
            "KNOWLEDGE GRAPH CONTEXT:\n"
            f"{graph_context}\n\n"
        )


    if not combined_context:

        combined_context = (
            "No relevant document or "
            "knowledge graph information "
            "was found."
        )


    return {
        "rag_context": rag_context,
        "graph_context": graph_context,
        "combined_context": combined_context,
        "graph": graph_result
    }