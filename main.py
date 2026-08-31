import os

import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel


app = FastAPI(
    title="Home Server API",
    version="1.0.0",
    root_path="/api",
)


class NoteCreate(BaseModel):
    title: str
    content: str | None = None


class NoteUpdate(BaseModel):
    title: str
    content: str | None = None


def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        row_factory=dict_row,
    )


@app.get("/")
def root():
    return {
        "message": "FastAPI berhasil berjalan di home server"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }


@app.get("/db-health")
def db_health():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT current_user, current_database(), version();"
            )

            result = cursor.fetchone()

    return {
        "status": "ok",
        "user": result["current_user"],
        "database": result["current_database"],
        "postgresql": result["version"],
    }


@app.get("/notes")
def get_notes():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT id, title, content, created_at, updated_at
                FROM notes
                ORDER BY id DESC;
            """)

            notes = cursor.fetchall()

    return notes


@app.get("/notes/{note_id}")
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


@app.post("/notes", status_code=status.HTTP_201_CREATED)
def create_note(note: NoteCreate):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO notes (title, content)
                VALUES (%s, %s)
                RETURNING id, title, content, created_at, updated_at;
            """, (note.title, note.content))

            created_note = cursor.fetchone()

    return created_note


@app.put("/notes/{note_id}")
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


@app.delete("/notes/{note_id}")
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
