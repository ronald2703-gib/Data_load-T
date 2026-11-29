"""Cliente de la API FastAPI y utilidades de formato/validación."""
from __future__ import annotations

import requests
from django.conf import settings

MAX_M2 = 100_000


class ApiError(Exception):
    """Error al consultar la API. `status` es el código HTTP a devolver al navegador."""

    def __init__(self, message: str, status: int = 502):
        super().__init__(message)
        self.message = message
        self.status = status


def parse_m2(raw: str | None) -> float:
    """Convierte el texto escrito por la persona en m². Lanza ValueError con un mensaje claro.

    Si hay coma, es el separador decimal y los puntos son de miles ("1.050,5").
    Si no hay coma, el punto es decimal ("105.5").
    """
    text = (raw or "").strip().replace(" ", "")
    if not text:
        raise ValueError("Ingresa una superficie.")
    if "," in text:
        text = text.replace(".", "").replace(",", ".")
    try:
        value = float(text)
    except ValueError:
        raise ValueError("Ingresa un número válido.") from None
    if value != value or value in (float("inf"), float("-inf")) or value <= 0:
        raise ValueError("Ingresa una superficie mayor que 0.")
    if value > MAX_M2:
        raise ValueError(f"La superficie máxima es {MAX_M2:,} m².".replace(",", "."))
    return value


def pesos(value: float) -> str:
    """Formato colombiano: $ 1.572.055.556 (con signo - si es negativo)."""
    sign = "-" if value < 0 else ""
    return f"{sign}$ {abs(round(value)):,}".replace(",", ".")


def _get(path: str) -> requests.Response:
    try:
        return requests.get(f"{settings.API_URL}{path}", timeout=settings.API_TIMEOUT)
    except requests.RequestException:
        raise ApiError("No se pudo conectar con la API.", 502) from None


def _error_detail(response: requests.Response) -> str:
    try:
        detail = response.json().get("detail")
    except ValueError:
        detail = None
    if isinstance(detail, list) and detail:
        detail = detail[0].get("msg")
    return detail if isinstance(detail, str) else f"La API respondió con error {response.status_code}."


def obtener_estado() -> dict:
    response = _get("/")
    if not response.ok:
        raise ApiError(_error_detail(response), 502)
    return response.json()


def predecir(m2: float) -> dict:
    try:
        response = requests.post(
            f"{settings.API_URL}/predict",
            json={"superficie_m2": m2},
            timeout=settings.API_TIMEOUT,
        )
    except requests.RequestException:
        raise ApiError("No se pudo conectar con la API.", 502) from None

    if response.status_code == 422:
        raise ApiError(_error_detail(response), 400)
    if not response.ok:
        raise ApiError(_error_detail(response), 502)

    data = response.json()
    precio = float(data["precio_estimado_cop"])
    negativo = precio < 0
    fuera = bool(data.get("fuera_de_rango_entrenamiento"))

    nota = ""
    if negativo:
        nota = ("La fórmula del modelo da un valor negativo para esta superficie: "
                "está muy por debajo del rango con el que se entrenó (70–150 m²).")
    elif fuera:
        nota = ("Esta superficie está fuera del rango con el que se entrenó el modelo "
                "(70–150 m²); la estimación es menos fiable.")

    return {
        "superficie_m2": data["superficie_m2"],
        "precio_estimado_cop": precio,
        "precio_por_m2_cop": float(data["precio_por_m2_cop"]),
        "precio_formato": pesos(precio),
        "por_m2_formato": pesos(float(data["precio_por_m2_cop"])),
        "negativo": negativo,
        "nota": nota,
    }
