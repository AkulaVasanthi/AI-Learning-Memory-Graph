from ollama import Client


class LiveNotesProcessor:

    def __init__(self):
        self.client = Client(host="http://127.0.0.1:11434")
        self.model = "llama3.2:3b"

    def generate_notes(self, transcript: str):

        if not transcript or not transcript.strip():
            return {
                "summary": "",
                "key_points": [],
                "topics": [],
                "action_items": []
            }

        prompt = f"""
Analyze this meeting transcript and create concise meeting notes.

Transcript:
{transcript}

Return ONLY valid JSON in exactly this structure:

{{
  "summary": "short summary",
  "key_points": ["point 1", "point 2"],
  "topics": ["topic 1", "topic 2"],
  "action_items": ["action 1", "action 2"]
}}

Do not add Markdown.
Do not add explanations outside the JSON.
"""

        response = self.client.chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        raw_response = response["message"]["content"].strip()

        return self.parse_json_response(raw_response)

    def parse_json_response(self, raw_response):

        import json

        try:
            result = json.loads(raw_response)

            return {
                "summary": result.get("summary", ""),
                "key_points": result.get("key_points", []),
                "topics": result.get("topics", []),
                "action_items": result.get("action_items", [])
            }

        except json.JSONDecodeError:

            print("\nWARNING: Model did not return valid JSON.")
            print("RAW MODEL RESPONSE:")
            print(raw_response)

            return {
                "summary": raw_response,
                "key_points": [],
                "topics": [],
                "action_items": []
            }