import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL


ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data/raw"
REJECTED_PATH = ROOT / "data/rejected/rejected.csv"
PLOTS_DIR = ROOT / "src/visualizations"
BATCH_SIZE = 50_000

load_dotenv(ROOT / ".env")
engine = create_engine(URL.create(
    "postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST") or "localhost",
    port=int(os.getenv("DB_PORT") or "5432"),
    database=os.getenv("DB_NAME"),
))
