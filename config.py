"""Shared configuration for the batch prediction pipeline."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "data" / "pipeline.db"
MODEL_PATH = BASE_DIR / "model" / "model.joblib"
LOG_PATH = BASE_DIR / "logs" / "batch_predict.log"

# Feature columns stored in input_data (Iris dataset)
FEATURE_COLUMNS = ["sepal_length", "sepal_width", "petal_length", "petal_width"]

# How often the scheduler runs the batch job (minutes)
SCHEDULE_INTERVAL_MINUTES = 5
