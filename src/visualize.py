import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sqlalchemy import text
from .config import engine, PLOTS_DIR


def save_plot(filename):
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / filename, dpi=150)
    plt.close()


def visualize():
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    sample = pd.read_sql(text("SELECT score, body_length FROM comments LIMIT 100000"), engine)
    if sample.empty:
        print("Нет комментариев для графиков")
        return

    plt.figure(figsize=(10, 5))
    plt.hist(sample["score"], bins=50)
    plt.title(f"Распределение score (выборка: {len(sample)})")
    plt.xlabel("Score")
    plt.ylabel("Количество комментариев")
    save_plot("score_distribution.png")

    hourly = pd.read_sql(text("""
        SELECT hour, COUNT(*) AS count FROM comments GROUP BY hour ORDER BY hour
    """), engine)
    hourly = hourly.set_index("hour").reindex(range(24), fill_value=0)
    plt.figure(figsize=(10, 5))
    plt.plot(hourly.index, hourly["count"], marker="o")
    plt.xticks(range(24))
    plt.title("Активность по часам суток (UTC)")
    plt.xlabel("Час")
    plt.ylabel("Количество комментариев")
    save_plot("hourly_activity.png")

    activity = pd.read_sql(text("""
        SELECT day_of_week, hour, COUNT(*) AS count
        FROM comments GROUP BY day_of_week, hour
    """), engine)
    table = activity.pivot(index="day_of_week", columns="hour", values="count")
    table = table.reindex(index=range(7), columns=range(24)).fillna(0)
    plt.figure(figsize=(12, 6))
    sns.heatmap(table, cmap="YlOrRd", yticklabels=["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"])
    plt.title("Активность по дням недели и часам (UTC)")
    plt.xlabel("Час")
    plt.ylabel("День недели")
    save_plot("weekday_hour_heatmap.png")

    plt.figure(figsize=(10, 5))
    plt.scatter(sample["body_length"], sample["score"], s=5, alpha=0.3)
    plt.title(f"Длина комментария и score (выборка: {len(sample)})")
    plt.xlabel("Длина текста")
    plt.ylabel("Score")
    save_plot("length_vs_score_scatter.png")

    top = pd.read_sql(text("""
        SELECT subreddit, COUNT(*) AS count FROM comments
        GROUP BY subreddit ORDER BY count DESC, subreddit LIMIT 10
    """), engine)
    plt.figure(figsize=(12, 6))
    plt.bar(top["subreddit"], top["count"])
    plt.xticks(rotation=45, ha="right")
    plt.title("Топ-10 сабреддитов")
    plt.xlabel("Сабреддит")
    plt.ylabel("Количество комментариев")
    save_plot("top10_subreddits.png")
    print(f"Пять графиков сохранены в {PLOTS_DIR}")


if __name__ == "__main__":
    visualize()
