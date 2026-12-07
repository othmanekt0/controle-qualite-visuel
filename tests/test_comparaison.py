import csv
import json
import unittest
from pathlib import Path

from src.donnees import MANIFESTE


class ComparaisonTest(unittest.TestCase):
    def test_memes_photos_et_comptage_des_erreurs(self):
        with MANIFESTE.open(encoding="utf-8", newline="") as source:
            validation = [(r["photo"], r["classe"]) for r in csv.DictReader(source)
                          if r["partition"] == "validation"]
        dossier = Path("docs/resultats")
        with (dossier / "validation-appariee.csv").open(encoding="utf-8", newline="") as source:
            lignes = list(csv.DictReader(source))
        self.assertEqual([(r["photo"], r["classe"]) for r in lignes], validation)
        self.assertEqual(len(validation), 193)
        rapport = json.loads((dossier / "comparaison-v1.json").read_text(encoding="utf-8"))
        for nom in ("reference", "candidat"):
            fp = fn = 0
            for ligne in lignes:
                score = float(ligne["score_" + nom])
                self.assertTrue(0 <= score <= 1)
                defectueuse = ligne["classe"] == "defectueuse"
                fp += score >= .5 and not defectueuse
                fn += score < .5 and defectueuse
            self.assertEqual((fp, fn), (rapport[nom]["fausses_alertes"], rapport[nom]["defauts_manques"]))
