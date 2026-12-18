import requests


BASE_URL = "http://127.0.0.1:9200"


print("\n===== PHASE 8.3 LIVE NOTES API TEST =====")


# 1. Create session
print("\n1. Creating live notes session...")

response = requests.post(
    f"{BASE_URL}/api/live-notes/sessions",
    json={
        "title": "Live AI Notes API Test",
        "source_type": "live"
    }
)

print("Status:", response.status_code)
print(response.json())

session_id = response.json()["session_id"]


# 2. Generate AI notes
print("\n2. Generating AI notes...")

transcript = """
Today we discussed the AI Learning Memory Graph project.
The team needs to complete the live notes module.
We need to test Whisper transcription.
The dashboard integration should be completed next.
The team will test the system tomorrow.
"""

response = requests.post(
    f"{BASE_URL}/api/live-notes/sessions/{session_id}/notes",
    json={
        "transcript": transcript
    }
)

print("Status:", response.status_code)
print(response.json())


# 3. Get session
print("\n3. Getting live notes session...")

response = requests.get(
    f"{BASE_URL}/api/live-notes/sessions/{session_id}"
)

print("Status:", response.status_code)
print(response.json())


# 4. Finish session
print("\n4. Finishing live notes session...")

response = requests.post(
    f"{BASE_URL}/api/live-notes/sessions/{session_id}/finish"
)

print("Status:", response.status_code)
print(response.json())


# 5. Verify final session
print("\n5. Verifying completed session...")

response = requests.get(
    f"{BASE_URL}/api/live-notes/sessions/{session_id}"
)

print("Status:", response.status_code)

final_session = response.json()

print("Session status:", final_session["status"])
print("Number of note entries:", len(final_session["entries"]))


if final_session["status"] == "completed":
    print("\nPHASE 8.3 API TEST PASSED")
else:
    print("\nPHASE 8.3 API TEST FAILED")