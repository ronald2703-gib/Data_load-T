from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_http_methods

from .services import ApiError, obtener_estado, parse_m2, predecir


@require_http_methods(["GET", "POST"])
def index(request):
    """Página principal. El POST es el respaldo si el navegador no ejecuta JavaScript."""
    contexto = {"m2": "105", "resultado": None, "error": ""}

    if request.method == "POST":
        contexto["m2"] = request.POST.get("m2", "").strip()
        try:
            contexto["resultado"] = predecir(parse_m2(contexto["m2"]))
        except ValueError as exc:
            contexto["error"] = str(exc)
        except ApiError as exc:
            contexto["error"] = exc.message

    return render(request, "estimador/index.html", contexto)


@require_GET
def calcular(request):
    """Endpoint JSON que usa el JavaScript de la página: /api/calcular/?m2=105"""
    try:
        return JsonResponse(predecir(parse_m2(request.GET.get("m2"))))
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    except ApiError as exc:
        return JsonResponse({"error": exc.message}, status=exc.status)


@require_GET
def estado(request):
    """Indica si la API responde y devuelve la pendiente del modelo."""
    try:
        info = obtener_estado()
    except ApiError as exc:
        return JsonResponse({"ok": False, "error": exc.message}, status=exc.status)
    return JsonResponse({"ok": True, "pendiente_m": info.get("pendiente_m")})
