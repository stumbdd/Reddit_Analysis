import pandas as pd


def validate(chunk):
    df = chunk.astype("string")
    score = pd.to_numeric(df["score"], errors="coerce")
    timestamp = pd.to_numeric(df["created_utc"], errors="coerce")
    dates = pd.to_datetime(timestamp, unit="s", utc=True, errors="coerce")

    valid = df["id"].notna() & df["id"].str.strip().ne("")
    valid &= df["subreddit_name_prefixed"].notna() & df["subreddit_name_prefixed"].str.strip().ne("")
    valid &= df["body"].notna() & df["body"].str.strip().ne("")
    valid &= score.notna() & score.mod(1).eq(0) & score.between(-2147483648, 2147483647)
    valid &= timestamp.gt(0) & timestamp.mod(1).eq(0) & dates.notna()
    valid &= dates.le(pd.Timestamp.now(tz="UTC"))
    valid = valid.fillna(False)

    good = df[valid].copy()
    good["score"] = score[valid].astype("int64")
    return good, df[~valid]
