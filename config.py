import os
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret-key-before-deployment")
    DATABASE = os.path.join(BASE_DIR, "data", "predictive_maintenance.db")
    DATA_DIR = os.path.join(BASE_DIR, "data")
    MODEL_DIR = os.path.join(BASE_DIR, "models")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
