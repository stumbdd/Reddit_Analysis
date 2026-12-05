from src.config import RAW_DIR, REJECTED_PATH
from src.extract import extract
from src.validate import validate
from src.transform import transform
from src.load import create_tables, load_comments, build_aggregates
from src.analytics import run_analytics
from src.visualize import visualize


def main():
    if not list(RAW_DIR.glob("*.parquet")):
        raise FileNotFoundError("Нет данных. Сначала запустите download_data.py")

    create_tables()
    REJECTED_PATH.parent.mkdir(parents=True, exist_ok=True)
    REJECTED_PATH.write_text("id,created_utc,subreddit_name_prefixed,score,body\n", encoding="utf-8")

    for chunk in extract():
        good, bad = validate(chunk)
        bad[["id", "created_utc", "subreddit_name_prefixed", "score", "body"]].to_csv(
            REJECTED_PATH, mode="a", header=False, index=False
        )
        if not good.empty:
            load_comments(transform(good))
        print(f"Прочитано: {len(chunk)}, принято: {len(good)}, отклонено: {len(bad)}")

    build_aggregates()
    run_analytics()
    visualize()


if __name__ == "__main__":
    main()
