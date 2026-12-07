"""Ajuster la référence sur l'apprentissage initial puis mesurer sur validation."""

import argparse
import csv
import hashlib
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from sklearn.preprocessing import StandardScaler

from .donnees import ARCHIVE, ARCHIVE_SHA, MANIFESTE, MANIFESTE_SHA, PREFIX, SEED, verifier_archive
from .reference import MODELE, VERSION, caracteristiques, predire

RAPPORT = Path("docs/resultats/reference-v1.json")


def charger(archive, lignes, partition):
    donnees, cibles = [], []
    for ligne in lignes:
        if ligne["partition"] != partition:
            continue
        contenu = archive.read(PREFIX + ligne["photo"])
        if hashlib.sha256(contenu).hexdigest() != ligne["sha256"]:
            raise ValueError(f"Empreinte invalide pour {ligne['photo']}")
        with Image.open(BytesIO(contenu)) as image:
            donnees.append(caracteristiques(image))
        cibles.append(int(ligne["classe"] == "defectueuse"))
    return np.array(donnees), np.array(cibles)


def ecrire_json(path, objet):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(objet, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode())


def main(regularisation_inverse=1.0):
    verifier_archive()
    if hashlib.sha256(MANIFESTE.read_bytes()).hexdigest() != MANIFESTE_SHA:
        raise ValueError("Le manifeste a changé. Vérifier les partitions avant entraînement.")
    with MANIFESTE.open(encoding="utf-8", newline="") as source:
        lignes = list(csv.DictReader(source))
    with ZipFile(ARCHIVE) as archive:
        x_train, y_train = charger(archive, lignes, "apprentissage")
        x_val, y_val = charger(archive, lignes, "validation")
    normalisation = StandardScaler().fit(x_train)
    clf = LogisticRegression(C=regularisation_inverse, solver="liblinear", max_iter=1000, random_state=SEED)
    clf.fit(normalisation.transform(x_train), y_train)
    scores = clf.predict_proba(normalisation.transform(x_val))[:, 1]
    seuil = 0.5
    predictions = scores >= seuil
    modele = {"version": VERSION, "seuil": seuil, "moyennes": normalisation.mean_.tolist(),
              "echelles": normalisation.scale_.tolist(), "coefficients": clf.coef_[0].tolist(),
              "interception": float(clf.intercept_[0])}
    ecrire_json(MODELE, modele)
    recharge = json.loads(MODELE.read_text(encoding="utf-8"))
    with ZipFile(ARCHIVE) as archive:
        sorties = [predire(archive.read(PREFIX + r["photo"]), recharge)["score_defaut"]
                   for r in lignes if r["partition"] == "validation"]
    np.testing.assert_allclose(sorties, scores, atol=1e-12, rtol=0)
    vp_conformes, fausses_alertes, defauts_manques, vrais_defauts = map(
        int, confusion_matrix(y_val, predictions, labels=[0, 1]).ravel())
    rapport = {"version": VERSION, "graine": SEED, "sha256_archive": ARCHIVE_SHA,
               "sha256_manifeste": hashlib.sha256(MANIFESTE.read_bytes()).hexdigest(),
               "seuil": seuil, "apprentissage": len(y_train), "validation": len(y_val),
               "conformes_reconnues": vp_conformes, "fausses_alertes": fausses_alertes,
               "defauts_manques": defauts_manques, "defauts_detectes": vrais_defauts,
               "rappel_defauts": recall_score(y_val, predictions),
               "precision_alertes": precision_score(y_val, predictions, zero_division=0),
               "f1_macro": float(f1_score(y_val, predictions, average="macro")),
               "exactitude": float(np.mean(predictions == y_val))}
    ecrire_json(RAPPORT, rapport)
    print(json.dumps(rapport, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regularisation-inverse", type=float, default=1.0)
    main(parser.parse_args().regularisation_inverse)
