from unittest.mock import MagicMock, patch

import requests
from django.test import SimpleTestCase, override_settings

from .services import ApiError, parse_m2, pesos, predecir


def respuesta(status=200, payload=None):
    r = MagicMock()
    r.status_code = status
    r.ok = status < 400
    r.json.return_value = payload or {}
    return r


API_OK = {
    "superficie_m2": 105.0,
    "precio_estimado_cop": 1572055555.56,
    "precio_por_m2_cop": 14972.0,
    "fuera_de_rango_entrenamiento": False,
}


class UtilidadesTests(SimpleTestCase):
    def test_parse_m2(self):
        self.assertEqual(parse_m2("105"), 105)
        self.assertEqual(parse_m2("105.5"), 105.5)
        self.assertEqual(parse_m2("1.050,5"), 1050.5)
        self.assertEqual(parse_m2(" 20 "), 20)

    def test_parse_m2_invalido(self):
        for malo in ("", None, "abc", "0", "-5", "nan", "inf", "999999999"):
            with self.subTest(valor=malo), self.assertRaises(ValueError):
                parse_m2(malo)

    def test_pesos(self):
        self.assertEqual(pesos(1572055555.56), "$ 1.572.055.556")
        self.assertEqual(pesos(-553444444.4), "-$ 553.444.444")


class ServicioTests(SimpleTestCase):
    @patch("estimador.services.requests.post")
    def test_prediccion_normal(self, post):
        post.return_value = respuesta(200, API_OK)
        r = predecir(105)
        self.assertEqual(r["precio_formato"], "$ 1.572.055.556")
        self.assertFalse(r["negativo"])
        self.assertEqual(r["nota"], "")

    @patch("estimador.services.requests.post")
    def test_prediccion_negativa_trae_nota(self, post):
        post.return_value = respuesta(200, {**API_OK, "precio_estimado_cop": -553444444.0,
                                            "fuera_de_rango_entrenamiento": True})
        r = predecir(40)
        self.assertTrue(r["negativo"])
        self.assertIn("negativo", r["nota"])

    @patch("estimador.services.requests.post", side_effect=requests.ConnectionError)
    def test_api_caida(self, _):
        with self.assertRaises(ApiError) as ctx:
            predecir(100)
        self.assertEqual(ctx.exception.status, 502)


@override_settings(API_URL="http://api.test")
class VistasTests(SimpleTestCase):
    def test_index_carga(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Cuánto vale tu espacio")

    @patch("estimador.services.requests.post")
    def test_calcular_json(self, post):
        post.return_value = respuesta(200, API_OK)
        r = self.client.get("/api/calcular/", {"m2": "105"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["precio_formato"], "$ 1.572.055.556")

    def test_calcular_valor_invalido(self):
        r = self.client.get("/api/calcular/", {"m2": "abc"})
        self.assertEqual(r.status_code, 400)
        self.assertIn("error", r.json())

    @patch("estimador.services.requests.post", side_effect=requests.ConnectionError)
    def test_calcular_api_caida(self, _):
        r = self.client.get("/api/calcular/", {"m2": "100"})
        self.assertEqual(r.status_code, 502)

    @patch("estimador.services.requests.post")
    def test_formulario_sin_js(self, post):
        post.return_value = respuesta(200, API_OK)
        r = self.client.post("/", {"m2": "105"})
        self.assertContains(r, "$ 1.572.055.556")

    @patch("estimador.services.requests.get")
    def test_estado(self, get):
        get.return_value = respuesta(200, {"pendiente_m": 32700000.0})
        r = self.client.get("/api/estado/")
        self.assertTrue(r.json()["ok"])
