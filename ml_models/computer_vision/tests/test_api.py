import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

try:
    from fastapi.testclient import TestClient

    import app as app_module
except ImportError:  # fastapi/httpx no instalados
    TestClient = None


@unittest.skipIf(TestClient is None, "requiere fastapi y httpx (requirements-dev.txt)")
class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app_module.app)

    def test_health(self):
        r = self.client.get("/api/health")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["cascade_loaded"])

    def test_detect_foto(self):
        data = (ROOT / "foto.webp").read_bytes()
        r = self.client.post("/api/detect", content=data, headers={"Content-Type": "application/octet-stream"})
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertGreater(body["count"], 5)
        self.assertEqual(body["count"], len(body["faces"]))

    def test_detect_cuerpo_vacio(self):
        self.assertEqual(self.client.post("/api/detect", content=b"").status_code, 400)

    def test_detect_no_es_imagen(self):
        self.assertEqual(self.client.post("/api/detect", content=b"hola").status_code, 400)

    def test_detect_demasiado_grande(self):
        r = self.client.post("/api/detect", content=b"0" * (app_module.MAX_BYTES + 1))
        self.assertEqual(r.status_code, 413)

    def test_parametros_fuera_de_rango(self):
        r = self.client.post("/api/detect?min_neighbors=99", content=b"x")
        self.assertEqual(r.status_code, 422)


if __name__ == "__main__":
    unittest.main()
