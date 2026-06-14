import os


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "model")
REPORT_DIR = os.path.join(BASE_DIR, "reports", "generated_reports")

DATA_PATH = os.path.join(DATA_DIR, "risk_dataset.csv")
MODEL_PATH = os.path.join(MODEL_DIR, "risk_model.pkl")
METRICS_PATH = os.path.join(MODEL_DIR, "model_metrics.json")
DB_PATH = os.path.join(BASE_DIR, "scans.db")