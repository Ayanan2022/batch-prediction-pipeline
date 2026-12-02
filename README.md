# Practical Task 7 — Batch Prediction Pipeline

A small batch prediction system that simulates a real-world ML pipeline:

1. reads input data from a database (SQLite, Iris dataset),
2. runs a trained ML model (RandomForestClassifier) on it,
3. stores the predictions back into the database,
4. runs automatically on a schedule (Python scheduler or cron, every 5 minutes).

## Project structure

| File | Purpose |
|---|---|
| `config.py` | Paths, feature columns, schedule interval |
| `init_db.py` | Creates the database and tables, loads Iris features into `input_data` |
| `train_model.py` | Trains the model and saves it to `model/model.joblib` |
| `batch_predict.py` | The batch job: DB → model → `predictions` table |
| `scheduler.py` | Runs `batch_predict.py` every N minutes (Python scheduler) |
| `crontab.txt` | Alternative cron schedule (`*/5 * * * *`) |
| `simulate_new_data.py` | Inserts random new rows to simulate new incoming data |

## Database schema

```sql
CREATE TABLE input_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sepal_length REAL NOT NULL,
    sepal_width  REAL NOT NULL,
    petal_length REAL NOT NULL,
    petal_width  REAL NOT NULL
);

CREATE TABLE predictions (
    id INTEGER PRIMARY KEY,              -- same id as in input_data
    prediction TEXT NOT NULL,            -- predicted species
    prediction_timestamp TEXT NOT NULL,  -- UTC, ISO 8601
    FOREIGN KEY (id) REFERENCES input_data (id)
);
```

## How it works

Each run of `batch_predict.py`:

1. connects to `data/pipeline.db`;
2. selects rows from `input_data` that have no row in `predictions` yet (so each run only processes new data);
3. loads `model/model.joblib`;
4. predicts the species for those rows;
5. inserts `id`, `prediction`, `prediction_timestamp` into `predictions`;
6. logs the result to `logs/batch_predict.log`.

## Run it

```bash
pip install -r requirements.txt

python init_db.py          # create DB + load input data
python train_model.py      # train and save the model
python batch_predict.py    # run one batch manually
```

### Scheduling

**Option 1 — Python scheduler** (every 5 minutes, keep the process running):

```bash
python scheduler.py               # default: every 5 minutes
python scheduler.py --interval 10 # every 10 minutes
```

**Option 2 — cron** (Linux/macOS): `crontab -e` and add

```
*/5 * * * * cd /path/to/batch-prediction-pipeline && /usr/bin/python3 batch_predict.py >> logs/cron.log 2>&1
```

To see the schedule in action, add new data while the scheduler is running:

```bash
python simulate_new_data.py 5
```

The next scheduled run will predict only these 5 new rows.

## Example output

```
[INFO] Scheduler started: running batch job every 5 minutes
[INFO] Batch job started
[INFO] Wrote 150 predictions
[INFO] Batch job started
[INFO] No new rows to predict
[INFO] Batch job started
[INFO] Wrote 5 predictions
```

Check the results:

```bash
sqlite3 data/pipeline.db "SELECT * FROM predictions ORDER BY id DESC LIMIT 5;"
```
