"""API de detección facial (FastAPI). En Vercel se despliega sin configuración extra.

Local:   uvicorn app:app --reload --port 8000   ->   http://localhost:8000
"""
from __future__ import annotations

import logging
import os
import time

import cv2
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

import detector

logger = logging.getLogger("detector-api")

# Las funciones de Vercel aceptan cuerpos de hasta 4,5 MB
MAX_BYTES = 4 * 1024 * 1024

app = FastAPI(
    title="Detector facial",
    description="Detecta rostros en imágenes usando OpenCV (Haar Cascade).",
    version="1.0.0",
)


class Face(BaseModel):
    x: int
    y: int
    w: int
    h: int


class DetectResponse(BaseModel):
    count: int
    faces: list[Face]
    width: int
    height: int
    ms: float


@app.get("/api/health", tags=["Estado"])
def health():
    info = {"opencv": cv2.__version__}
    try:
        detector.get_cascade()
    except Exception as exc:  # noqa: BLE001 - se informa la causa en vez de un 500 genérico
        logger.exception("Fallo al cargar el clasificador")
        return JSONResponse(
            status_code=503,
            content={"status": "error", "cascade_loaded": False, "detail": str(exc), **info},
        )
    return {"status": "ok", "cascade_loaded": True, **info}


@app.post("/api/detect", response_model=DetectResponse, tags=["Detección"])
async def detect(
    request: Request,
    min_neighbors: int = Query(detector.DEFAULT_MIN_NEIGHBORS, ge=1, le=15, description="Más alto = más estricto"),
    scale_factor: float = Query(detector.DEFAULT_SCALE_FACTOR, ge=1.05, le=1.5),
):
    """Recibe los bytes de una imagen (cuerpo de la petición) y devuelve los rostros encontrados."""
    data = await request.body()
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="La imagen es demasiado grande (máximo 4 MB).")

    try:
        image = detector.decode_image(data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None

    started = time.perf_counter()
    try:
        faces = await run_in_threadpool(detector.detect_faces, image, scale_factor, min_neighbors)
    except RuntimeError as exc:
        logger.exception("Fallo al detectar")
        raise HTTPException(status_code=503, detail=str(exc)) from None
    elapsed = (time.perf_counter() - started) * 1000

    height, width = image.shape[:2]
    return DetectResponse(count=len(faces), faces=faces, width=width, height=height, ms=round(elapsed, 1))


# En local, FastAPI también entrega la página. En Vercel lo hace su CDN con la carpeta public/.
if not os.getenv("VERCEL"):
    from fastapi.staticfiles import StaticFiles

    app.mount("/", StaticFiles(directory="public", html=True), name="public")
