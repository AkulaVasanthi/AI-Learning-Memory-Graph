import json
import re

from ollama import Client

from .knowledge_graph_db import (
    create_node,
    create_edge,
    get_nodes
)


OLLAMA_HOST = "http://127.0.0.1:11434"
MODEL = "llama3.2:3b"

client = Client(host=OLLAMA_HOST)


def extract_knowledge_graph(text):
    """
    Convert learning text into concepts and relationships.
    """

    prompt = f"""
You are a knowledge graph extraction engine.

Analyze the following learning content.

Extract:
1. Important concepts
2. Relationships between concepts

Return ONLY valid JSON.

Required format:

{{
  "nodes": [
    {{
      "name": "Python",
      "node_type": "concept",
      "description": "A programming language"
    }}
  ],
  "edges": [
    {{
      "source": "Python",
      "target": "Lists",
      "relationship": "has concept"
    }}
  ]
}}

Rules:
- Extract important concepts only.
- Do not create duplicate concepts.
- Keep node names short.
- Relationships must describe the connection between concepts.
- Do not include explanations outside JSON.

Learning content:

{text}
"""

    response = client.chat(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    content = response["message"]["content"]

    # Remove accidental markdown code fences
    content = re.sub(
        r"```json|```",
        "",
        content
    ).strip()

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        raise ValueError(
            "AI returned invalid JSON:\n"
            + content
        )


def build_knowledge_graph(
    user_id,
    text
):
    """
    Extract concepts and relationships
    and store them in the database.
    """

    graph = extract_knowledge_graph(text)

    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])

    node_map = {}

    # Create nodes
    for node in nodes:

        name = node.get("name", "").strip()

        if not name:
            continue

        existing_nodes = get_nodes(user_id)

        existing_id = None

        for existing in existing_nodes:

            if existing[1].lower() == name.lower():
                existing_id = existing[0]
                break

        if existing_id:
            node_map[name.lower()] = existing_id
        else:
            node_id = create_node(
                user_id=user_id,
                name=name,
                node_type=node.get(
                    "node_type",
                    "concept"
                ),
                description=node.get(
                    "description",
                    ""
                )
            )

            node_map[name.lower()] = node_id

    # Create relationships
    for edge in edges:

        source = edge.get(
            "source",
            ""
        ).strip()

        target = edge.get(
            "target",
            ""
        ).strip()

        relationship = edge.get(
            "relationship",
            "related to"
        ).strip()

        source_id = node_map.get(
            source.lower()
        )

        target_id = node_map.get(
            target.lower()
        )

        if not source_id or not target_id:
            continue

        create_edge(
            user_id=user_id,
            source_node_id=source_id,
            target_node_id=target_id,
            relationship=relationship
        )

    return {
        "nodes_created": len(nodes),
        "edges_created": len(edges),
        "graph": graph
    }