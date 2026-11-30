"""Detección de rostros con Haar Cascade (OpenCV).

Es el mismo procedimiento del notebook del profesor (main.ipynb):
  1. Leer la imagen (BGR)
  2. Pasarla a escala de grises
  3. Cargar el clasificador haarcascade_frontalface_default.xml
  4. detectMultiScale(scaleFactor=1.1, minNeighbors=5, minSize=(40, 40))
"""
from __future__ import annotations

import threading
from pathlib import Path

import cv2
import numpy as np

CASCADE_PATH = Path(__file__).resolve().parent / "haarcascade_frontalface_default.xml"

# Parámetros por defecto: los mismos del notebook
DEFAULT_SCALE_FACTOR = 1.1
DEFAULT_MIN_NEIGHBORS = 5
DEFAULT_MIN_SIZE = (40, 40)

# Lado máximo con el que se procesa (más grande = más lento sin ganar precisión)
MAX_SIDE = 1600

_cascade: cv2.CascadeClassifier | None = None
_lock = threading.Lock()  # CascadeClassifier no es seguro entre hilos


def get_cascade() -> cv2.CascadeClassifier:
    """Carga el clasificador una sola vez."""
    global _cascade
    if _cascade is None:
        if not hasattr(cv2, "CascadeClassifier"):
            raise RuntimeError(
                f"Esta versión de OpenCV ({cv2.__version__}) no incluye CascadeClassifier. "
                "Usa opencv-python-headless 4.x u opencv-contrib-python."
            )
        if not CASCADE_PATH.exists():
            raise RuntimeError(f"No se encontró el clasificador en {CASCADE_PATH}")
        try:
            cascade = cv2.CascadeClassifier(str(CASCADE_PATH))
        except cv2.error as exc:
            raise RuntimeError(f"OpenCV no pudo leer el clasificador: {exc}") from None
        if cascade.empty():
            raise RuntimeError(f"No se pudo cargar el clasificador: {CASCADE_PATH}")
        _cascade = cascade
    return _cascade


def decode_image(data: bytes) -> np.ndarray:
    """Convierte los bytes de una imagen (jpg, png, webp...) en una matriz BGR."""
    if not data:
        raise ValueError("No se recibió ninguna imagen.")
    image = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("El archivo no es una imagen válida.")
    return image


def detect_faces(
    image: np.ndarray,
    scale_factor: float = DEFAULT_SCALE_FACTOR,
    min_neighbors: int = DEFAULT_MIN_NEIGHBORS,
    min_size: tuple[int, int] = DEFAULT_MIN_SIZE,
) -> list[dict[str, int]]:
    """Devuelve los rostros como [{x, y, w, h}] en las coordenadas de la imagen recibida."""
    height, width = image.shape[:2]

    # Si la imagen es enorme se reduce para detectar, y luego se escalan las cajas
    scale = min(1.0, MAX_SIDE / max(height, width))
    work = image
    if scale < 1.0:
        work = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)

    gray = cv2.cvtColor(work, cv2.COLOR_BGR2GRAY)

    with _lock:
        found = get_cascade().detectMultiScale(
            gray,
            scaleFactor=scale_factor,
            minNeighbors=min_neighbors,
            minSize=min_size,
        )

    faces = [
        {
            "x": int(round(x / scale)),
            "y": int(round(y / scale)),
            "w": int(round(w / scale)),
            "h": int(round(h / scale)),
        }
        for x, y, w, h in found
    ]
    # De arriba hacia abajo y de izquierda a derecha, para que la numeración sea estable
    faces.sort(key=lambda f: (f["y"] // 80, f["x"]))
    return faces