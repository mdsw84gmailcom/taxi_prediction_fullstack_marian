from pathlib import Path

DATA_PATH = Path(__file__).parents[1] / "data"
TAXI_CSV_PATH = DATA_PATH / "taxi_trip_pricing.csv"
TAXI_CLEAN_CSV_PATH = DATA_PATH / "taxi_trip_pricing_clean.csv"

MODEL_PATH = Path(__file__).parents[1] / "model_development" / "taxi_price_model.joblib"
