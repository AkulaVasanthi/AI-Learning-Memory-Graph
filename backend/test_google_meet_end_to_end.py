import requests


BASE_URL = "http://127.0.0.1:9200"

MEETING_ID = "GMEET-E2E-001"
TOPIC = "AI Learning Google Meet Test"
AUDIO_PATH = "transcription/test_audio.mpeg"


print("================================")
print("PHASE 7 GOOGLE MEET END-TO-END TEST")
print("================================")


# --------------------------------------------------
# 1. Login
# --------------------------------------------------

# Use the JWT token from your existing login/session
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI2IiwiZXhwIjoxNzkwMjc4Mzc0fQ.pbm98_LQOmP2uyQt3GdvhRE5Rokyl2PamywaQ4BCx6g"

headers = {
    "Authorization": f"Bearer {TOKEN}"
}


# --------------------------------------------------
# 2. Process Google Meet recording
# --------------------------------------------------

print("\n2. Processing Google Meet recording...")

response = requests.post(
    f"{BASE_URL}/api/google-meet/process-recording",
    params={
        "meeting_id": MEETING_ID,
        "topic": TOPIC,
        "audio_path": AUDIO_PATH,
        "start_time": "2026-09-24T10:00:00",
        "duration_minutes": 30
    },
    headers=headers
)

print("Processing status:", response.status_code)

if response.status_code != 200:
    print(response.text)
    raise SystemExit()

processing_result = response.json()

print("Meeting ID:", processing_result["meeting_id"])
print("Transcript ID:", processing_result["transcript_id"])
print("Chunks:", processing_result["chunk_count"])
print("Segments:", processing_result["segment_count"])


# --------------------------------------------------
# 3. Get meeting metadata
# --------------------------------------------------

print("\n3. Getting Google Meet metadata...")

response = requests.get(
    f"{BASE_URL}/api/google-meet/meetings/{MEETING_ID}",
    headers=headers
)

print("Meeting status:", response.status_code)

if response.status_code != 200:
    print(response.text)
    raise SystemExit()

meeting = response.json()

print("Topic:", meeting["topic"])
print("Recording:", meeting["recording_file"])
print("Language:", meeting["language"])
print("Duration:", meeting["duration_minutes"])


# --------------------------------------------------
# 4. Get transcript
# --------------------------------------------------

print("\n4. Getting Google Meet transcript...")

response = requests.get(
    f"{BASE_URL}/api/google-meet/meetings/{MEETING_ID}/transcript",
    headers=headers
)

print("Transcript status:", response.status_code)

if response.status_code != 200:
    print(response.text)
    raise SystemExit()

transcript = response.json()

print("Transcript ID:", transcript["transcript_id"])
print("Segments:", len(transcript["segments"]))


# --------------------------------------------------
# 5. Generate AI meeting notes
# --------------------------------------------------

print("\n5. Generating AI meeting notes...")

response = requests.post(
    f"{BASE_URL}/api/google-meet/meetings/{MEETING_ID}/notes",
    headers=headers
)

print("AI notes status:", response.status_code)

if response.status_code != 200:
    print(response.text)
    raise SystemExit()

notes = response.json()

print("\n================================")
print("AI MEETING NOTES")
print("================================")

print(notes["notes"])


# --------------------------------------------------
# Final result
# --------------------------------------------------

print("\n================================")
print("PHASE 7 END-TO-END TEST PASSED")
print("================================")