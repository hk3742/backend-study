# Backend Study

Goal: learn backend fundamentals.

Stack: Python
Framework: FastAPI

## 서버 상태 확인 계획

- 요청: GET /health
- 정상 응답: 200 OK
- 응답 내용: {"status": "ok"}

## Project structure

```
pyproject.toml        packages (uv add updates it)
uv.lock               exact package versions (managed by uv)
.gitignore            files Git should not track
.env.example          DB settings template, no real password
app/
  __init__.py         makes app a Python package
  main.py             API routes
  database.py         connect_db(): opens a PostgreSQL connection
  seed.py             inserts three dummy users
  schema.sql          CREATE TABLE users
  .env.local          your real DB settings (never committed)
docs/
  api-spec.md         week 5 users API design
```

## Database (local PostgreSQL)

- Server: Postgres.app on `127.0.0.1:5432`
- Database: `study_db`, owned by the study role
- Table: `users` with `id`, `name`, `email`, `password_hash` (see `app/schema.sql`)
- Data: three dummy users, Ada, Lin and Grace, inserted by `app/seed.py`
- The API returns only `id`, `name` and `email`. `password_hash` stays in the database.

## Setup (once)

1. Install packages: `uv sync`
2. In psql as the admin user, create the study role and `study_db` (week 6, section 4).
3. Create the table while connected as the study role:
   ```bash
   psql -h 127.0.0.1 -p 5432 -U your_role -d study_db -W -f app/schema.sql
   ```
4. Copy `.env.example` to `app/.env.local` and fill in your role name and password.
5. Insert the dummy users: `uv run python -m app.seed`

## Run locally

```bash
uv run fastapi dev app/main.py   # dev server at http://127.0.0.1:8000
```

With the server running, check it from a second terminal:

```bash
curl -i 'http://127.0.0.1:8000/health'           # 200
curl -i 'http://127.0.0.1:8000/users?limit=2'    # 200, first two users from the DB
curl -i 'http://127.0.0.1:8000/users/1'          # 200, one user (use an id from the list)
curl -i 'http://127.0.0.1:8000/users/999'        # 404, User not found
curl -i 'http://127.0.0.1:8000/users/abc'        # 422, id must be an integer
curl -i 'http://127.0.0.1:8000/users?limit=101'  # 422, limit must be 1–100
```

Interactive API docs: http://127.0.0.1:8000/docs

Week 3's Uvicorn command also works: `uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`

## Progress

| Week | Topic | Added |
|---|---|---|
| 01 | Git & GitHub I | `README.md`, `.gitignore`, `.env.example` |
| 02 | Git & GitHub II | Health check plan (above) |
| 03 | HTTP/HTTPS 1 | `app/__init__.py`, `GET /health` in `app/main.py` |
| 04 | HTTP/HTTPS 2 | No new code (compared GET vs POST, 404 vs 405) |
| 05 | REST API design | [`docs/api-spec.md`](docs/api-spec.md), a fixed `GET /users/42` example |
| 06 | Local PostgreSQL | `study_db` and the `users` table, `app/database.py`, `app/seed.py`, `app/schema.sql`; `GET /users` and `GET /users/{id}` now read from the DB (replacing the week 5 example) |
