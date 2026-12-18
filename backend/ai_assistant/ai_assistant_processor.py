from ollama import Client


OLLAMA_HOST = "http://127.0.0.1:11434"
MODEL = "llama3.2:3b"

client = Client(host=OLLAMA_HOST)


def generate_answer(question: str, context: str = "") -> str:
    """
    Generate an AI answer using Ollama.

    question:
        Student's question.

    context:
        Relevant learning content retrieved from RAG.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    prompt = f"""
You are an AI learning assistant.

Your job is to help a student understand their learning material clearly.

Use the provided context when it is relevant.

Context:
{context}

Student Question:
{question}

Instructions:
- Answer clearly and accurately.
- Use simple language.
- Explain concepts step by step when necessary.
- Do not invent information that is not supported by the context.
- If the context does not contain enough information, say that clearly.
- Use examples when they help understanding.

Answer:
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

    return response["message"]["content"]