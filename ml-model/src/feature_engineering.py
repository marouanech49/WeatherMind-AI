
"""
WeatherMind AI
Feature Engineering for Weather Forecasting.

Input:
    data/processed/weather_clean.csv

Output:
    data/processed/weather_features.csv
"""

import logging
from pathlib import Path

import numpy as np
import pandas as pd


# =====================================================
# 1. CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "weather_clean.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "weather_features.csv"
)

WEATHER_COLUMNS = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
    "surface_pressure",
]

# Nombre d'heures précédentes à utiliser
LAG_HOURS = [1, 2, 3, 6, 12, 24]

# Fenêtres utilisées pour les statistiques glissantes
ROLLING_WINDOWS = [3, 6, 12, 24]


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

    logger.info("Loading cleaned weather data...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"File not found: {INPUT_FILE}\n"
            "Run preprocessing.py first."
        )

    df = pd.read_csv(INPUT_FILE)

    if df.empty:
        raise ValueError("The dataset is empty.")

    required_columns = [
        "time",
        *WEATHER_COLUMNS
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    df["time"] = pd.to_datetime(
        df["time"],
        errors="coerce"
    )

    df = df.dropna(subset=["time"])
    df = df.sort_values("time")
    df = df.drop_duplicates(subset=["time"])

    return df.reset_index(drop=True)


# =====================================================
# 4. VERIFICATION DES INTERVALLES HORAIRES
# =====================================================

def validate_hourly_frequency(df):

    logger.info("Checking hourly frequency...")

    differences = df["time"].diff().dropna()

    irregular = differences != pd.Timedelta(hours=1)

    if irregular.any():

        count = irregular.sum()

        raise ValueError(
            f"{count} irregular hourly intervals detected. "
            "Please correct missing hours before creating lag features."
        )

    logger.info("Hourly frequency verified.")


# =====================================================
# 5. VARIABLES TEMPORELLES
# =====================================================

def create_time_features(df):

    logger.info("Creating temporal features...")

    df = df.copy()

    # Extraire les composantes temporelles
    df["hour"] = df["time"].dt.hour
    df["day"] = df["time"].dt.day
    df["month"] = df["time"].dt.month
    df["day_of_week"] = df["time"].dt.dayofweek

    # Saison météorologique
    month_to_season = {
        12: "winter",
        1: "winter",
        2: "winter",
        3: "spring",
        4: "spring",
        5: "spring",
        6: "summer",
        7: "summer",
        8: "summer",
        9: "autumn",
        10: "autumn",
        11: "autumn",
    }

    df["season"] = df["month"].map(month_to_season)

    # Encodage cyclique de l'heure
    df["hour_sin"] = np.sin(
        2 * np.pi * df["hour"] / 24
    )

    df["hour_cos"] = np.cos(
        2 * np.pi * df["hour"] / 24
    )

    # Encodage cyclique du mois
    df["month_sin"] = np.sin(
        2 * np.pi * (df["month"] - 1) / 12
    )

    df["month_cos"] = np.cos(
        2 * np.pi * (df["month"] - 1) / 12
    )

    # Encodage cyclique du jour de la semaine
    df["day_of_week_sin"] = np.sin(
        2 * np.pi * df["day_of_week"] / 7
    )

    df["day_of_week_cos"] = np.cos(
        2 * np.pi * df["day_of_week"] / 7
    )

    return df


# =====================================================
# 6. VARIABLES RETARDEES (LAG FEATURES)
# =====================================================

def create_lag_features(df):

    logger.info("Creating lag features...")

    df = df.copy()

    for column in WEATHER_COLUMNS:

        for lag in LAG_HOURS:

            feature_name = f"{column}_lag_{lag}"

            df[feature_name] = df[column].shift(lag)

    return df


# =====================================================
# 7. STATISTIQUES GLISSANTES (ROLLING FEATURES)
# =====================================================

def create_rolling_features(df):

    logger.info("Creating rolling features...")

    df = df.copy()

    for column in WEATHER_COLUMNS:

        # shift(1) garantit que la valeur de l'heure actuelle
        # n'est pas incluse dans la fenêtre historique.
        previous_values = df[column].shift(1)

        for window in ROLLING_WINDOWS:

            # Moyenne des dernières heures
            df[f"{column}_rolling_mean_{window}"] = (
                previous_values
                .rolling(window=window)
                .mean()
            )

            # Ecart-type des dernières heures
            df[f"{column}_rolling_std_{window}"] = (
                previous_values
                .rolling(window=window)
                .std()
            )

    return df


# =====================================================
# 8. SUPPRESSION DES LIGNES INCOMPLETES
# =====================================================

def remove_incomplete_rows(df):

    logger.info("Removing incomplete feature rows...")

    initial_size = len(df)

    # Les premières lignes ne possèdent pas assez
    # d'historique pour calculer les lags et rolling features.
    df = df.dropna()

    removed = initial_size - len(df)

    logger.info(
        f"Removed {removed} incomplete rows."
    )

    return df.reset_index(drop=True)


# =====================================================
# 9. SAUVEGARDE
# =====================================================

def save_features(df):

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
        f"Features saved to: {OUTPUT_FILE}"
    )


# =====================================================
# 10. RAPPORT
# =====================================================

def display_report(df):

    print("\n" + "=" * 60)
    print("      WEATHERMIND AI - FEATURE ENGINEERING REPORT")
    print("=" * 60)

    print(f"\nTotal observations : {len(df)}")
    print(f"Total features     : {len(df.columns)}")

    print("\nGenerated temporal features:")
    print([
        "hour",
        "day",
        "month",
        "day_of_week",
        "season",
        "hour_sin",
        "hour_cos",
        "month_sin",
        "month_cos",
        "day_of_week_sin",
        "day_of_week_cos",
    ])

    print("\nGenerated lag features:")
    print(LAG_HOURS)

    print("\nGenerated rolling windows:")
    print(ROLLING_WINDOWS)

    print("\nFirst 5 observations:")
    print(df.head())

    print("\nOutput file:")
    print(OUTPUT_FILE)

    print("\n" + "=" * 60)


# =====================================================
# 11. MAIN
# =====================================================

def main():

    logger.info("Starting feature engineering...")

    df = load_data()

    validate_hourly_frequency(df)

    df = create_time_features(df)

    df = create_lag_features(df)

    df = create_rolling_features(df)

    df = remove_incomplete_rows(df)

    if df.empty:
        raise ValueError(
            "No data remaining after feature engineering."
        )

    save_features(df)

    display_report(df)

    logger.info(
        "Feature engineering completed successfully."
    )


if __name__ == "__main__":
    main()
