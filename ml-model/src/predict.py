
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = PROJECT_ROOT / "data" / "processed" / "weather_features.csv"
MODELS_DIR = PROJECT_ROOT / "models"
OUTPUT_DIR = PROJECT_ROOT / "reports"

FORECAST_HORIZON = 24
SEQUENCE_LENGTH = 24

# Les heures du dataset sont en heure locale de Fes (timezone de collect_data.py).
TIMEZONE = "Africa/Casablanca"

# Au-dela de cet age, la derniere observation est consideree comme perimee.
MAX_DATA_AGE_HOURS = 6

TARGET_VARIABLES = {
    "temperature_2m": {
        "rf": "temperature_rf.pkl",
        "xgb": "temperature_xgb.pkl",
        "lstm": "temperature_lstm.keras",
        "lstm_scaler": "temperature_lstm_target_scaler.pkl",
    },
    "relative_humidity_2m": {
        "rf": "humidity_rf.pkl",
        "xgb": "humidity_xgb.pkl",
        "lstm": "humidity_lstm.keras",
        "lstm_scaler": "relative_humidity_lstm_target_scaler.pkl",
    },
    "precipitation": {
        "rf": "precipitation_rf.pkl",
        "xgb": "precipitation_xgb.pkl",
        "lstm": "precipitation_lstm.keras",
        "lstm_scaler": "precipitation_lstm_target_scaler.pkl",
    },
    "wind_speed_10m": {
        "rf": "wind_speed_rf.pkl",
        "xgb": "wind_speed_xgb.pkl",
        "lstm": "wind_speed_lstm.keras",
        # Nom corrigé selon train_lstm.py
        "lstm_scaler": "wind_speed_10m_lstm_target_scaler.pkl",
    },
}


# ============================================================
# 2. VERIFICATION DES FICHIERS
# ============================================================

def check_files(files):
    """Vérifie l'existence des fichiers nécessaires."""

    missing_files = [
        file for file in files
        if not file.exists()
    ]

    if missing_files:
        details = "\n".join(str(file) for file in missing_files)

        raise FileNotFoundError(
            "Les fichiers suivants sont introuvables :\n"
            f"{details}"
        )


# ============================================================
# 3. CHARGEMENT DES DONNEES
# ============================================================

def load_latest_data():
    """Charge les dernières données météorologiques."""

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset introuvable : {DATA_FILE}\n"
            "Exécute d'abord preprocessing.py et "
            "feature_engineering.py."
        )

    df = pd.read_csv(DATA_FILE)

    if "time" not in df.columns:
        raise ValueError(
            "La colonne 'time' est absente du dataset."
        )

    df["time"] = pd.to_datetime(
        df["time"],
        errors="coerce"
    )

    df = (
        df.dropna(subset=["time"])
        .sort_values("time")
        .drop_duplicates(subset=["time"])
        .reset_index(drop=True)
    )

    if len(df) < SEQUENCE_LENGTH:
        raise ValueError(
            f"Il faut au moins {SEQUENCE_LENGTH} lignes "
            "pour effectuer une prédiction."
        )

    # Vérification de la continuité horaire.
    last_times = df["time"].tail(SEQUENCE_LENGTH)
    differences = last_times.diff().dropna()

    if not (differences == pd.Timedelta(hours=1)).all():
        raise ValueError(
            "Les 24 dernières observations ne sont pas "
            "continues avec un intervalle exact d'une heure."
        )

    return df


def warn_if_stale(df):
    """Avertit si la derniere observation est trop ancienne.

    Les previsions partent toujours de la derniere ligne du dataset :
    si le dataset n'est pas mis a jour, elles decrivent le passe.
    """

    last_time = df["time"].iloc[-1]

    now = pd.Timestamp.now(tz=TIMEZONE).tz_localize(None)

    age_hours = (now - last_time) / pd.Timedelta(hours=1)

    if age_hours > MAX_DATA_AGE_HOURS:
        print(
            "\n" + "!" * 65 + "\n"
            f"ATTENTION : la derniere observation date de {last_time} "
            f"(il y a {age_hours:.1f} h).\n"
            "Les previsions partent de cette date, pas de maintenant.\n"
            "Lance : python src/run_pipeline.py\n"
            + "!" * 65
        )

    return age_hours


# ============================================================
# 4. CHARGEMENT DES MODELES RANDOM FOREST ET XGBOOST
# ============================================================

def load_tree_models():
    """Charge les modèles RF et XGBoost."""

    required_files = [
        MODELS_DIR / "feature_columns.pkl"
    ]

    for config in TARGET_VARIABLES.values():
        required_files.extend([
            MODELS_DIR / config["rf"],
            MODELS_DIR / config["xgb"],
        ])

    check_files(required_files)

    feature_columns = joblib.load(
        MODELS_DIR / "feature_columns.pkl"
    )

    rf_models = {}
    xgb_models = {}

    for variable, config in TARGET_VARIABLES.items():

        rf_models[variable] = joblib.load(
            MODELS_DIR / config["rf"]
        )

        xgb_models[variable] = joblib.load(
            MODELS_DIR / config["xgb"]
        )

    return feature_columns, rf_models, xgb_models


# ============================================================
# 5. CHARGEMENT DES MODELES LSTM
# ============================================================

def load_lstm_models():
    """Charge les modèles LSTM et leurs scalers."""

    required_files = [
        MODELS_DIR / "lstm_feature_columns.pkl",
        MODELS_DIR / "lstm_feature_scaler.pkl",
    ]

    for config in TARGET_VARIABLES.values():
        required_files.extend([
            MODELS_DIR / config["lstm"],
            MODELS_DIR / config["lstm_scaler"],
        ])

    check_files(required_files)

    feature_columns = joblib.load(
        MODELS_DIR / "lstm_feature_columns.pkl"
    )

    feature_scaler = joblib.load(
        MODELS_DIR / "lstm_feature_scaler.pkl"
    )

    lstm_models = {}
    target_scalers = {}

    for variable, config in TARGET_VARIABLES.items():

        print(f"  Chargement LSTM : {variable}")

        lstm_models[variable] = tf.keras.models.load_model(
            MODELS_DIR / config["lstm"]
        )

        target_scalers[variable] = joblib.load(
            MODELS_DIR / config["lstm_scaler"]
        )

    return (
        feature_columns,
        feature_scaler,
        lstm_models,
        target_scalers,
    )


# ============================================================
# 6. PREPARATION DES FEATURES
# ============================================================

def prepare_tree_input(df, feature_columns):
    """Prépare les données pour RF et XGBoost."""

    missing_columns = [
        col for col in feature_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Features manquantes pour RF/XGBoost : "
            f"{missing_columns}"
        )

    latest_row = df[feature_columns].tail(1).copy()

    latest_row = latest_row.apply(
        pd.to_numeric,
        errors="coerce"
    )

    if latest_row.isnull().any().any():
        raise ValueError(
            "La dernière observation contient des valeurs "
            "manquantes ou non numériques."
        )

    return latest_row


def prepare_lstm_input(
    df,
    feature_columns,
    feature_scaler
):
    """Prépare les 24 dernières observations pour le LSTM."""

    missing_columns = [
        col for col in feature_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Features manquantes pour LSTM : {missing_columns}"
        )

    last_sequence = df[feature_columns].tail(
        SEQUENCE_LENGTH
    ).copy()

    last_sequence = last_sequence.apply(
        pd.to_numeric,
        errors="coerce"
    )

    if last_sequence.isnull().any().any():
        raise ValueError(
            "La séquence LSTM contient des valeurs "
            "manquantes ou non numériques."
        )

    if len(feature_columns) != feature_scaler.n_features_in_:
        raise ValueError(
            "Le nombre de features ne correspond pas "
            "au scaler LSTM."
        )

    scaled_sequence = feature_scaler.transform(
        last_sequence
    )

    # Forme : (1, 24, nombre_de_features)
    return np.expand_dims(
        scaled_sequence,
        axis=0
    )


# ============================================================
# 7. POST-TRAITEMENT
# ============================================================

def apply_physical_constraints(variable, predictions):
    """Applique des limites physiques simples."""

    predictions = np.asarray(
        predictions,
        dtype=float
    )

    if not np.isfinite(predictions).all():
        raise ValueError(
            f"Prédictions non finies détectées pour {variable}."
        )

    if variable == "relative_humidity_2m":
        predictions = np.clip(predictions, 0, 100)

    elif variable in ["precipitation", "wind_speed_10m"]:
        predictions = np.maximum(predictions, 0)

    return predictions


# ============================================================
# 8. PREDICTION RANDOM FOREST
# ============================================================

def predict_random_forest(tree_input, rf_models):

    results = {}

    for variable, model in rf_models.items():

        predictions = model.predict(tree_input)

        predictions = np.asarray(
            predictions
        ).reshape(-1)

        if len(predictions) != FORECAST_HORIZON:
            raise ValueError(
                f"RF : nombre de prédictions incorrect "
                f"pour {variable} : {len(predictions)}"
            )

        results[variable] = apply_physical_constraints(
            variable,
            predictions
        )

    return results


# ============================================================
# 9. PREDICTION XGBOOST
# ============================================================

def predict_xgboost(tree_input, xgb_models):

    results = {}

    for variable, model in xgb_models.items():

        predictions = model.predict(tree_input)

        predictions = np.asarray(
            predictions
        ).reshape(-1)

        if len(predictions) != FORECAST_HORIZON:
            raise ValueError(
                f"XGBoost : nombre de prédictions incorrect "
                f"pour {variable} : {len(predictions)}"
            )

        results[variable] = apply_physical_constraints(
            variable,
            predictions
        )

    return results


# ============================================================
# 10. PREDICTION LSTM
# ============================================================

def predict_lstm(
    lstm_input,
    lstm_models,
    target_scalers
):

    results = {}

    for variable, model in lstm_models.items():

        scaled_predictions = model.predict(
            lstm_input,
            verbose=0
        )

        scaled_predictions = np.asarray(
            scaled_predictions
        )

        # Vérification de la sortie du réseau.
        if scaled_predictions.size != FORECAST_HORIZON:
            raise ValueError(
                f"LSTM : sortie incorrecte pour {variable}. "
                f"Forme obtenue : {scaled_predictions.shape}"
            )

        scaled_predictions = scaled_predictions.reshape(
            FORECAST_HORIZON, 1
        )

        # Inversion de la normalisation.
        predictions = target_scalers[variable].inverse_transform(
            scaled_predictions
        ).reshape(-1)

        results[variable] = apply_physical_constraints(
            variable,
            predictions
        )

    return results


# ============================================================
# 11. CREATION ET SAUVEGARDE DU RAPPORT
# ============================================================

def save_predictions(
    df,
    rf_results,
    xgb_results,
    lstm_results
):
    """Enregistre les prévisions des trois modèles."""

    last_observation_time = df["time"].iloc[-1]

    forecast_times = pd.date_range(
        start=last_observation_time + pd.Timedelta(hours=1),
        periods=FORECAST_HORIZON,
        freq="h"
    )

    all_results = []

    model_results = {
        "Random Forest": rf_results,
        "XGBoost": xgb_results,
        "LSTM": lstm_results,
    }

    for model_name, results in model_results.items():

        for variable, predictions in results.items():

            if len(predictions) != FORECAST_HORIZON:
                raise ValueError(
                    f"Nombre incorrect de prédictions "
                    f"pour {model_name} - {variable}"
                )

            for horizon, (forecast_time, value) in enumerate(
                zip(forecast_times, predictions),
                start=1
            ):

                all_results.append({
                    "forecast_time": forecast_time,
                    "horizon": horizon,
                    "variable": variable,
                    "predicted_value": float(value),
                    "model": model_name,
                })

    predictions_df = pd.DataFrame(all_results)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = OUTPUT_DIR / "predictions_24h.csv"

    predictions_df.to_csv(
        output_file,
        index=False
    )

    print("\n" + "=" * 65)
    print("PREDICTIONS METEOROLOGIQUES - WEATHERMIND AI")
    print("=" * 65)

    print(f"Dernière observation : {last_observation_time}")
    print(f"Début des prévisions : {forecast_times[0]}")
    print(f"Fin des prévisions   : {forecast_times[-1]}")

    print(f"\nNombre total de prévisions : {len(predictions_df)}")

    print("\nAperçu des résultats :")

    print(
        predictions_df.head(12).to_string(index=False)
    )

    print("\nFichier enregistré :")
    print(output_file)

    return predictions_df


# ============================================================
# 12. MAIN
# ============================================================

def main(load_data=load_latest_data):
    """load_data : fonction qui renvoie le DataFrame de features
    (par defaut le CSV ; predict_live.py fournit les donnees de l'API)."""

    print("\nChargement des données...")
    df = load_data()

    warn_if_stale(df)

    print("Chargement des modèles RF et XGBoost...")
    tree_columns, rf_models, xgb_models = load_tree_models()

    print("Chargement des modèles LSTM...")
    (
        lstm_columns,
        lstm_feature_scaler,
        lstm_models,
        target_scalers,
    ) = load_lstm_models()

    # Vérification de la cohérence des features.
    if list(tree_columns) != list(lstm_columns):
        raise ValueError(
            "Les colonnes de features RF/XGBoost et LSTM "
            "ne sont pas identiques ou dans le même ordre."
        )

    print("\nPréparation des données...")

    tree_input = prepare_tree_input(
        df,
        tree_columns
    )

    lstm_input = prepare_lstm_input(
        df,
        lstm_columns,
        lstm_feature_scaler
    )

    print("\nPrédiction Random Forest...")
    rf_results = predict_random_forest(
        tree_input,
        rf_models
    )

    print("Prédiction XGBoost...")
    xgb_results = predict_xgboost(
        tree_input,
        xgb_models
    )

    print("Prédiction LSTM...")
    lstm_results = predict_lstm(
        lstm_input,
        lstm_models,
        target_scalers
    )

    print("\nEnregistrement des prévisions...")

    save_predictions(
        df,
        rf_results,
        xgb_results,
        lstm_results
    )

    print("\nPrédictions terminées avec succès !")


if __name__ == "__main__":
    main()
