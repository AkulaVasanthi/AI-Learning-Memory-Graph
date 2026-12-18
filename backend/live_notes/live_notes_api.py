from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional

from live_notes.live_notes_db import (
    create_live_note_session,
    save_live_note_entry,
    get_live_note_session,
    get_live_note_sessions,
    finish_live_note_session
)

from live_notes.live_notes_processor import LiveNotesProcessor


router = APIRouter(
    prefix="/api/live-notes",
    tags=["Live AI Notes"]
)


notes_processor = LiveNotesProcessor()


class LiveNoteSessionCreate(BaseModel):
    title: str
    source_type: Optional[str] = "live"


class LiveNoteGenerate(BaseModel):
    transcript: str


@router.post("/sessions")
def create_session(
    data: LiveNoteSessionCreate
):
    session_id = create_live_note_session(
        user_id=1,
        title=data.title,
        source_type=data.source_type
    )

    return {
        "message": "Live notes session created",
        "session_id": session_id,
        "title": data.title,
        "source_type": data.source_type,
        "status": "active"
    }

@router.get("/sessions")
def list_sessions():

    sessions = get_live_note_sessions(
        user_id=1
    )

    return {
        "success": True,
        "sessions": sessions
    }

@router.post("/sessions/{session_id}/notes")
def generate_and_save_notes(
    session_id: int,
    data: LiveNoteGenerate
):

    session = get_live_note_session(session_id)

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Live notes session not found"
        )

    if session["status"] != "active":
        raise HTTPException(
            status_code=400,
            detail="Live notes session is not active"
        )

    notes = notes_processor.generate_notes(
        data.transcript
    )

    entry_id = save_live_note_entry(
        session_id=session_id,
        notes=notes
    )

    return {
        "message": "Live AI notes generated and saved",
        "session_id": session_id,
        "entry_id": entry_id,
        "notes": notes
    }


@router.get("/sessions/{session_id}")
def get_session(
    session_id: int
):

    session = get_live_note_session(session_id)

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Live notes session not found"
        )

    return session


@router.post("/sessions/{session_id}/finish")
def finish_session(
    session_id: int
):

    session = get_live_note_session(session_id)

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Live notes session not found"
        )

    finish_live_note_session(session_id)

    return {
        "message": "Live notes session completed",
        "session_id": session_id,
        "status": "completed"
    }