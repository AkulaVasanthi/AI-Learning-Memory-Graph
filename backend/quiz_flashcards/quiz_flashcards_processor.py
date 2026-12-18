from ollama import Client
import json

OLLAMA_HOST = "http://127.0.0.1:11434"
MODEL = "llama3.2:3b"

client = Client(host=OLLAMA_HOST)


def generate_quiz(
    topic: str,
    context: str = "",
    question_count: int = 5
) -> dict:

    if not topic or not topic.strip():
        raise ValueError("Topic cannot be empty.")

    if question_count < 1:
        question_count = 5

    if question_count > 10:
        question_count = 10

    prompt = f"""
You are an AI quiz generator for a college student.

Create a multiple-choice quiz about:

Topic:
{topic}

Use the following document context when it is available:

DOCUMENT CONTEXT:
{context if context.strip() else "No document context was provided."}

Return ONLY valid JSON.

Use exactly this structure:

{{
    "title": "Quiz title",
    "questions": [
        {{
            "question": "Question text",
            "options": {{
                "A": "Option A",
                "B": "Option B",
                "C": "Option C",
                "D": "Option D"
            }},
            "correct_answer": "A",
            "explanation": "Short explanation of the correct answer"
        }}
    ]
}}

Requirements:

- Generate exactly {question_count} questions.
- Each question must have exactly four options.
- Only one option must be correct.
- correct_answer must be exactly A, B, C, or D.
- Use simple and clear language.
- Questions should test understanding, not only memorization.
- Use the document context when relevant.
- Prefer information from the document context over unrelated information.
- Do not invent document-specific facts.
- Keep explanations concise.
- Make incorrect options plausible.
- Return JSON only.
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

    content = response["message"]["content"].strip()

    try:
        return json.loads(content)

    except json.JSONDecodeError:

        start = content.find("{")
        end = content.rfind("}")

        if start == -1 or end == -1:
            raise ValueError(
                "AI returned invalid quiz JSON."
            )

        return json.loads(
            content[start:end + 1]
        )


def generate_flashcards(
    topic: str,
    context: str = "",
    card_count: int = 5
) -> dict:

    if not topic or not topic.strip():
        raise ValueError("Topic cannot be empty.")

    if card_count < 1:
        card_count = 5

    if card_count > 10:
        card_count = 10

    prompt = f"""
You are an AI flashcard generator for a college student.

Create study flashcards about:

Topic:
{topic}

Use the following document context when it is available:

DOCUMENT CONTEXT:
{context if context.strip() else "No document context was provided."}

Return ONLY valid JSON.

Use exactly this structure:

{{
    "title": "Flashcard set title",
    "flashcards": [
        {{
            "question": "Question or concept",
            "answer": "Clear and concise answer"
        }}
    ]
}}

Requirements:

- Generate exactly {card_count} flashcards.
- Each flashcard must have one question and one answer.
- Questions should test important concepts.
- Answers must be accurate and concise.
- Use simple language suitable for a college student.
- Use the document context when relevant.
- Prefer information from the document context over unrelated information.
- Do not invent document-specific facts.
- Cover different important concepts.
- Avoid duplicate questions.
- Return JSON only.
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

    content = response["message"]["content"].strip()

    try:
        return json.loads(content)

    except json.JSONDecodeError:

        start = content.find("{")
        end = content.rfind("}")

        if start == -1 or end == -1:
            raise ValueError(
                "AI returned invalid flashcard JSON."
            )

        return json.loads(
            content[start:end + 1]
        )