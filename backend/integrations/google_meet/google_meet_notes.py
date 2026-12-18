from ollama import Client


class GoogleMeetMeetingNotes:

    def __init__(self):
        self.client = Client(host="http://127.0.0.1:11434")
        self.model = "llama3.2:3b"

    def generate_notes(self, transcript: str):

        prompt = f"""
You are an AI meeting assistant.

Analyze the following Google Meet transcript.

Return the answer using exactly these four sections:

MEETING SUMMARY:
Write a short summary of the meeting.

KEY POINTS:
List the important points discussed.

TOPICS DISCUSSED:
List the main topics discussed.

ACTION ITEMS:
List tasks, decisions, or follow-up actions mentioned.
If no action items are clearly present, say "No clear action items identified."

Meeting transcript:

{transcript}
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

        return response["message"]["content"]