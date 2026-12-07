import json
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient

from api import main
from src import agent_lots


class LotTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = cls.enterClassContext(TemporaryDirectory())
        cls.base = Path(temp) / "lots.sqlite3"
        cls.enterClassContext(patch.dict(os.environ, {"CQ_CLE_CONTROLEUR": "ctrl-test", "CQ_CLE_LECTEUR": "lect-test",
                                                       "CQ_BASE_LOTS": str(cls.base), "CQ_OLLAMA_MODELE": ""}))
        cls.api = cls.enterClassContext(TestClient(main.creer_app(), headers={"X-API-Key": "ctrl-test"}))
        cls.photos = [("photos", ("piece.jpeg", (main.RACINE / "data/sample" / nom).read_bytes(), "image/jpeg"))
                      for nom in ("ok_front/cast_ok_0_1450.jpeg", "def_front/cast_def_0_238.jpeg")]
        cls.invalide = ("photos", ("illisible.jpeg", b"invalide", "image/jpeg"))

    def test_parcours_mixte(self):
        rep = self.api.post("/v1/lots", files=[*self.photos, self.invalide])
        self.assertEqual(rep.status_code, 201)
        lot = rep.json()
        self.assertEqual(lot["version"], "candidat-v2")
        self.assertEqual([r["numero"] for r in lot["photos"]], [1, 2, 3])
        self.assertEqual([r.get("verdict") for r in lot["photos"]], ["conforme", "defectueuse", None])
        self.assertEqual(lot["photos"][2]["erreur"], "IMAGE_ILLISIBLE")
        self.assertEqual(lot["compteurs"], dict(photos=3, defectueuses=1, conformes=1, erreurs=1))
        self.assertEqual(lot["etat"], "brouillon")
        self.assertTrue(lot["question"])
        chemin = "/v1/lots/" + lot["id"]
        lecteur = {"X-API-Key": "lect-test"}
        self.assertEqual(self.api.get(chemin, headers=lecteur).json(), lot)
        confirmation = chemin + "/confirmation"
        for corps in ({}, {"confirmer": False}, {"confirmer": "true"}):
            self.assertEqual(self.api.post(confirmation, json=corps).status_code, 422)
        oui = {"confirmer": True}
        self.assertEqual(self.api.post(confirmation, headers=lecteur, json=oui).status_code, 403)
        self.assertEqual(self.api.get(chemin).json()["etat"], "brouillon")
        with ThreadPoolExecutor(max_workers=2) as pool:
            resultats = list(pool.map(lambda _: self.api.post(confirmation, json=oui).json(), range(2)))
        final = resultats[0]
        self.assertEqual(resultats[1], final)
        self.assertEqual(final["etat"], "confirme")
        self.assertTrue(final["confirme_le"])
        self.assertIsNone(final["question"])
        self.assertEqual(final["photos"], lot["photos"])
        with TestClient(main.creer_app()) as autre:
            self.assertEqual(autre.get(chemin, headers=lecteur).json(), final)

    def test_lots_refuses(self):
        for fichiers, statut in [([], 422), ([self.invalide], 422), ([self.invalide] * 21, 413)]:
            self.assertEqual(self.api.post("/v1/lots", files=fichiers).status_code, statut)
        for cle, statut in [("", 401), ("lect-test", 403)]:
            self.assertEqual(self.api.post("/v1/lots", headers={"X-API-Key": cle}, files=self.photos).status_code, statut)
        for rep in [self.api.get("/v1/lots/inconnu"),
                    self.api.post("/v1/lots/inconnu/confirmation", json={"confirmer": True})]:
            self.assertEqual(rep.status_code, 404)
        with patch.object(main, "MAX_LOT_OCTETS", 1):
            self.assertEqual(self.api.post("/v1/lots", files=self.photos).status_code, 413)

    def test_format_et_seuil(self):
        fichier = ("photos", ("texte", b"abc", "text/plain"))
        with patch("api.main.scores", return_value=[0.5]):
            lot = self.api.post("/v1/lots", files=[self.photos[0], fichier]).json()
        self.assertEqual(lot["photos"][0]["verdict"], "defectueuse")
        self.assertEqual(lot["photos"][1]["erreur"], "FORMAT_NON_PRIS_EN_CHARGE")

    def test_redaction_contrainte(self):
        compteurs = dict(photos=1, conformes=1, defectueuses=0, erreurs=0)
        secours, _ = agent_lots.rediger(compteurs, "", 11434)
        def simuler(req, timeout):
            choix = json.loads(req.data)["format"]["properties"]
            phrases = {k: v["enum"][1] for k, v in choix.items()}
            return BytesIO(json.dumps({"message": {"content": json.dumps(phrases)}}).encode())
        with patch("src.agent_lots.urlopen", side_effect=simuler):
            texte, origine = agent_lots.rediger(compteurs, "test", 11434)
            self.assertIn("Aucun fichier en erreur.", texte)
            self.assertEqual(origine, "ollama/test")
        for reponse in (OSError(), BytesIO(b'{"message":{"content":"{}"}}')):
            with patch("src.agent_lots.urlopen", side_effect=reponse if isinstance(reponse, OSError) else None,
                       return_value=reponse):
                self.assertEqual(agent_lots.rediger(compteurs, "test", 11434), (secours, "gabarit_secours"))
