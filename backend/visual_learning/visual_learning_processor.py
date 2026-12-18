
from ollama import Client
import json

# Keep the existing Ollama host and model.
OLLAMA_HOST = "http://127.0.0.1:11434"
MODEL = "llama3.2:3b"

client = Client(host=OLLAMA_HOST)


def generate_visual_learning_content(
    topic: str,
    context: str = ""
) -> dict:

    if not topic or not topic.strip():
        raise ValueError("Topic cannot be empty.")

    prompt = f"""
You are an AI visual learning assistant.

Create learning content for this topic:

TOPIC:
{topic}

DOCUMENT CONTEXT:
{context if context.strip() else "No document context was provided."}

The content will be used by a college student.

Return a valid JSON object using exactly this structure:

{{
    "title": "Short title",
    "summary": "Simple explanation of the topic", 
    "key_concepts": [
        {{
            "name": "Concept name",
            "description": "Simple explanation"
        }}
    ],
    "learning_flow": [
        {{
            "step": 1,
            "title": "Step title",
            "description": "What happens in this step"
        }}
    ],
    "examples": [
        {{
            "title": "Example title",
            "description": "Simple example"
        }}
    ],
    "relationships": [
        {{
            "from": "Concept A",
            "to": "Concept B",
            "relationship": "Relationship description"
        }}
    ]
}}

Rules:
- Use simple beginner-friendly language.
- Prefer relevant document context over unrelated general knowledge.
- Do not invent unsupported document-specific information.
- Use basic knowledge if document context is insufficient.
- Include 3 to 6 key concepts.
- Include 3 to 6 learning-flow steps.
- Include 1 to 3 examples.
- Include important relationships between concepts.
- Keep descriptions concise.
- Return JSON only.
- Do not include Markdown code fences.
"""

    response = client.chat(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        format="json",
        options={
            "temperature": 0
        }
    )

    content = response["message"]["content"].strip()

    try:
        result = json.loads(content)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Ollama returned invalid JSON for Visual Learning: {error}. "
            f"Response received: {content[:1000]}"
        )

    required_fields = [
        "title",
        "summary",
        "key_concepts",
        "learning_flow",
        "examples",
        "relationships"
    ]

    if not isinstance(result, dict):
        raise ValueError("Visual Learning response must be a JSON object.")

    missing_fields = [
        field for field in required_fields
        if field not in result
    ]

    if missing_fields:
        raise ValueError(
            f"Visual Learning response is missing fields: {missing_fields}"
        )

    return result
