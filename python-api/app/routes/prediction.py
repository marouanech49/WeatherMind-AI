
from fastapi import APIRouter, HTTPException, status

from app.services.prediction_service import prediction_service
from app.schemas.weather_schema import (
    WeatherForecastResponse,
    HealthResponse,
)

router = APIRouter(
    prefix="/api/v1",
    tags=["Weather Predictions"],
)


# ---------------------------------------------------------
# 1. Endpoint : Vérifier l'état des modèles
# ---------------------------------------------------------

@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Vérifier l'état du service ML",
)
def health_check():
    """
    Vérifie si les modèles ML sont chargés.
    """

    return HealthResponse(
        status=(
            "healthy"
            if prediction_service.models_loaded
            else "unhealthy"
        ),
        service="WeatherMind AI API",
        models_loaded=prediction_service.models_loaded,
        message=(
            "Tous les modèles sont chargés."
            if prediction_service.models_loaded
            else "Les modèles ne sont pas encore chargés."
        ),
    )


# ---------------------------------------------------------
# 2. Endpoint : Obtenir les prévisions météo
# ---------------------------------------------------------

@router.get(
    "/predictions",
    response_model=WeatherForecastResponse,
    summary="Obtenir les prévisions météo sur 24 heures",
)
def get_predictions():
    """
    Retourne les prévisions des modèles :
    - Random Forest
    - XGBoost
    - LSTM

    Pour les variables :
    - Température
    - Humidité
    - Précipitations
    - Vitesse du vent
    """

    try:
        result = prediction_service.predict()
        return result

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur pendant la prédiction : {str(error)}",
        )
