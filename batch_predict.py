"""Batch prediction job.

1. connects to the database
2. reads input rows that do not have a prediction yet
3. loads the trained model
4. generates predictions
5. writes results into the `predictions` table
"""
import logging
import sqlite3
from datetime import datetime, timezone

import joblib
import pandas as pd

from config import DB_PATH, FEATURE_COLUMNS, LOG_PATH, MODEL_PATH

LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.FileHandler(LOG_PATH), logging.StreamHandler()],
)
log = logging.getLogger("batch_predict")


def read_new_input(conn: sqlite3.Connection) -> pd.DataFrame:
    query = f"""
        SELECT i.id, {', '.join('i.' + c for c in FEATURE_COLUMNS)}
        FROM input_data AS i
        LEFT JOIN predictions AS p ON p.id = i.id
        WHERE p.id IS NULL
        ORDER BY i.id
    """
    return pd.read_sql_query(query, conn)


def write_predictions(conn: sqlite3.Connection, ids, preds) -> None:
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    conn.executemany(
        "INSERT OR REPLACE INTO predictions (id, prediction, prediction_timestamp) VALUES (?, ?, ?)",
        [(int(i), str(p), ts) for i, p in zip(ids, preds)],
    )
    conn.commit()


def run_batch() -> int:
    log.info("Batch job started")
    try:
        with sqlite3.connect(DB_PATH) as conn:
            df = read_new_input(conn)
            if df.empty:
                log.info("No new rows to predict")
                return 0

            model = joblib.load(MODEL_PATH)
            preds = model.predict(df[FEATURE_COLUMNS])
            write_predictions(conn, df["id"], preds)

        log.info("Wrote %d predictions", len(preds))
        return len(preds)
    except Exception:
        log.exception("Batch job failed")
        raise


if __name__ == "__main__":
    run_batch()
