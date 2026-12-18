from live_notes.live_notes_processor import LiveNotesProcessor


processor = LiveNotesProcessor()

transcript = """
Today we discussed the AI Learning Memory Graph project.
The team needs to complete the live notes module.
We will test Whisper transcription.
We also need to integrate the notes into the dashboard.
The next meeting will be on Friday.
"""

result = processor.generate_notes(transcript)

print("\n===== LIVE AI NOTES =====\n")

print("SUMMARY:")
print(result["summary"])

print("\nKEY POINTS:")
for point in result["key_points"]:
    print("-", point)

print("\nTOPICS:")
for topic in result["topics"]:
    print("-", topic)

print("\nACTION ITEMS:")
for action in result["action_items"]:
    print("-", action)