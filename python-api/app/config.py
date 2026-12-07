
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


# ============================================================
# 1. CHEMINS DU PROJET
# ============================================================

# Racine du projet WeatherMind-AI
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Dossier contenant les modèles ML
ML_MODEL_DIR = PROJECT_ROOT / "ml-model"

# Dossier des modèles entraînés
MODELS_DIR = ML_MODEL_DIR / "models"

# Dataset contenant les dernières observations météo
DATA_DIR = ML_MODEL_DIR / "data" / "processed"

DATA_FILE = DATA_DIR / "weather_features.csv"

# Dossier des rapports
REPORTS_DIR = ML_MODEL_DIR / "reports"


# ============================================================
# 2. CONFIGURATION DE L'API
# ============================================================

class Settings(BaseSettings):

    APP_NAME: str = "WeatherMind AI API"

    APP_VERSION: str = "1.0.0"

    APP_DESCRIPTION: str = (
        "API de prédiction météorologique utilisant "
        "Random Forest, XGBoost et LSTM."
    )

    API_PREFIX: str = "/api/v1"

    HOST: str = "127.0.0.1"

    PORT: int = 8000

    DEBUG: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


# ============================================================
# 3. PARAMETRES METEOROLOGIQUES
# ============================================================

FORECAST_HORIZON = 24

SEQUENCE_LENGTH = 24

CITY = "Fes"

COUNTRY = "Morocco"

TIMEZONE = "Africa/Casablanca"

TARGET_VARIABLES = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
]


# ============================================================
# 4. NOMS DES MODELES ET DES SCALERS
# ============================================================


MODEL_FILES = {
    "temperature_2m": {
        "rf": MODELS_DIR / "temperature_rf.pkl",
        "xgb": MODELS_DIR / "temperature_xgb.pkl",
        "lstm": MODELS_DIR / "temperature_lstm.keras",
        "scaler": MODELS_DIR / "temperature_lstm_target_scaler.pkl",
    },

    "relative_humidity_2m": {
        "rf": MODELS_DIR / "humidity_rf.pkl",
        "xgb": MODELS_DIR / "humidity_xgb.pkl",
        "lstm": MODELS_DIR / "humidity_lstm.keras",
        "scaler": MODELS_DIR / "relative_humidity_lstm_target_scaler.pkl",
    },

    "precipitation": {
        "rf": MODELS_DIR / "precipitation_rf.pkl",
        "xgb": MODELS_DIR / "precipitation_xgb.pkl",
        "lstm": MODELS_DIR / "precipitation_lstm.keras",
        "scaler": MODELS_DIR / "precipitation_lstm_target_scaler.pkl",
    },

    "wind_speed_10m": {
        "rf": MODELS_DIR / "wind_speed_rf.pkl",
        "xgb": MODELS_DIR / "wind_speed_xgb.pkl",
        "lstm": MODELS_DIR / "wind_speed_lstm.keras",
        "scaler": MODELS_DIR / "wind_speed_10m_lstm_target_scaler.pkl",
    },
}



# ============================================================
# 5. FICHIERS DE CONFIGURATION DES FEATURES
# ============================================================

RF_XGB_FEATURES_FILE = (
    MODELS_DIR / "feature_columns.pkl"
)

LSTM_FEATURES_FILE = (
    MODELS_DIR / "lstm_feature_columns.pkl"
)

LSTM_FEATURE_SCALER_FILE = (
    MODELS_DIR / "lstm_feature_scaler.pkl"
)


# ============================================================
# 6. INSTANCE DE CONFIGURATION
# ============================================================

settings = Settings()
