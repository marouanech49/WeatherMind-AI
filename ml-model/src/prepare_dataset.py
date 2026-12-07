
"""
WeatherMind AI
Preparation du dataset pour les previsions meteorologiques.

Input:
    data/processed/weather_features.csv

Output:
    data/processed/weather_training.csv

Objectif:
    Predire les 24 prochaines heures pour :
    - Temperature
    - Humidite
    - Precipitations
    - Vitesse du vent
"""

import logging
from pathlib import Path

import pandas as pd


# =====================================================
# 1. CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "weather_features.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "weather_training.csv"
)

# Variables que nous voulons predire
TARGET_VARIABLES = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
]

# Nombre d'heures a predire
FORECAST_HORIZON = 24

# Colonnes temporelles a exclure des features
NON_FEATURE_COLUMNS = [
    "time",
    "city",
    "country",
    "season",
    "latitude",
    "longitude",
]


# =====================================================
# 2. LOGGING
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# =====================================================
# 3. CHARGEMENT DES DONNEES
# =====================================================

def load_data():

    logger.info("Loading feature dataset...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}\n"
            "Run feature_engineering.py first."
        )

    df = pd.read_csv(INPUT_FILE)

    if df.empty:
        raise ValueError("Feature dataset is empty.")

    df["time"] = pd.to_datetime(
        df["time"],
        errors="coerce"
    )

    df = df.dropna(subset=["time"])

    df = df.sort_values("time")

    df = df.drop_duplicates(
        subset=["time"]
    )

    return df.reset_index(drop=True)


# =====================================================
# 4. VERIFICATION DES DONNEES
# =====================================================

def validate_data(df):

    logger.info("Validating dataset...")

    missing_columns = [
        col for col in TARGET_VARIABLES
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing target columns: {missing_columns}"
        )

    # Les données doivent être horaires et continues.
    differences = df["time"].diff().dropna()

    irregular = (
        differences != pd.Timedelta(hours=1)
    )

    if irregular.any():
        raise ValueError(
            f"{irregular.sum()} irregular hourly intervals found. "
            "Correct the time series before preparing targets."
        )

    # Vérification des valeurs manquantes
    if df[TARGET_VARIABLES].isna().any().any():
        raise ValueError(
            "Missing values found in target variables."
        )

    logger.info("Dataset validation completed.")


# =====================================================
# 5. CREATION DES FEATURES
# =====================================================

def get_feature_columns(df):

    logger.info("Selecting input features...")

    feature_columns = [
        col for col in df.columns
        if col not in NON_FEATURE_COLUMNS
    ]

    # Eviter les colonnes qui contiennent deja des targets.
    feature_columns = [
        col for col in feature_columns
        if "_target_" not in col
    ]

    if not feature_columns:
        raise ValueError("No feature columns found.")

    logger.info(
        f"Number of input features: {len(feature_columns)}"
    )

    return feature_columns


# =====================================================
# 6. CREATION DES TARGETS
# =====================================================

def create_targets(df):

    logger.info(
        "Creating targets for the next 24 hours..."
    )

    df = df.copy()

    for variable in TARGET_VARIABLES:

        for horizon in range(1, FORECAST_HORIZON + 1):

            target_name = (
                f"{variable}_target_{horizon}"
            )

            # shift(-1) = valeur de l'heure suivante
            # shift(-24) = valeur dans 24 heures
            df[target_name] = (
                df[variable].shift(-horizon)
            )

    return df


# =====================================================
# 7. CREATION DU DATASET FINAL
# =====================================================

def prepare_training_dataset(df):

    logger.info("Preparing final training dataset...")

    # Creer les variables cibles
    df = create_targets(df)

    # Les dernieres 24 lignes ne possedent pas
    # toutes les valeurs futures necessaires.
    initial_size = len(df)

    df = df.dropna()

    removed = initial_size - len(df)

    logger.info(
        f"Removed {removed} rows without complete future targets."
    )

    # Reinitialiser les index
    df = df.reset_index(drop=True)

    # Verifier les donnees
    if df.empty:
        raise ValueError(
            "No data available after target creation."
        )

    return df


# =====================================================
# 8. SAUVEGARDE
# =====================================================

def save_dataset(df):

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8"
    )

    logger.info(
        f"Training dataset saved to: {OUTPUT_FILE}"
    )


# =====================================================
# 9. RAPPORT
# =====================================================

def display_report(df, feature_columns):

    target_columns = [
        col for col in df.columns
        if "_target_" in col
    ]

    print("\n" + "=" * 65)
    print("       WEATHERMIND AI - DATASET PREPARATION REPORT")
    print("=" * 65)

    print(f"\nTotal observations : {len(df)}")

    print(f"Input features     : {len(feature_columns)}")

    print(f"Target columns     : {len(target_columns)}")

    print(f"Forecast horizon   : {FORECAST_HORIZON} hours")

    print("\nTarget variables:")

    for variable in TARGET_VARIABLES:
        print(
            f"- {variable}: {FORECAST_HORIZON} future values"
        )

    print("\nExample target columns:")

    for col in target_columns[:8]:
        print(f"- {col}")

    print("\nFirst 5 observations:")

    print(df.head())

    print("\nOutput file:")

    print(OUTPUT_FILE)

    print("\n" + "=" * 65)


# =====================================================
# 10. MAIN
# =====================================================

def main():

    logger.info("Starting dataset preparation...")

    df = load_data()

    validate_data(df)

    feature_columns = get_feature_columns(df)

    df = prepare_training_dataset(df)

    # Verifier les features apres preparation
    missing_features = [
        col for col in feature_columns
        if col not in df.columns
    ]

    if missing_features:
        raise ValueError(
            f"Missing features: {missing_features}"
        )

    save_dataset(df)

    display_report(df, feature_columns)

    logger.info(
        "Dataset preparation completed successfully."
    )


if __name__ == "__main__":
    main()
