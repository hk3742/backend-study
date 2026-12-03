-- sessions.sql: apply once after users.sql, including on existing study databases.
BEGIN;
CREATE TABLE public.study_sessions (
    token_hash text PRIMARY KEY,
    user_id bigint NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    created_at timestamptz NOT NULL DEFAULT now(),
    last_active_at timestamptz NOT NULL DEFAULT now(),
    expires_at timestamptz NOT NULL
);
ALTER TABLE public.study_sessions ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.study_sessions FROM PUBLIC, anon, authenticated;
COMMIT;
