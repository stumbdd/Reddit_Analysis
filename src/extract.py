import pyarrow.parquet as pq
from .config import RAW_DIR, BATCH_SIZE


def extract():
    for path in sorted(RAW_DIR.glob("*.parquet")):
        print(f"Файл: {path.name}")
        with pq.ParquetFile(path) as file:
            for batch in file.iter_batches(batch_size=BATCH_SIZE):
                yield batch.to_pandas()
