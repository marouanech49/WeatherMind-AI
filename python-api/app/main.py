
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings

from app.routes.prediction import router as prediction_router
from app.services.prediction_service import prediction_service


# ---------------------------------------------------------
# 1. Cycle de vie de l'application
# ---------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Exécuté au démarrage et à l'arrêt de FastAPI.
    """

    print("=" * 55)
    print(f"Démarrage de {settings.APP_NAME}")
    print("=" * 55)

    try:
        # Charger les modèles ML une seule fois
        prediction_service.load_models()

        print("WeatherMind AI est prêt.")

    except Exception as error:
        print(f"Erreur lors du chargement des modèles : {error}")
        raise

    yield

    print("Arrêt de WeatherMind AI API.")


# ---------------------------------------------------------
# 2. Création de l'application FastAPI
# ---------------------------------------------------------

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    lifespan=lifespan,

    # Désactiver la télémétrie native temporairement
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False,
    },
)


# ---------------------------------------------------------
# 3. Configuration CORS
# ---------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------
# 4. Enregistrement des routes
# ---------------------------------------------------------

app.include_router(prediction_router)


# ---------------------------------------------------------
# 5. Route principale
# ---------------------------------------------------------

@app.get("/", tags=["General"])
def root():
    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "message": "Bienvenue dans WeatherMind AI API",
        "documentation": "/docs",
    }


# ---------------------------------------------------------
# 6. Endpoint de santé général
# ---------------------------------------------------------

@app.get("/health", tags=["General"])
def health():
    if not prediction_service.models_loaded:
        raise HTTPException(
            status_code=503,
            detail="Les modèles ML ne sont pas chargés.",
        )

    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "models_loaded": True,
    }
