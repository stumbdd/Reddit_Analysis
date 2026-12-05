import pandas as pd
from sqlalchemy import text
from .config import engine


QUERIES = {
    "Час пик для каждого сабреддита": """
        WITH hourly_activity AS (
            SELECT subreddit, hour, COUNT(*) AS comment_count
            FROM comments
            GROUP BY subreddit, hour
        ), ranked_hours AS (
            SELECT subreddit, hour, comment_count,
                   DENSE_RANK() OVER (
                       PARTITION BY subreddit ORDER BY comment_count DESC
                   ) AS activity_rank
            FROM hourly_activity
        )
        SELECT subreddit, hour, comment_count
        FROM ranked_hours
        WHERE activity_rank = 1
        ORDER BY subreddit, hour;
        """,
    "Топ-10 самых залайканных комментариев": """
        SELECT id, author, subreddit, score, body
        FROM comments
        WHERE score IS NOT NULL
        ORDER BY score DESC, id
        LIMIT 10;
        """,
    "Топ-20 самых активных авторов с анализом по времени": """
        SELECT author,
               COUNT(*) AS total_comments,
               COUNT(DISTINCT DATE(created_at)) AS active_days,
               COUNT(*)::numeric / NULLIF(COUNT(DISTINCT DATE(created_at)), 0)
                   AS avg_comments_per_day
        FROM comments
        WHERE author IS NOT NULL AND author != '[deleted]'
        GROUP BY author
        ORDER BY total_comments DESC, author
        LIMIT 20;
        """,
    "Топ-20 самых обсуждаемых тредов": """
        SELECT link_id, subreddit, COUNT(*) AS comment_count
        FROM comments
        WHERE link_id IS NOT NULL
        GROUP BY link_id, subreddit
        ORDER BY comment_count DESC, link_id, subreddit
        LIMIT 20;
        """,
    "Средний score по дням недели (0 — понедельник)": """
        SELECT day_of_week, AVG(score) AS avg_score, COUNT(*) AS comment_count
        FROM comments
        WHERE score IS NOT NULL
        GROUP BY day_of_week
        ORDER BY day_of_week;
        """,
    "Долгоживущие треды": """
        SELECT link_id, subreddit,
               EXTRACT(EPOCH FROM (MAX(created_at) - MIN(created_at))) / 3600
                   AS duration_hours,
               COUNT(*) AS comment_count
        FROM comments
        WHERE link_id IS NOT NULL
        GROUP BY link_id, subreddit
        ORDER BY duration_hours DESC, link_id, subreddit
        LIMIT 10;
        """,
    "Пользователи с наибольшим числом комментариев": """
        SELECT author, COUNT(*) AS comment_count
        FROM comments
        WHERE author IS NOT NULL AND author != '[deleted]'
        GROUP BY author
        ORDER BY comment_count DESC, author
        LIMIT 10;
        """,
}


def run_analytics():
    for title, query in QUERIES.items():
        result = pd.read_sql(text(query), engine)
        print(f"\n{title}")
        print(result.to_string(index=False, max_colwidth=80))


if __name__ == "__main__":
    run_analytics()
