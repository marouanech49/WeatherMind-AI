
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


# ============================================================
# 1. VARIABLES METEOROLOGIQUES
# ============================================================

class WeatherPrediction(BaseModel):
    """Prédiction météorologique pour une heure."""

    temperature_2m: float = Field(
        ...,
        description="Température en degrés Celsius",
        examples=[18.5]
    )

    relative_humidity_2m: float = Field(
        ...,
        ge=0,
        le=100,
        description="Humidité relative en pourcentage",
        examples=[65.0]
    )

    precipitation: float = Field(
        ...,
        ge=0,
        description="Précipitations en millimètres",
        examples=[0.2]
    )

    wind_speed_10m: float = Field(
        ...,
        ge=0,
        description="Vitesse du vent en km/h",
        examples=[12.5]
    )


# ============================================================
# 2. PREDICTION D'UNE HEURE
# ============================================================

class HourlyPrediction(BaseModel):
    """Prévision météorologique pour une heure précise."""

    forecast_time: datetime = Field(
        ...,
        description="Date et heure de la prévision"
    )

    horizon: int = Field(
        ...,
        ge=1,
        le=24,
        description="Horizon de prévision : H+1 à H+24"
    )

    variable: str = Field(
        ...,
        description="Variable météorologique"
    )

    predicted_value: float = Field(
        ...,
        description="Valeur météorologique prédite"
    )

    model: Literal[
        "Random Forest",
        "XGBoost",
        "LSTM"
    ] = Field(
        ...,
        description="Modèle utilisé pour la prédiction"
    )


# ============================================================
# 3. RESULTATS DES TROIS MODELES
# ============================================================

class ModelPredictions(BaseModel):
    """Prévisions d'un modèle pour les 24 prochaines heures."""

    model: Literal[
        "Random Forest",
        "XGBoost",
        "LSTM"
    ]

    forecasts: list[HourlyPrediction]


# ============================================================
# 4. REPONSE COMPLETE DE PREDICTION
# ============================================================

class WeatherForecastResponse(BaseModel):
    """Réponse complète de l'API WeatherMind AI."""

    city: str = Field(
        default="Fes",
        description="Ville concernée"
    )

    country: str = Field(
        default="Morocco",
        description="Pays concerné"
    )

    generated_at: datetime = Field(
        ...,
        description="Date de génération des prédictions"
    )

    last_observation_time: datetime = Field(
        ...,
        description="Date de la dernière observation utilisée"
    )

    forecast_horizon: int = Field(
        default=24,
        description="Nombre d'heures prédites"
    )

    predictions: list[ModelPredictions]


# ============================================================
# 5. REPONSE DE SANTE DE L'API
# ============================================================

class HealthResponse(BaseModel):
    """Etat du service et des modèles."""

    status: Literal["healthy", "unhealthy"]

    service: str = "WeatherMind AI API"

    models_loaded: bool

    message: str


# ============================================================
# 6. REPONSE GENERALE
# ============================================================

class MessageResponse(BaseModel):
    """Réponse générale de l'API."""

    message: str

    status: Literal[
        "success",
        "error"
    ] = "success"
