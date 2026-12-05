import pandas as pd


def transform(df):
    result = df[["id", "author", "link_id", "parent_id", "body", "score"]].copy()
    result["subreddit"] = df["subreddit_name_prefixed"].str.removeprefix("r/")
    for column in ["id", "author", "link_id", "parent_id", "body", "subreddit"]:
        result[column] = result[column].str.replace("\x00", "", regex=False)

    result["created_at"] = pd.to_datetime(
        pd.to_numeric(df["created_utc"]), unit="s", utc=True
    ).dt.tz_localize(None)
    result["hour"] = result["created_at"].dt.hour
    result["day_of_week"] = result["created_at"].dt.dayofweek
    result["month"] = result["created_at"].dt.month
    result["year"] = result["created_at"].dt.year

    result["body_length"] = result["body"].str.len()
    result["length_category"] = "medium"
    result.loc[result["body_length"] < 100, "length_category"] = "short"
    result.loc[result["body_length"] > 500, "length_category"] = "long"

    result["is_archived"] = df["archived"].str.lower().eq("true").fillna(False)
    result["is_deleted"] = df["author"].eq("[deleted]").fillna(False)
    edited = pd.to_numeric(df["edited"], errors="coerce").fillna(0)
    result["is_edited"] = edited.gt(0) | df["edited"].str.lower().eq("true").fillna(False)
    return result
