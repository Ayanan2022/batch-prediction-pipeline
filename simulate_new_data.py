"""Insert a few random new rows into input_data to simulate new data arriving
between scheduled runs."""
import random
import sqlite3
import sys

from config import DB_PATH, FEATURE_COLUMNS

RANGES = {
    "sepal_length": (4.3, 7.9),
    "sepal_width": (2.0, 4.4),
    "petal_length": (1.0, 6.9),
    "petal_width": (0.1, 2.5),
}


def main(n: int = 5) -> None:
    rows = [
        tuple(round(random.uniform(*RANGES[c]), 1) for c in FEATURE_COLUMNS)
        for _ in range(n)
    ]
    placeholders = ", ".join("?" for _ in FEATURE_COLUMNS)
    with sqlite3.connect(DB_PATH) as conn:
        conn.executemany(
            f"INSERT INTO input_data ({', '.join(FEATURE_COLUMNS)}) VALUES ({placeholders})",
            rows,
        )
    print(f"Inserted {n} new rows into input_data")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
