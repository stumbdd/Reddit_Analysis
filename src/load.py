from sqlalchemy import text
from .config import engine


def create_tables():
    with engine.begin() as conn:
        conn.execute(text("""
CREATE TABLE IF NOT EXISTS comments (
    id              VARCHAR(20) PRIMARY KEY,
    author          VARCHAR(64),
    subreddit       VARCHAR(64),
    link_id         VARCHAR(20),
    parent_id       VARCHAR(20),
    body            TEXT,
    body_length     INTEGER,
    length_category VARCHAR(10),
    score           INTEGER,
    created_at      TIMESTAMP,
    hour            SMALLINT,
    day_of_week     SMALLINT,
    month           SMALLINT,
    year            SMALLINT,
    is_archived     BOOLEAN,
    is_deleted      BOOLEAN,
    is_edited       BOOLEAN
);
CREATE TABLE IF NOT EXISTS threads (
    link_id          TEXT PRIMARY KEY,
    subreddit        TEXT,
    comments_count   INTEGER,
    unique_authors   INTEGER,
    avg_score        DOUBLE PRECISION,
    total_score      BIGINT,
    first_comment_at TIMESTAMP,
    last_comment_at  TIMESTAMP,
    span_hours       DOUBLE PRECISION
);
CREATE TABLE IF NOT EXISTS user_activity (
    author           TEXT PRIMARY KEY,
    comments_count   INTEGER,
    subreddits_count INTEGER,
    avg_score        DOUBLE PRECISION,
    total_score      BIGINT,
    edited_count     INTEGER,
    deleted_count    INTEGER,
    first_seen_at    TIMESTAMP,
    last_seen_at     TIMESTAMP
);
"""))


def load_comments(df):
    rows = df.astype(object).where(df.notna(), None).to_dict("records")
    query = text("""
        INSERT INTO comments (
            id, author, subreddit, link_id, parent_id, body, body_length,
            length_category, score, created_at, hour, day_of_week, month,
            year, is_archived, is_deleted, is_edited
        ) VALUES (
            :id, :author, :subreddit, :link_id, :parent_id, :body, :body_length,
            :length_category, :score, :created_at, :hour, :day_of_week, :month,
            :year, :is_archived, :is_deleted, :is_edited
        ) ON CONFLICT (id) DO NOTHING;
    """)
    with engine.begin() as conn:
        conn.execute(query, rows)


def build_aggregates():
    with engine.begin() as conn:
        conn.execute(text("""
TRUNCATE threads, user_activity;

INSERT INTO threads
SELECT link_id,
       MIN(subreddit),
       COUNT(*), COUNT(DISTINCT author), AVG(score), SUM(score),
       MIN(created_at), MAX(created_at),
       EXTRACT(EPOCH FROM (MAX(created_at) - MIN(created_at))) / 3600
FROM comments
WHERE link_id IS NOT NULL
GROUP BY link_id;

INSERT INTO user_activity
SELECT author,
       COUNT(*), COUNT(DISTINCT subreddit), AVG(score), SUM(score),
       SUM(is_edited::int), SUM(is_deleted::int),
       MIN(created_at), MAX(created_at)
FROM comments
WHERE author IS NOT NULL
GROUP BY author;
"""))
