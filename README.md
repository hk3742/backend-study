# Backend Study

2026 Fall LikeLion backend study: a FastAPI backend built up week by week.

Goal: learn backend fundamentals.

Stack: Python
Framework: FastAPI
Database: PostgreSQL (shared Supabase project)

## Quick start

Requirements: [uv](https://docs.astral.sh/uv/). It installs the Python version this project needs (3.13) for you.

```bash
uv sync
cp .env.example .env.local
uv run fastapi dev app/main.py
```

Fill in `.env.local` with your own values before running. The server starts at http://127.0.0.1:8000, and the interactive API docs are at http://127.0.0.1:8000/docs. In the docs, `/signup`, `/login` and `/logout` show an `x-study-csrf` field: enter `1`.

### Environment variables

`.env.local` lives in the project root and is never committed.

| Name | Purpose |
|---|---|
| `PGHOST` | Supabase Session pooler host |
| `PGPORT` | Pooler port (`5432`) |
| `PGDATABASE` | Database name (`postgres`) |
| `PGUSER` | Your study role, e.g. `study01.<project ref>` |
| `PGPASSWORD` | Your study role's password |
| `STUDY_LOCAL_HTTP` | Set to `1` when running locally over HTTP, so the session cookie isn't marked `Secure` |

## API

| Method | Path | What it does | Success | Errors |
|---|---|---|---|---|
| GET | `/health` | Server status | 200 | |
| GET | `/users?limit=20` | List users (`limit` 1–100) | 200 | 422 |
| GET | `/users/{id}` | One user | 200 | 404, 422 |
| POST | `/users` | Create a user without a password (can't log in) | 201 | 409, 422 |
| PATCH | `/users/{id}` | Change a user's name | 200 | 404, 422 |
| DELETE | `/users/{id}` | Delete a user | 204 | 404 |
| POST | `/signup` | Create an account with a password | 201 | 403, 409, 422 |
| POST | `/login` | Log in and receive the `study.sid` session cookie | 200 | 401, 403, 422 |
| GET | `/me` | The logged-in user | 200 | 401 |
| POST | `/logout` | End the session and clear the cookie | 204 | 403 |

Responses only ever contain `id`, `name` and `email`, never `password_hash`.

## Project structure

```
Study_Repo/
├── app/
│   ├── main.py                    app setup, routers, validation error handler
│   ├── database.py                get_connection(): PostgreSQL connection from .env.local
│   ├── model/
│   │   ├── users.py               user input/output shapes
│   │   └── auth.py                signup and login input validation
│   ├── repository/
│   │   ├── user_repository.py     SQL for the users table
│   │   └── sessions_repository.py SQL for the study_sessions table
│   ├── router/
│   │   ├── users.py               /users CRUD endpoints
│   │   └── auth.py                /signup, /login, /me, /logout
│   └── sqls/
│       ├── users.sql              users table
│       └── sessions.sql           study_sessions table
├── docs/
│   └── api-spec.md                week 5 users API design
├── check_db.py                    checks which role and database you're connected to
├── .env.example                   environment variable template (no real values)
├── pyproject.toml                 dependencies (managed by uv)
└── uv.lock                        exact package versions
```

## Database

Both tables live in the shared Supabase project. The files in `app/sqls/` record their definitions: apply `users.sql` first, then `sessions.sql`.

- **users:** `id`, `name` (1–50 characters, trimmed), `email` (unique, lowercase), `password_hash` (Argon2)
- **study_sessions:** `token_hash` (SHA-256 of the session token), `user_id` (deleted along with the user), `created_at`, `last_active_at`, `expires_at`. Row-level security is on, and the table isn't reachable through Supabase's public API.

## How login works

1. **Signup:** the password (12–256 characters) is hashed with Argon2 and stored with the new user.
2. **Login:** the password is checked against the stored hash. Unknown emails are checked against a dummy hash, so every failure takes the same time. On success, the server creates a random token, stores only its SHA-256 hash, and sends the token in the `study.sid` cookie (`HttpOnly`, `SameSite=Lax`, `Secure` unless `STUDY_LOCAL_HTTP=1`, 30 minutes).
3. **`/me`:** the server finds the session by the token's hash and returns its user. A session ends after 10 minutes without activity or 30 minutes in total.
4. **Logout:** the session row is deleted and the cookie is cleared, so a copied token stops working too.

`/signup`, `/login` and `/logout` require the header `X-Study-CSRF: 1`. Other websites can't attach a custom header without passing a CORS check, which blocks forged requests. Validation errors from `/signup` and `/login` never include the submitted password.

## What I learned

### Week 01 — Git & GitHub I
- Saving, staging and committing are separate steps.
- `.gitignore` keeps secrets, `.venv` and caches out of the repo; commit messages follow Conventional Commits.
- Added: `README.md`, `.gitignore`, `.env.example`

### Week 02 — Git & GitHub II
- Branches and pull requests; `fetch`, `pull` and `push`; upstream branches; `merge` vs `rebase`; resolving conflicts.
- Added the health-check plan through a pull request:
  - 서버 상태 확인 계획
  - 요청: GET /health
  - 정상 응답: 200 OK
  - 응답 내용: {"status": "ok"}

### Week 03 — HTTP/HTTPS I
- Client and server, the parts of a URL, DNS and IP addresses, ports and TCP; the three outcomes of a request (a response, an HTTP error, or no connection).
- Added: `app/__init__.py`, `GET /health`

### Week 04 — HTTP/HTTPS II
- The parts of an HTTP message (method, endpoint, headers, body, status code) and what TLS adds in HTTPS.
- No new code (compared GET vs POST, 404 vs 405).

### Week 05 — REST API design
- Resources and JSON, the four places a request carries input, HTTP methods and CRUD, PUT vs PATCH, safe and idempotent methods, error responses, statelessness, offset vs cursor pagination, compatibility; API fields aren't database columns.
- Added: `docs/api-spec.md`

### Week 06 — Local PostgreSQL
- Designing the `users` table with constraints; connecting with `psycopg` and `python-dotenv`; passing values separately from SQL; separating `database.py` from `main.py`.
- Added: the `users` table, `app/database.py`, `GET /users`, `GET /users/{id}`

### Week 07 — Shared database & user CRUD
- Connecting to a shared Supabase project through its Session pooler; connection vs database session vs transaction (commit, rollback, close); input validation with Pydantic.
- Added: `POST`, `PATCH` and `DELETE /users`, `check_db.py`

### Week 08 — Backend layers
- Model (input and output), Repository (SQL) and Router (HTTP); following one request through every layer; adding a Service layer only when it's needed.
- Added: `app/model/`, `app/repository/`, `app/router/`

### Week 09 — Authentication I
- Authentication (401) vs authorization (403); Argon2 password hashing with salts and `verify`; cookies and server-side sessions; idle and absolute timeouts; session fixation; CSRF.
- Added: `/signup`, `/login`, `/me`, `/logout`, `app/model/auth.py`, `app/repository/sessions_repository.py`, `app/sqls/`

### Week 10 — Authentication II (up next)
- Token-based authentication: JWT structure, access and refresh tokens, expiry and renewal, social login.

## Notes

- `.env.local` holds real credentials and is git-ignored. Never commit it.
- Passwords are stored only as Argon2 hashes, and session tokens only as SHA-256 hashes.
- `STUDY_LOCAL_HTTP=1` is for local development only.
- The Week 09 authentication code is based on the study team lead's reference implementation.
