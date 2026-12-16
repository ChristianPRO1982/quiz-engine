CREATE SCHEMA IF NOT EXISTS livequiz_v2;

CREATE TABLE IF NOT EXISTS livequiz_v2.results (
    session_id uuid PRIMARY KEY,
    code text NOT NULL,
    players jsonb NOT NULL CHECK (jsonb_typeof(players) = 'array'),
    finished_at timestamptz NOT NULL DEFAULT now()
);
