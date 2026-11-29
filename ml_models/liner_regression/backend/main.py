"""API de predicción de precios de vivienda (Regresión Lineal).

Ejecutar en local:
    uvicorn main:app --reload --port 8000
"""
from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
import numpy as np
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

logger = logging.getLogger("vivienda-api")
logging.basicConfig(level=logging.INFO)

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "linear_model.joblib"

# Rango de m² con el que se entrenó el modelo (ver train.py).
TRAIN_MIN_M2 = 70
TRAIN_MAX_M2 = 150

# Orígenes permitidos, separados por coma. Ej: ALLOWED_ORIGINS="http://localhost:8080"
# Por defecto "*" para desarrollo; en producción define los dominios reales.
ALLOWED_ORIGINS = [
    o.strip() for o in os.getenv("ALLOWED_ORIGINS", "*").split(",") if o.strip()
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Carga el modelo una sola vez al arrancar."""
    app.state.model = None
    try:
        app.state.model = joblib.load(MODEL_PATH)
        logger.info("Modelo cargado desde %s", MODEL_PATH)
    except Exception:  # noqa: BLE001
        logger.exception("No se pudo cargar el modelo en %s", MODEL_PATH)
    yield


app = FastAPI(
    title="API de Predicción de Precios de Vivienda",
    description="Predice el precio (COP) según la superficie en m² usando Regresión Lineal",
    version="1.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,  # "*" + credenciales es una combinación inválida/insegura
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


class ViviendaInput(BaseModel):
    superficie_m2: float = Field(
        ...,
        gt=0,
        le=100_000,
        json_schema_extra={"example": 105.0},
        description="Superficie de la vivienda en metros cuadrados",
    )


class PrediccionOutput(BaseModel):
    superficie_m2: float
    precio_estimado_cop: float
    precio_por_m2_cop: float
    fuera_de_rango_entrenamiento: bool


def get_model(request: Request):
    model = request.app.state.model
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="El modelo no está disponible. Ejecuta train.py primero.",
        )
    return model


@app.get("/", tags=["Estado"])
def home(request: Request):
    model = get_model(request)
    return {
        "mensaje": "API de Regresión Lineal funcionando correctamente",
        "modelo_cargado": True,
        "pendiente_m": float(model.coef_[0]),
        "intercepto_b": float(model.intercept_),
        "rango_entrenamiento_m2": [TRAIN_MIN_M2, TRAIN_MAX_M2],
    }


@app.get("/health", tags=["Estado"])
def health(request: Request):
    return {"status": "ok" if request.app.state.model is not None else "sin_modelo"}


@app.post("/predict", response_model=PrediccionOutput, tags=["Predicción"])
def predecir_precio(datos: ViviendaInput, request: Request):
    model = get_model(request)
    entrada = np.array([[datos.superficie_m2]])
    # Se devuelve el valor tal cual lo calcula la recta del modelo (puede ser negativo
    # en superficies muy pequeñas, fuera del rango de entrenamiento).
    precio = float(model.predict(entrada)[0])

    return PrediccionOutput(
        superficie_m2=datos.superficie_m2,
        precio_estimado_cop=round(precio, 2),
        precio_por_m2_cop=round(precio / datos.superficie_m2, 2),
        fuera_de_rango_entrenamiento=not (TRAIN_MIN_M2 <= datos.superficie_m2 <= TRAIN_MAX_M2),
    )


@app.exception_handler(Exception)
async def error_generico(_: Request, exc: Exception):
    logger.exception("Error no controlado: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Error interno del servidor"})
