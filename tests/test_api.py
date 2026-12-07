import os
import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image

from api import main


class ApiPhotoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = Path(cls.enterClassContext(TemporaryDirectory())) / "rapports.sqlite3"
        config = {"CQ_BASE_LOTS": str(base), "CQ_CLE_CONTROLEUR": "test-controleur", "CQ_CLE_LECTEUR": "test-lecteur",
                  "CQ_ORIGINES": "http://localhost:8501"}
        cls.enterClassContext(patch.dict(os.environ, config))
        cls.client = cls.enterClassContext(TestClient(main.creer_app()))
        cls.photo = (main.RACINE / "data/sample/def_front/cast_def_0_238.jpeg").read_bytes()

    def envoyer(self, contenu, mime="image/jpeg", cle="test-controleur"):
        return self.client.post("/v1/predict", files={"photo": ("piece", contenu, mime)},
                                headers={"X-API-Key": cle})

    def test_jpeg_et_png(self):
        png = BytesIO()
        with Image.open(BytesIO(self.photo)) as image:
            image.save(png, format="PNG")
        jpeg = self.envoyer(self.photo)
        copie = self.envoyer(png.getvalue(), "image/png")
        self.assertEqual(jpeg.status_code, 200)
        self.assertEqual(copie.json(), jpeg.json())
        resultat = jpeg.json()
        self.assertEqual(resultat["version"], "candidat-v2")
        self.assertEqual(resultat["seuil"], 0.5)
        self.assertTrue(0 <= resultat["score_defaut"] <= 1)
        self.assertAlmostEqual(resultat["score_defaut"], 0.9969347928397947, places=5)
        self.assertEqual(resultat["verdict"], "defectueuse" if resultat["score_defaut"] >= .5 else "conforme")

    def test_roles(self):
        for headers in ({}, {"X-API-Key": "incorrecte"}):
            self.assertEqual(self.client.get("/v1/modele", headers=headers).status_code, 401)
        self.assertEqual(self.client.get("/v1/modele", headers={"X-API-Key": "test-lecteur"}).json(),
                         {"version": "candidat-v2", "seuil": 0.5})
        self.assertEqual(self.envoyer(self.photo, cle="test-lecteur").status_code, 403)

    def test_fichiers_invalides(self):
        for contenu, mime, statut, code in [(b"", "image/jpeg", 422, "IMAGE_ILLISIBLE"),
                                            (b"abc", "text/plain", 415, "FORMAT_NON_PRIS_EN_CHARGE"),
                                            (self.photo, "image/png", 415, "FORMAT_INCOHERENT")]:
            with self.subTest(code=code):
                rep = self.envoyer(contenu, mime)
                self.assertEqual((rep.status_code, rep.json()["detail"]["code"]), (statut, code))
        with patch.object(main, "MAX_OCTETS", len(self.photo) - 1):
            self.assertEqual(self.envoyer(self.photo).status_code, 413)
        with patch.object(main, "MAX_PIXELS", 100):
            self.assertEqual(self.envoyer(self.photo).status_code, 413)
        manquante = self.client.post("/v1/predict", headers={"X-API-Key": "test-controleur"})
        self.assertEqual(manquante.status_code, 422)

    def test_origines(self):
        for origine, statut in [("http://localhost:8501", 200), ("http://ailleurs.invalid", 400)]:
            prevol = self.client.options("/v1/predict", headers={
                "Origin": origine, "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "X-API-Key",
            })
            self.assertEqual(prevol.status_code, statut)
            self.assertEqual(prevol.headers.get("access-control-allow-origin"), origine if statut == 200 else None)

    def test_demarrage_refuse_si_configuration_invalide(self):
        with patch.dict(os.environ, {"CQ_CLE_CONTROLEUR": ""}):
            with self.assertRaisesRegex(RuntimeError, "Configurer"), TestClient(main.creer_app()):
                pass
        with patch("api.main.hashlib.sha256") as hachage:
            hachage.return_value.hexdigest.return_value = "different"
            with self.assertRaisesRegex(RuntimeError, "qualification finale"), TestClient(main.creer_app()):
                pass
