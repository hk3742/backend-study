from hashlib import sha256

from app.database import get_connection


def token_hash(token: str) -> str:
    return sha256(token.encode()).hexdigest()


def credentials(email: str):
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, password_hash FROM public.users WHERE email = %s", (email,)
        ).fetchone()


def replace(previous: str | None, token: str, user_id: int):
    with get_connection() as conn:
        if previous:
            conn.execute(
                "DELETE FROM public.study_sessions WHERE token_hash = %s", (token_hash(previous),)
            )
        conn.execute(
            """INSERT INTO public.study_sessions (token_hash, user_id, expires_at)
               VALUES (%s, %s, now() + interval '30 minutes')""",
            (token_hash(token), user_id),
        )


def current_user(token: str):
    with get_connection() as conn:
        return conn.execute(
            """UPDATE public.study_sessions AS s SET last_active_at = now()
               FROM public.users AS u
               WHERE s.token_hash = %s AND s.user_id = u.id
                 AND s.expires_at > now()
                 AND s.last_active_at > now() - interval '10 minutes'
               RETURNING u.id, u.name, u.email""",
            (token_hash(token),),
        ).fetchone()


def revoke(token: str):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM public.study_sessions WHERE token_hash = %s", (token_hash(token),)
        )
