import csv
import json
import unittest
from pathlib import Path

from src.donnees import MANIFESTE


class TestRapportFinal(unittest.TestCase):
    def test_predictions_et_indicateurs_publies(self):
        with MANIFESTE.open(newline="", encoding="utf-8") as fichier:
            manifeste = list(csv.DictReader(fichier))
        test = [r for r in manifeste if r["partition"] == "test"]
        autres_groupes = {r["groupe"] for r in manifeste if r["partition"] != "test"}
        self.assertTrue(autres_groupes.isdisjoint(r["groupe"] for r in test))
        dossier = Path("docs/resultats")
        rapport = json.loads((dossier / "test-final-v2.json").read_text(encoding="utf-8"))
        with (dossier / "predictions-test-final-v2.csv").open(newline="", encoding="utf-8") as fichier:
            predictions = list(csv.DictReader(fichier))
        self.assertEqual(len(predictions), 193)
        self.assertEqual(rapport["seuil"], 0.5)
        self.assertEqual(rapport["photos"], len(predictions))
        self.assertEqual(rapport["couverture"], 1)
        vp = fp = vn = fn = 0
        for ligne, origine in zip(predictions, test, strict=True):
            self.assertEqual((ligne["photo"], ligne["classe"]), (origine["photo"], origine["classe"]))
            score = float(ligne["score_defaut"])
            self.assertTrue(0 <= score <= 1)
            alerte = score >= rapport["seuil"]
            self.assertEqual(ligne["prediction"], "defectueuse" if alerte else "conforme")
            defaut = ligne["classe"] == "defectueuse"
            vp += alerte and defaut
            fp += alerte and not defaut
            vn += not alerte and not defaut
            fn += not alerte and defaut
        mesures = rapport["mesures"]
        self.assertEqual([mesures[k] for k in ("defauts_detectes", "fausses_alertes",
                                              "conformes_reconnues", "defauts_manques")], [vp, fp, vn, fn])
        self.assertAlmostEqual(mesures["rappel_defauts"], vp / (vp + fn))
        self.assertAlmostEqual(mesures["precision_alertes"], vp / (vp + fp))
        self.assertAlmostEqual(mesures["exactitude"], (vp + vn) / len(test))
        self.assertAlmostEqual(mesures["f1_macro"], vp / (2 * vp + fp + fn) + vn / (2 * vn + fp + fn))
