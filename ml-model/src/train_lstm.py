
from pathlib import Path
import logging
import json

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Input, LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from tensorflow.keras.optimizers import Adam

from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = PROJECT_ROOT / "data" / "processed" / "weather_training.csv"
MODELS_DIR = PROJECT_ROOT / "models"

MODELS_DIR.mkdir(parents=True, exist_ok=True)

FORECAST_HORIZON = 24
SEQUENCE_LENGTH = 24
PURGE_GAP = FORECAST_HORIZON

RANDOM_STATE = 42

EPOCHS = 80
BATCH_SIZE = 64

TARGET_VARIABLES = {
    "temperature_2m": "temperature_lstm.keras",
    "relative_humidity_2m": "humidity_lstm.keras",
    "precipitation": "precipitation_lstm.keras",
    "wind_speed_10m": "wind_speed_lstm.keras",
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

tf.keras.utils.set_random_seed(RANDOM_STATE)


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
# 4. IDENTIFICATION DES FEATURES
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
        and "_target_" not in col
    ]

    if not feature_columns:
        raise ValueError("Aucune feature disponible.")

    return feature_columns


# ============================================================
# 5. DECOUPAGE CHRONOLOGIQUE
# ============================================================

def get_split_boundaries(n):

    train_end = int(n * 0.70)
    val_end = int(n * 0.85)

    # Les bornes de fin sont exclusives.

    train_start = SEQUENCE_LENGTH - 1
    train_stop = train_end - PURGE_GAP

    val_start = train_end
    val_stop = val_end - PURGE_GAP

    test_start = val_end
    test_stop = n

    if (
        train_stop <= train_start
        or val_stop <= val_start
        or test_stop <= test_start
    ):
        raise ValueError(
            "Dataset insuffisant pour le découpage "
            "chronologique avec une purge de 24 heures."
        )

    logger.info(
        "Train targets : [%d, %d)",
        train_start, train_stop
    )

    logger.info(
        "Validation targets : [%d, %d)",
        val_start, val_stop
    )

    logger.info(
        "Test targets : [%d, %d)",
        test_start, test_stop
    )

    return {
        "train": (train_start, train_stop),
        "validation": (val_start, val_stop),
        "test": (test_start, test_stop),
        "train_end": train_end,
    }


# ============================================================
# 6. CREATION DES SEQUENCES D'ENTREE
# ============================================================

def create_input_sequences(X, start_index, end_index):

    sequences = []

    for i in range(start_index, end_index):

        sequence_start = i - SEQUENCE_LENGTH + 1

        sequences.append(
            X[sequence_start:i + 1]
        )

    return np.asarray(
        sequences,
        dtype=np.float32
    )


# ============================================================
# 7. CREATION DES SEQUENCES CIBLES
# ============================================================

def create_target_sequences(y, start_index, end_index):

    return np.asarray(
        y[start_index:end_index],
        dtype=np.float32
    )


# ============================================================
# 8. ARCHITECTURE LSTM
# ============================================================

def create_lstm_model(n_features):

    model = Sequential([
        Input(shape=(SEQUENCE_LENGTH, n_features)),

        LSTM(
            units=64,
            activation="tanh"
        ),

        Dropout(0.2),

        Dense(
            units=32,
            activation="relu"
        ),

        Dense(
            units=FORECAST_HORIZON,
            activation="linear"
        )
    ])

    model.compile(
        optimizer=Adam(learning_rate=0.001),
        loss="mse",
        metrics=["mae"]
    )

    return model


# ============================================================
# 9. EVALUATION
# ============================================================

def evaluate_model(
    model,
    X,
    y_scaled,
    target_scaler,
    dataset_name,
    variable
):

    predictions_scaled = model.predict(
        X,
        verbose=0
    )

    # Retour aux unités météo originales.
    predictions = target_scaler.inverse_transform(
        predictions_scaled
    )

    y_original = target_scaler.inverse_transform(
        y_scaled
    )

    mae = mean_absolute_error(
        y_original,
        predictions
    )

    rmse = np.sqrt(
        mean_squared_error(
            y_original,
            predictions
        )
    )

    r2 = r2_score(
        y_original,
        predictions,
        multioutput="uniform_average"
    )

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
# 10. ENTRAINEMENT
# ============================================================

def train_models():

    df = load_dataset()

    feature_columns = get_feature_columns(df)

    boundaries = get_split_boundaries(len(df))

    train_start, train_stop = boundaries["train"]
    val_start, val_stop = boundaries["validation"]
    test_start, test_stop = boundaries["test"]
    train_end = boundaries["train_end"]

    # --------------------------------------------------------
    # Préparation des features
    # --------------------------------------------------------

    X_raw = df[feature_columns].to_numpy(dtype=np.float32)

    if not np.isfinite(X_raw).all():
        raise ValueError(
            "Les features contiennent des NaN ou des valeurs infinies."
        )

    # Normalisation ajustée uniquement sur le train.
    feature_scaler = MinMaxScaler()

    feature_scaler.fit(
        X_raw[:train_end - PURGE_GAP]
    )

    X_scaled = feature_scaler.transform(
        X_raw
    ).astype(np.float32)

    # Sauvegarder le scaler et l'ordre des features.
    joblib.dump(
        feature_scaler,
        MODELS_DIR / "lstm_feature_scaler.pkl"
    )

    joblib.dump(
        feature_columns,
        MODELS_DIR / "lstm_feature_columns.pkl"
    )

    # Création des séquences d'entrée.
    X_train = create_input_sequences(
        X_scaled, train_start, train_stop
    )

    X_val = create_input_sequences(
        X_scaled, val_start, val_stop
    )

    X_test = create_input_sequences(
        X_scaled, test_start, test_stop
    )

    logger.info("X_train : %s", X_train.shape)
    logger.info("X_val : %s", X_val.shape)
    logger.info("X_test : %s", X_test.shape)

    all_metrics = []

    # --------------------------------------------------------
    # Entraîner un modèle par variable météo
    # --------------------------------------------------------

    for variable, model_filename in TARGET_VARIABLES.items():

        logger.info("=" * 60)
        logger.info("Entraînement LSTM : %s", variable)

        target_columns = [
            f"{variable}_target_{hour}"
            for hour in range(1, FORECAST_HORIZON + 1)
        ]

        y_raw = df[target_columns].to_numpy(dtype=np.float32)

        if not np.isfinite(y_raw).all():
            raise ValueError(
                f"Targets invalides pour {variable}"
            )

        # Normalisation de la cible sur le train uniquement.
        target_scaler = MinMaxScaler()

        target_scaler.fit(
            y_raw[train_start:train_stop].reshape(-1, 1)
        )

        y_scaled = target_scaler.transform(
            y_raw.reshape(-1, 1)
        ).reshape(y_raw.shape).astype(np.float32)

        # Création des cibles par période.
        y_train = create_target_sequences(
            y_scaled, train_start, train_stop
        )

        y_val = create_target_sequences(
            y_scaled, val_start, val_stop
        )

        y_test = create_target_sequences(
            y_scaled, test_start, test_stop
        )

        # Création du modèle.
        model = create_lstm_model(
            n_features=len(feature_columns)
        )

        callbacks = [
            EarlyStopping(
                monitor="val_loss",
                patience=10,
                restore_best_weights=True,
                verbose=1
            ),

            ReduceLROnPlateau(
                monitor="val_loss",
                factor=0.5,
                patience=5,
                min_lr=0.00001,
                verbose=1
            )
        ]

        # Entraînement.
        history = model.fit(
            X_train,
            y_train,
            validation_data=(X_val, y_val),
            epochs=EPOCHS,
            batch_size=BATCH_SIZE,
            shuffle=False,
            callbacks=callbacks,
            verbose=1
        )

        # Évaluation.
        val_metrics = evaluate_model(
            model,
            X_val,
            y_val,
            target_scaler,
            "Validation",
            variable
        )

        test_metrics = evaluate_model(
            model,
            X_test,
            y_test,
            target_scaler,
            "Test",
            variable
        )

        all_metrics.extend([
            val_metrics,
            test_metrics
        ])

        # Sauvegarder le modèle.
        model_path = MODELS_DIR / model_filename

        model.save(model_path)

        # Sauvegarder le scaler de la cible.
        scaler_name = (
            variable.replace("_2m", "")
            + "_lstm_target_scaler.pkl"
        )

        joblib.dump(
            target_scaler,
            MODELS_DIR / scaler_name
        )

        # Sauvegarder l'historique d'entraînement.
        history_name = (
            variable.replace("_2m", "")
            + "_lstm_history.csv"
        )

        pd.DataFrame(history.history).to_csv(
            MODELS_DIR / history_name,
            index=False
        )

        logger.info("Modèle sauvegardé : %s", model_path)

        # Libérer la mémoire.
        del model
        tf.keras.backend.clear_session()

    # --------------------------------------------------------
    # Sauvegarde des métriques
    # --------------------------------------------------------

    metrics_df = pd.DataFrame(all_metrics)

    metrics_path = MODELS_DIR / "lstm_metrics.csv"

    metrics_df.to_csv(
        metrics_path,
        index=False
    )

    metadata = {
        "algorithm": "LSTM",
        "sequence_length": SEQUENCE_LENGTH,
        "forecast_horizon": FORECAST_HORIZON,
        "features_count": len(feature_columns),
        "features": feature_columns,
        "targets": list(TARGET_VARIABLES.keys()),
        "epochs": EPOCHS,
        "batch_size": BATCH_SIZE,
        "random_state": RANDOM_STATE,
        "architecture": {
            "lstm_units": 64,
            "dropout": 0.2,
            "dense_units": 32,
            "output_units": FORECAST_HORIZON
        }
    }

    with open(
        MODELS_DIR / "lstm_metadata.json",
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            metadata,
            f,
            indent=4,
            ensure_ascii=False
        )

    logger.info("=" * 60)
    logger.info("ENTRAINEMENT LSTM TERMINE")
    logger.info("Métriques : %s", metrics_path)
    logger.info("Modèles disponibles dans : %s", MODELS_DIR)


# ============================================================
# 11. POINT D'ENTREE
# ============================================================

if __name__ == "__main__":

    try:
        train_models()

    except Exception as error:
        logger.exception(
            "Erreur pendant l'entraînement : %s",
            error
        )
        raise
