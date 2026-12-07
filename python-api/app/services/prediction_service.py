import logging
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import joblib
import numpy as np
import pandas as pd
from tensorflow.keras.models import load_model

from app.config import (
    DATA_FILE,
    FORECAST_HORIZON,
    SEQUENCE_LENGTH,
    TIMEZONE,
    CITY,
    COUNTRY,
    MODEL_FILES,
    RF_XGB_FEATURES_FILE,
    LSTM_FEATURES_FILE,
    LSTM_FEATURE_SCALER_FILE,
)

from app.schemas.weather_schema import (
    HourlyPrediction,
    ModelPredictions,
    WeatherForecastResponse,
)

# >>> LIVE DATA : nouveau module (meme dossier que ce fichier)
from .live_features import build_live_dataset

logger = logging.getLogger(__name__)

# >>> LIVE DATA : les observations Open-Meteo changent toutes les heures,
# inutile de les retelecharger a chaque requete.
LIVE_CACHE_SECONDS = 600


class PredictionService:
    """
    Service central de prédiction météorologique.

    Il charge les modèles une seule fois, récupère les dernières
    données météorologiques et génère les prévisions sur 24 heures.
    """

    def __init__(self):
        self.models_loaded = False

        # Modèles chargés en mémoire
        self.rf_models = {}
        self.xgb_models = {}
        self.lstm_models = {}

        # Scalers
        self.lstm_feature_scaler = None
        self.lstm_target_scalers = {}

        # Colonnes utilisées pendant l'entraînement
        self.rf_xgb_features = []
        self.lstm_features = []

        self.last_observation_time = None

        # >>> LIVE DATA
        self.data_source = None          # "open-meteo-live" ou "csv-fallback"
        self._live_cache = None          # (instant monotonic, DataFrame)
        self._live_lock = threading.Lock()

    # ---------------------------------------------------------
    # 1. Vérification des fichiers
    # ---------------------------------------------------------

    def check_files(self):
        """Vérifie la présence des fichiers nécessaires."""

        required_files = [
            DATA_FILE,
            RF_XGB_FEATURES_FILE,
            LSTM_FEATURES_FILE,
            LSTM_FEATURE_SCALER_FILE,
        ]

        for variable, files in MODEL_FILES.items():
            required_files.extend([
                files["rf"],
                files["xgb"],
                files["lstm"],
                files["scaler"],
            ])

        missing_files = [
            str(path)
            for path in required_files
            if not Path(path).exists()
        ]

        if missing_files:
            raise FileNotFoundError(
                "Fichiers WeatherMind AI introuvables :\n"
                + "\n".join(missing_files)
            )

    # ---------------------------------------------------------
    # 2. Chargement des modèles
    # ---------------------------------------------------------

    def load_models(self):
        """
        Charge tous les modèles et scalers en mémoire.

        Cette méthode doit être appelée au démarrage de FastAPI.
        """

        if self.models_loaded:
            return

        print("Chargement des modèles WeatherMind AI...")

        self.check_files()

        # Chargement des colonnes
        self.rf_xgb_features = joblib.load(
            RF_XGB_FEATURES_FILE
        )

        self.lstm_features = joblib.load(
            LSTM_FEATURES_FILE
        )

        # Vérification de la cohérence des features
        if self.rf_xgb_features != self.lstm_features:
            raise ValueError(
                "Les colonnes des modèles RF/XGBoost et LSTM "
                "ne sont pas identiques."
            )

        # Chargement du scaler des features LSTM
        self.lstm_feature_scaler = joblib.load(
            LSTM_FEATURE_SCALER_FILE
        )

        # Chargement des modèles et des scalers cibles
        for variable, files in MODEL_FILES.items():

            self.rf_models[variable] = joblib.load(
                files["rf"]
            )

            self.xgb_models[variable] = joblib.load(
                files["xgb"]
            )

            self.lstm_models[variable] = load_model(
                files["lstm"]
            )

            self.lstm_target_scalers[variable] = joblib.load(
                files["scaler"]
            )

        self.models_loaded = True

        print("Tous les modèles ont été chargés avec succès.")

    # ---------------------------------------------------------
    # 3. Chargement des dernières données
    # ---------------------------------------------------------

    def load_latest_data(self):
        """
        Charge le dataset des features et vérifie les dernières
        observations nécessaires à la prédiction.

        (Source CSV : sert maintenant de secours, voir load_data.)
        """

        if not Path(DATA_FILE).exists():
            raise FileNotFoundError(
                f"Dataset introuvable : {DATA_FILE}"
            )

        df = pd.read_csv(DATA_FILE)

        if df.empty:
            raise ValueError("Le dataset météorologique est vide.")

        # La colonne time est créée par le pipeline ML
        if "time" not in df.columns:
            raise ValueError(
                "La colonne 'time' est absente du dataset."
            )

        df["time"] = pd.to_datetime(
            df["time"],
            errors="coerce"
        )

        df = df.dropna(subset=["time"])
        df = df.sort_values("time")
        df = df.drop_duplicates(subset=["time"], keep="last")
        df = df.reset_index(drop=True)

        # Vérification du nombre de lignes
        if len(df) < SEQUENCE_LENGTH:
            raise ValueError(
                f"Il faut au moins {SEQUENCE_LENGTH} observations "
                f"pour effectuer une prédiction."
            )

        # Vérification de la continuité horaire
        recent_times = df["time"].tail(SEQUENCE_LENGTH)

        time_differences = recent_times.diff().dropna()

        if not (time_differences == pd.Timedelta(hours=1)).all():
            raise ValueError(
                "Les dernières observations ne sont pas continues "
                "avec un intervalle d'une heure. "
                "Relance le pipeline de collecte et de préparation."
            )

        self.last_observation_time = recent_times.iloc[-1]

        return df

    # >>> LIVE DATA ------------------------------------------------

    def load_live_data(self):
        """
        Observations des 4 derniers jours depuis Open-Meteo, transformées en
        features (mêmes colonnes que weather_features.csv). Mise en cache
        LIVE_CACHE_SECONDS secondes.
        """

        with self._live_lock:
            cache = self._live_cache

            if cache and time.monotonic() - cache[0] < LIVE_CACHE_SECONDS:
                return cache[1].copy()

            df = build_live_dataset()

            self._live_cache = (time.monotonic(), df)

            return df.copy()

    def load_data(self):
        """
        Source des données de prédiction.

        1. Open-Meteo en direct (observations récentes).
        2. Si indisponible : le CSV local. Les prévisions partent alors de la
           dernière ligne du CSV et le frontend affiche l'avertissement
           « prévisions périmées » grâce à last_observation_time.
        """

        try:
            df = self.load_live_data()

            self.last_observation_time = df["time"].iloc[-1]
            self.data_source = "open-meteo-live"

            return df

        except Exception as error:
            logger.warning(
                "Données Open-Meteo indisponibles (%s). "
                "Utilisation du CSV local, potentiellement périmé.",
                error,
            )

            self.data_source = "csv-fallback"

            return self.load_latest_data()

    # ---------------------------------------------------------
    # 4. Préparation des données Random Forest / XGBoost
    # ---------------------------------------------------------

    def prepare_tree_input(self, df):
        """
        Prépare la dernière ligne pour les modèles RF et XGBoost.
        """

        latest_row = df.iloc[[-1]]

        missing_columns = [
            col for col in self.rf_xgb_features
            if col not in latest_row.columns
        ]

        if missing_columns:
            raise ValueError(
                "Features manquantes pour RF/XGBoost : "
                + ", ".join(missing_columns)
            )

        X = latest_row[self.rf_xgb_features].copy()

        X = X.apply(pd.to_numeric, errors="coerce")

        if X.isna().any().any():
            raise ValueError(
                "La dernière observation contient des valeurs "
                "manquantes ou non numériques."
            )

        if not np.isfinite(X.to_numpy(dtype=float)).all():
            raise ValueError(
                "La dernière observation contient des valeurs infinies."
            )

        return X

    # ---------------------------------------------------------
    # 5. Préparation des données LSTM
    # ---------------------------------------------------------

    def prepare_lstm_input(self, df):
        """
        Prépare les 24 dernières observations pour le LSTM.
        """

        recent_data = df.tail(SEQUENCE_LENGTH)

        missing_columns = [
            col for col in self.lstm_features
            if col not in recent_data.columns
        ]

        if missing_columns:
            raise ValueError(
                "Features manquantes pour LSTM : "
                + ", ".join(missing_columns)
            )

        X = recent_data[self.lstm_features].copy()

        X = X.apply(pd.to_numeric, errors="coerce")

        if X.isna().any().any():
            raise ValueError(
                "Les données LSTM contiennent des valeurs manquantes."
            )

        X_values = X.to_numpy(dtype=float)

        if not np.isfinite(X_values).all():
            raise ValueError(
                "Les données LSTM contiennent des valeurs infinies."
            )

        # Normalisation avec le scaler utilisé pendant l'entraînement
        X_scaled = self.lstm_feature_scaler.transform(
            X_values
        )

        # Forme attendue : (batch, séquence, features)
        X_lstm = np.expand_dims(X_scaled, axis=0)

        return X_lstm

    # ---------------------------------------------------------
    # 6. Contraintes physiques
    # ---------------------------------------------------------

    @staticmethod
    def apply_physical_constraints(variable, predictions):
        """
        Applique des limites physiques simples aux prédictions.
        """

        predictions = np.asarray(
            predictions,
            dtype=float
        ).reshape(-1)

        if variable == "relative_humidity_2m":
            predictions = np.clip(predictions, 0, 100)

        elif variable in [
            "precipitation",
            "wind_speed_10m",
        ]:
            predictions = np.maximum(predictions, 0)

        return predictions

    # ---------------------------------------------------------
    # 7. Prédiction Random Forest
    # ---------------------------------------------------------

    def predict_random_forest(self, variable, X):
        model = self.rf_models[variable]

        predictions = model.predict(X)

        predictions = self.apply_physical_constraints(
            variable,
            predictions
        )

        if len(predictions) != FORECAST_HORIZON:
            raise ValueError(
                f"RF - {variable} : {len(predictions)} valeurs "
                f"au lieu de {FORECAST_HORIZON}."
            )

        return predictions

    # ---------------------------------------------------------
    # 8. Prédiction XGBoost
    # ---------------------------------------------------------

    def predict_xgboost(self, variable, X):
        model = self.xgb_models[variable]

        predictions = model.predict(X)

        predictions = self.apply_physical_constraints(
            variable,
            predictions
        )

        if len(predictions) != FORECAST_HORIZON:
            raise ValueError(
                f"XGBoost - {variable} : {len(predictions)} valeurs "
                f"au lieu de {FORECAST_HORIZON}."
            )

        return predictions

    # ---------------------------------------------------------
    # 9. Prédiction LSTM
    # ---------------------------------------------------------

    def predict_lstm(self, variable, X_lstm):
        model = self.lstm_models[variable]

        predictions_scaled = model.predict(
            X_lstm,
            verbose=0
        )

        predictions_scaled = np.asarray(
            predictions_scaled
        ).reshape(-1, 1)

        # Retour à l'échelle réelle
        target_scaler = self.lstm_target_scalers[variable]

        predictions = target_scaler.inverse_transform(
            predictions_scaled
        ).reshape(-1)

        predictions = self.apply_physical_constraints(
            variable,
            predictions
        )

        if len(predictions) != FORECAST_HORIZON:
            raise ValueError(
                f"LSTM - {variable} : {len(predictions)} valeurs "
                f"au lieu de {FORECAST_HORIZON}."
            )

        return predictions

    # ---------------------------------------------------------
    # 10. Construction des prévisions horaires
    # ---------------------------------------------------------

    def build_hourly_forecasts(
        self,
        model_name,
        variable_predictions,
        last_observation_time,
    ):
        """
        Convertit les tableaux de prédictions en objets
        HourlyPrediction utilisables par FastAPI.
        """

        forecasts = []

        observation_time = pd.Timestamp(
            last_observation_time
        )

        if observation_time.tzinfo is None:
            observation_time = observation_time.tz_localize(
                ZoneInfo(TIMEZONE)
            )
        else:
            observation_time = observation_time.tz_convert(
                ZoneInfo(TIMEZONE)
            )

        for variable, values in variable_predictions.items():

            for horizon, value in enumerate(values, start=1):

                forecast_time = (
                    observation_time
                    + pd.Timedelta(hours=horizon)
                )

                forecasts.append(
                    HourlyPrediction(
                        forecast_time=forecast_time.to_pydatetime(),
                        horizon=horizon,
                        variable=variable,
                        predicted_value=float(value),
                        model=model_name,
                    )
                )

        return forecasts

    # ---------------------------------------------------------
    # 11. Prédiction complète
    # ---------------------------------------------------------

    def predict(self):
        """
        Génère les prévisions des trois modèles pour les
        quatre variables météorologiques sur 24 heures.
        """

        if not self.models_loaded:
            self.load_models()

        # Chargement des dernières observations
        # >>> LIVE DATA : était self.load_latest_data()
        df = self.load_data()

        # Préparation des entrées
        X_tree = self.prepare_tree_input(df)
        X_lstm = self.prepare_lstm_input(df)

        # Stockage des résultats par modèle
        results = {
            "Random Forest": {},
            "XGBoost": {},
            "LSTM": {},
        }

        # Prédiction des quatre variables
        for variable in MODEL_FILES.keys():

            results["Random Forest"][variable] = (
                self.predict_random_forest(variable, X_tree)
            )

            results["XGBoost"][variable] = (
                self.predict_xgboost(variable, X_tree)
            )

            results["LSTM"][variable] = (
                self.predict_lstm(variable, X_lstm)
            )

        # Construction des réponses
        model_predictions = []

        for model_name, variable_predictions in results.items():

            forecasts = self.build_hourly_forecasts(
                model_name=model_name,
                variable_predictions=variable_predictions,
                last_observation_time=self.last_observation_time,
            )

            model_predictions.append(
                ModelPredictions(
                    model=model_name,
                    forecasts=forecasts,
                )
            )

        # Date de génération avec le fuseau horaire de Fès
        generated_at = datetime.now(
            ZoneInfo(TIMEZONE)
        )

        last_observation = pd.Timestamp(
            self.last_observation_time
        )

        if last_observation.tzinfo is None:
            last_observation = last_observation.tz_localize(
                ZoneInfo(TIMEZONE)
            )
        else:
            last_observation = last_observation.tz_convert(
                ZoneInfo(TIMEZONE)
            )

        return WeatherForecastResponse(
            city=CITY,
            country=COUNTRY,
            generated_at=generated_at,
            last_observation_time=last_observation.to_pydatetime(),
            forecast_horizon=FORECAST_HORIZON,
            predictions=model_predictions,
        )


# Instance unique utilisée par les routes FastAPI
prediction_service = PredictionService()
