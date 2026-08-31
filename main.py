from fastapi import FastAPI

from app.database import get_connection
from app.routers.notes import router as notes_router


app = FastAPI(
    title="Home Server API",
    version="1.0.0",
    root_path="/api",
)


app.include_router(notes_router)


@app.get("/", tags=["System"])
def root():
    return {
        "message": "FastAPI berhasil berjalan di home server"
    }


@app.get("/health", tags=["System"])
def health():
    return {
        "status": "ok"
    }


@app.get("/db-health", tags=["System"])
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
