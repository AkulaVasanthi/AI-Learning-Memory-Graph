from integrations.zoom.zoom_service import ZoomService


print("Loading Zoom service...")

zoom = ZoomService()


meeting = zoom.create_meeting_record(
    meeting_id="TEST-001",
    topic="AI Learning Session",
    start_time="2026-09-24T10:00:00",
    duration_minutes=45
)


print("\nMeeting record:")
print(meeting)


recording = zoom.prepare_recording(
    meeting_id="TEST-001",
    recording_file="test_audio.mpeg"
)


print("\nRecording:")
print(recording)


print("\nZoom integration test completed successfully.")