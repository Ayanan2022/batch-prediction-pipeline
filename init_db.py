"""Create the SQLite database with tables `input_data` and `predictions`
and fill `input_data` with the Iris dataset features."""
import sqlite3

from sklearn.datasets import load_iris

from config import DB_PATH, FEATURE_COLUMNS


def create_tables(conn: sqlite3.Connection) -> None:
    feature_cols_sql = ",\n            ".join(f"{c} REAL NOT NULL" for c in FEATURE_COLUMNS)
    conn.executescript(f"""
        CREATE TABLE IF NOT EXISTS input_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            {feature_cols_sql}
        );

        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY,
            prediction TEXT NOT NULL,
            prediction_timestamp TEXT NOT NULL,
            FOREIGN KEY (id) REFERENCES input_data (id)
        );
    """)


def load_input_data(conn: sqlite3.Connection) -> int:
    (count,) = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()
    if count > 0:
        print(f"input_data already has {count} rows, skipping load.")
        return 0

    iris = load_iris()
    placeholders = ", ".join("?" for _ in FEATURE_COLUMNS)
    conn.executemany(
        f"INSERT INTO input_data ({', '.join(FEATURE_COLUMNS)}) VALUES ({placeholders})",
        [tuple(float(v) for v in row) for row in iris.data],
    )
    return len(iris.data)


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        create_tables(conn)
        inserted = load_input_data(conn)
    print(f"Database ready at {DB_PATH} (inserted {inserted} rows into input_data).")


if __name__ == "__main__":
    main()
