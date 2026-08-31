from fastapi import APIRouter, HTTPException, status

from app.database import get_connection
from app.schemas import NoteCreate, NoteUpdate


router = APIRouter(
    prefix="/notes",
    tags=["Notes"],
)


@router.get("")
def get_notes():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT id, title, content, created_at, updated_at
                FROM notes
                ORDER BY id DESC;
            """)

            return cursor.fetchall()


@router.get("/{note_id}")
def get_note(note_id: int):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT id, title, content, created_at, updated_at
                FROM notes
                WHERE id = %s;
            """, (note_id,))

            note = cursor.fetchone()

    if note is None:
        raise HTTPException(
            status_code=404,
            detail="Note not found",
        )

    return note


@router.post("", status_code=status.HTTP_201_CREATED)
def create_note(note: NoteCreate):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO notes (title, content)
                VALUES (%s, %s)
                RETURNING id, title, content, created_at, updated_at;
            """, (note.title, note.content))

            return cursor.fetchone()


@router.put("/{note_id}")
def update_note(note_id: int, note: NoteUpdate):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE notes
                SET title = %s,
                    content = %s,
                    updated_at = NOW()
                WHERE id = %s
                RETURNING id, title, content, created_at, updated_at;
            """, (note.title, note.content, note_id))

            updated_note = cursor.fetchone()

    if updated_note is None:
        raise HTTPException(
            status_code=404,
            detail="Note not found",
        )

    return updated_note


@router.delete("/{note_id}")
def delete_note(note_id: int):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                DELETE FROM notes
                WHERE id = %s
                RETURNING id;
            """, (note_id,))

            deleted_note = cursor.fetchone()

    if deleted_note is None:
        raise HTTPException(
            status_code=404,
            detail="Note not found",
        )

    return {
        "message": "Note deleted",
        "id": deleted_note["id"],
    }
