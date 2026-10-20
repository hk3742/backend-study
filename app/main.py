from fastapi import FastAPI, HTTPException, Query

from app.database import connect_db

app = FastAPI(title = "LikeLion BackEnd Study")

@app.get("/", tags=["root"])
def read_root() -> dict[str, str]:
    return {"message": "Hello World"}


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok",
    "project name": "2026 Fall BackEnd"}

@app.post("/health", tags=["health"])
async def health_patch() -> dict[str, str]:
    return {"http_method": "patch method",
    "status": "ok"}


@app.get("/users", tags=["users"])
def list_users(limit: int = Query(default=20, ge=1, le=100)):
    with connect_db() as conn:
        rows = conn.execute(
            "SELECT id, name, email FROM users ORDER BY id LIMIT %s",
            (limit,),
        ).fetchall()
    return {"items": rows}


@app.get("/users/{user_id}", tags=["users"])
def get_user(user_id: int):
    with connect_db() as conn:
        user = conn.execute(
            "SELECT id, name, email FROM users WHERE id = %s",
            (user_id,),
        ).fetchone()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user
