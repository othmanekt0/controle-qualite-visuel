import csv
import hashlib
import json
import subprocess
import sys
import unittest
from collections import defaultdict
from pathlib import Path

import numpy as np

from src.donnees import MANIFESTE, MANIFESTE_SHA, groupes_visuels
from src.reference import MODELE, predire


class ReferenceTest(unittest.TestCase):
    def test_manifeste_fige_et_groupes_indivisibles(self):
        self.assertEqual(hashlib.sha256(MANIFESTE.read_bytes()).hexdigest(), MANIFESTE_SHA)
        with MANIFESTE.open(encoding="utf-8", newline="") as source:
            rows = list(csv.DictReader(source))
        self.assertEqual(len({r["photo"] for r in rows}), 1300)
        groupes = defaultdict(set)
        demo = set()
        for r in rows:
            groupes[r["groupe"]].add(r["partition"])
            if r["partition"] == "demonstration":
                demo.add(r["photo"])
        self.assertTrue(all(len(parts) == 1 for parts in groupes.values()))
        sample = Path("data/sample")
        self.assertEqual(demo, {p.relative_to(sample).as_posix() for p in sample.rglob("*.jpeg")})

    def test_rotation_et_eclairage(self):
        rng = np.random.default_rng(22)
        a, b = rng.integers(0, 230, size=(2, 32, 32), dtype=np.uint8)
        groupes = groupes_visuels([a, np.rot90(a) + 5, b])
        self.assertEqual(groupes[0], groupes[1])
        self.assertNotEqual(groupes[0], groupes[2])

    def test_contrat_sur_les_deux_classes(self):
        modele = json.loads(MODELE.read_text(encoding="utf-8"))
        for classe in ("ok_front", "def_front"):
            photo = next((Path("data/sample") / classe).glob("*.jpeg")).read_bytes()
            resultat = predire(photo, modele)
            self.assertEqual(resultat["id"], hashlib.sha256(photo).hexdigest())
            self.assertEqual(resultat["version"], "reference-v1")
            self.assertTrue(0 <= resultat["score_defaut"] <= 1)
            self.assertEqual(resultat["verdict"], "defectueuse" if resultat["score_defaut"] >= .5 else "conforme")

    def test_fichier_illisible(self):
        sortie = subprocess.run([sys.executable, "-m", "src.reference", "README.md"],
                                capture_output=True, text=True)
        self.assertEqual(sortie.returncode, 2)
        self.assertEqual(json.loads(sortie.stdout)["erreur"], "IMAGE_ILLISIBLE")
