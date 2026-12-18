from integrations.google_meet.google_meet_service import GoogleMeetService


service = GoogleMeetService()

print("================================")
print("GOOGLE MEET SERVICE TEST")
print("================================")

meeting = service.create_meeting_record(
    meeting_id="GMEET-TEST-001",
    topic="AI Learning Meeting",
    start_time="2026-09-24T10:00:00",
    duration_minutes=30
)

print("\nMeeting Record:")
print(meeting)

recording = service.prepare_recording(
    meeting_id="GMEET-TEST-001",
    recording_file="transcription/test_audio.mpeg"
)

print("\nRecording:")
print(recording)

print("\n================================")
print("GOOGLE MEET SERVICE TEST PASSED")
print("================================")