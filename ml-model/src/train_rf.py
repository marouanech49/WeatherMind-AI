
from pathlib import Path
import logging
import joblib
import json

import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = PROJECT_ROOT / "data" / "processed" / "weather_training.csv"
MODELS_DIR = PROJECT_ROOT / "models"

MODELS_DIR.mkdir(parents=True, exist_ok=True)

FORECAST_HORIZON = 24
PURGE_GAP = FORECAST_HORIZON

RANDOM_STATE = 42

TARGET_VARIABLES = {
    "temperature_2m": "temperature_rf.pkl",
    "relative_humidity_2m": "humidity_rf.pkl",
    "precipitation": "precipitation_rf.pkl",
    "wind_speed_10m": "wind_speed_rf.pkl",
}

EXCLUDED_COLUMNS = [
    "time",
    "city",
    "country",
    "season",
    "latitude",
    "longitude",
]


# ============================================================
# 2. LOGGING
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# ============================================================
# 3. CHARGEMENT DU DATASET
# ============================================================

def load_dataset():

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset introuvable : {DATA_FILE}\n"
            "Exécute d'abord prepare_dataset.py"
        )

    df = pd.read_csv(DATA_FILE)

    if "time" not in df.columns:
        raise ValueError("La colonne 'time' est absente.")

    df["time"] = pd.to_datetime(df["time"], errors="coerce")

    df = (
        df.dropna(subset=["time"])
          .sort_values("time")
          .drop_duplicates(subset=["time"])
          .reset_index(drop=True)
    )

    if df.empty:
        raise ValueError("Le dataset est vide.")

    logger.info("Dataset chargé : %d lignes", len(df))

    return df


# ============================================================
# 4. IDENTIFICATION DES FEATURES ET TARGETS
# ============================================================

def get_feature_columns(df):

    target_columns = [
        f"{variable}_target_{hour}"
        for variable in TARGET_VARIABLES
        for hour in range(1, FORECAST_HORIZON + 1)
    ]

    missing_targets = [
        col for col in target_columns if col not in df.columns
    ]

    if missing_targets:
        raise ValueError(
            f"Colonnes cibles manquantes : {missing_targets[:5]}"
        )

    feature_columns = [
        col for col in df.columns
        if col not in EXCLUDED_COLUMNS
        and not col.endswith("_target_" + str(1))
        and "_target_" not in col
    ]

    if not feature_columns:
        raise ValueError("Aucune feature disponible.")

    return feature_columns


# ============================================================
# 5. DIVISION CHRONOLOGIQUE DES DONNEES
# ============================================================

def split_dataset(df):

    n = len(df)

    train_end = int(n * 0.70)
    val_end = int(n * 0.85)

    # On retire 24 lignes avant chaque frontière.
    # Les cibles des lignes précédentes ne débordent
    # donc pas sur la période suivante.

    train_df = df.iloc[:train_end - PURGE_GAP].copy()

    val_df = df.iloc[train_end:val_end - PURGE_GAP].copy()

    test_df = df.iloc[val_end:].copy()

    if min(len(train_df), len(val_df), len(test_df)) == 0:
        raise ValueError(
            "Dataset insuffisant pour effectuer le split 70/15/15 "
            "avec une période de purge de 24 heures."
        )

    logger.info("Train : %d lignes", len(train_df))
    logger.info("Validation : %d lignes", len(val_df))
    logger.info("Test : %d lignes", len(test_df))

    return train_df, val_df, test_df


# ============================================================
# 6. EVALUATION
# ============================================================

def evaluate_model(model, X, y, dataset_name, variable):

    predictions = model.predict(X)

    mae = mean_absolute_error(y, predictions)
    rmse = np.sqrt(mean_squared_error(y, predictions))
    r2 = r2_score(y, predictions, multioutput="uniform_average")

    logger.info(
        "%s | %s | MAE: %.4f | RMSE: %.4f | R2: %.4f",
        dataset_name,
        variable,
        mae,
        rmse,
        r2
    )

    return {
        "dataset": dataset_name,
        "variable": variable,
        "MAE": float(mae),
        "RMSE": float(rmse),
        "R2": float(r2),
    }


# ============================================================
# 7. ENTRAINEMENT DES MODELES
# ============================================================

def train_models():

    df = load_dataset()

    feature_columns = get_feature_columns(df)

    train_df, val_df, test_df = split_dataset(df)

    # Sauvegarder l'ordre exact des features pour predict.py
    joblib.dump(
        feature_columns,
        MODELS_DIR / "feature_columns.pkl"
    )

    X_train = train_df[feature_columns]
    X_val = val_df[feature_columns]
    X_test = test_df[feature_columns]

    if not all(
        np.isfinite(X).all().all()
        for X in [X_train, X_val, X_test]
    ):
        raise ValueError("Les features contiennent des valeurs NaN ou infinies.")

    all_metrics = []

    for variable, model_filename in TARGET_VARIABLES.items():

        logger.info("=" * 60)
        logger.info("Entraînement : %s", variable)

        target_columns = [
            f"{variable}_target_{hour}"
            for hour in range(1, FORECAST_HORIZON + 1)
        ]

        y_train = train_df[target_columns]
        y_val = val_df[target_columns]
        y_test = test_df[target_columns]

        if not all(
            np.isfinite(y).all().all()
            for y in [y_train, y_val, y_test]
        ):
            raise ValueError(
                f"Valeurs NaN ou infinies dans les targets de {variable}"
            )

        model = RandomForestRegressor(
            n_estimators=150,
            max_depth=15,
            min_samples_leaf=2,
            n_jobs=-1,
            random_state=RANDOM_STATE
        )

        # Entraînement
        model.fit(X_train, y_train)

        # Évaluation
        val_metrics = evaluate_model(
            model, X_val, y_val, "Validation", variable
        )

        test_metrics = evaluate_model(
            model, X_test, y_test, "Test", variable
        )

        all_metrics.extend([val_metrics, test_metrics])

        # Sauvegarde du modèle
        model_path = MODELS_DIR / model_filename

        joblib.dump(model, model_path)

        logger.info("Modèle sauvegardé : %s", model_path)

    # ========================================================
    # 8. SAUVEGARDE DES METRIQUES
    # ========================================================

    metrics_df = pd.DataFrame(all_metrics)

    metrics_path = MODELS_DIR / "rf_metrics.csv"

    metrics_df.to_csv(metrics_path, index=False)

    metadata = {
        "algorithm": "RandomForestRegressor",
        "forecast_horizon": FORECAST_HORIZON,
        "features_count": len(feature_columns),
        "features": feature_columns,
        "targets": list(TARGET_VARIABLES.keys()),
        "random_state": RANDOM_STATE,
        "parameters": {
            "n_estimators": 150,
            "max_depth": 15,
            "min_samples_leaf": 2,
            "n_jobs": -1
        }
    }

    with open(MODELS_DIR / "rf_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=4, ensure_ascii=False)

    logger.info("=" * 60)
    logger.info("ENTRAINEMENT TERMINE")
    logger.info("Métriques : %s", metrics_path)
    logger.info("Modèles disponibles dans : %s", MODELS_DIR)


# ============================================================
# 9. POINT D'ENTREE
# ============================================================

if __name__ == "__main__":

    try:
        train_models()

    except Exception as error:
        logger.exception("Erreur pendant l'entraînement : %s", error)
        raise
