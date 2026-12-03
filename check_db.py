from app.database import get_connection

with get_connection() as conn:
    print(conn.execute(
        "SELECT current_user, current_database()"
    ).fetchone())
    print(conn.execute(
        "SELECT id, name, email FROM public.users ORDER BY id LIMIT 2"
    ).fetchall())