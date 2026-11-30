import sys
import unittest
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import detector  # noqa: E402


class DetectorTests(unittest.TestCase):
    def test_clasificador_carga(self):
        self.assertFalse(detector.get_cascade().empty())

    def test_decodifica_imagen_valida(self):
        ok, buf = cv2.imencode(".jpg", np.zeros((50, 60, 3), dtype=np.uint8))
        self.assertTrue(ok)
        self.assertEqual(detector.decode_image(buf.tobytes()).shape, (50, 60, 3))

    def test_rechaza_datos_invalidos(self):
        for malo in (b"", b"esto no es una imagen"):
            with self.subTest(datos=malo), self.assertRaises(ValueError):
                detector.decode_image(malo)

    def test_imagen_sin_rostros(self):
        self.assertEqual(detector.detect_faces(np.zeros((300, 300, 3), dtype=np.uint8)), [])

    def test_foto_del_profesor_tiene_rostros(self):
        image = detector.decode_image((ROOT / "foto.webp").read_bytes())
        faces = detector.detect_faces(image)
        self.assertGreater(len(faces), 5)
        h, w = image.shape[:2]
        for f in faces:  # las cajas deben caer dentro de la imagen original
            self.assertTrue(0 <= f["x"] and f["x"] + f["w"] <= w + 2)
            self.assertTrue(0 <= f["y"] and f["y"] + f["h"] <= h + 2)

    def test_imagen_grande_devuelve_cajas_en_coordenadas_originales(self):
        image = detector.decode_image((ROOT / "foto.webp").read_bytes())
        big = cv2.resize(image, None, fx=2.5, fy=2.5)  # supera MAX_SIDE
        faces = detector.detect_faces(big)
        self.assertGreater(len(faces), 5)
        h, w = big.shape[:2]
        self.assertTrue(all(f["x"] + f["w"] <= w + 3 and f["y"] + f["h"] <= h + 3 for f in faces))


if __name__ == "__main__":
    unittest.main()
