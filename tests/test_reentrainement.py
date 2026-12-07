import csv
import json
import unittest

from src.donnees import MANIFESTE
from src.reentrainer import PAIRES, RAPPORT, promouvoir


class ReentrainementTest(unittest.TestCase):
    def test_decision_de_remplacement(self):
        rapport = json.loads(RAPPORT.read_text(encoding="utf-8"))
        v1, v2 = rapport["candidat-v1"], rapport["candidat-v2"]
        self.assertTrue(promouvoir(v1, v2))
        for changement in ({"rappel_defauts": .89}, {"precision_alertes": .84},
                           {"defauts_manques": v1["defauts_manques"] + 1},
                           {"f1_macro": v1["f1_macro"]}):
            with self.subTest(changement=changement):
                self.assertFalse(promouvoir(v1, {**v2, **changement}))

    def test_resultats_sur_la_validation_figee(self):
        with MANIFESTE.open(encoding="utf-8", newline="") as fichier:
            manifeste = list(csv.DictReader(fichier))
        with PAIRES.open(encoding="utf-8", newline="") as fichier:
            paires = list(csv.DictReader(fichier))
        validation = [(r["photo"], r["classe"]) for r in manifeste if r["partition"] == "validation"]
        self.assertEqual([(r["photo"], r["classe"]) for r in paires], validation)
        erreurs = [{r["photo"] for r in paires if (float(r[col]) >= .5) != (r["classe"] == "defectueuse")}
                   for col in ("score_v1", "score_v2")]
        self.assertEqual(len(erreurs[0] - erreurs[1]), 1)
        self.assertEqual(len(erreurs[1] - erreurs[0]), 0)
