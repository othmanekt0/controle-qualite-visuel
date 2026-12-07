"""Comparer la tête MobileNetV3 initiale à une tête ajustée sur le lot enrichi."""

import argparse
import csv
import hashlib
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from . import candidat
from .comparer_candidat import DOSSIER, lots, mesurer
from .donnees import ARCHIVE, MANIFESTE, MANIFESTE_SHA, SEED, verifier_archive
from .entrainer_reference import ecrire_json

V2 = Path("models/candidat-v2.pt")
RAPPORT = DOSSIER / "reentrainement.json"
PAIRES = DOSSIER / "validation-reentrainement.csv"


def promouvoir(actuel, nouveau):
    return (nouveau["rappel_defauts"] >= .90 and nouveau["precision_alertes"] >= .85
            and nouveau["defauts_manques"] <= actuel["defauts_manques"]
            and nouveau["f1_macro"] > actuel["f1_macro"])


@torch.inference_mode()
def main(c):
    verifier_archive()
    if hashlib.sha256(MANIFESTE.read_bytes()).hexdigest() != MANIFESTE_SHA:
        raise ValueError("Le manifeste de l'étape 4 a changé.")
    with MANIFESTE.open(encoding="utf-8", newline="") as fichier:
        lignes = list(csv.DictReader(fichier))
    initial = [r for r in lignes if r["partition"] == "apprentissage"]
    ajout = [r for r in lignes if r["partition"] == "enrichissement"]
    validation = [r for r in lignes if r["partition"] == "validation"]
    train = initial + ajout
    torch.set_num_threads(2)
    torch.manual_seed(SEED)
    v1 = candidat.charger_modele()
    extracteur = v1[0]
    with ZipFile(ARCHIVE) as archive:
        x = np.concatenate([extracteur(images).double().numpy() for images, _ in lots(archive, train)])
    normalisation = StandardScaler().fit(x)
    tete = LogisticRegression(C=c, solver="liblinear", random_state=SEED, max_iter=1000)
    tete.fit(normalisation.transform(x), [r["classe"] == "defectueuse" for r in train])
    coeff = tete.coef_[0] / normalisation.scale_
    biais = float(tete.intercept_[0] - coeff @ normalisation.mean_)
    torch.save({"extracteur": extracteur.state_dict(), "coefficients": torch.from_numpy(coeff),
                "interception": biais}, V2)
    etat = torch.load(V2, map_location="cpu", weights_only=True)
    reseau = candidat.construire_reseau()
    reseau.load_state_dict(etat["extracteur"])
    v2 = (reseau, etat["coefficients"], etat["interception"])
    anciens, nouveaux = [], []
    with ZipFile(ARCHIVE) as archive:
        for images, _ in lots(archive, validation):
            scores = candidat.scores(v2, images)
            attendu = tete.predict_proba(normalisation.transform(extracteur(images).double().numpy()))[:, 1]
            np.testing.assert_allclose(scores, attendu, rtol=0, atol=1e-10)
            nouveaux.extend(scores)
            anciens.extend(candidat.scores(v1, images))
    with (DOSSIER / "validation-appariee.csv").open(encoding="utf-8", newline="") as source:
        precedent = list(csv.DictReader(source))
    if [r["photo"] for r in validation] != [r["photo"] for r in precedent]:
        raise ValueError("Validation différente de celle de l'étape 5.")
    np.testing.assert_allclose(anciens, [float(r["score_candidat"]) for r in precedent], rtol=0, atol=1e-10)
    verite = np.array([r["classe"] == "defectueuse" for r in validation])
    m1, m2 = mesurer(verite, anciens), mesurer(verite, nouveaux)
    ok1 = (np.asarray(anciens) >= .5) == verite
    ok2 = (np.asarray(nouveaux) >= .5) == verite
    decision = "candidat-v2" if promouvoir(m1, m2) else "candidat-v1"
    rapport = {"initial": len(initial), "ajout": len(ajout), "total_v2": len(train),
               "validation": len(validation), "seuil": .5, "graine": SEED, "C": c,
               "sha256_manifeste": MANIFESTE_SHA, "candidat-v1": m1, "candidat-v2": m2,
               "corrigees": int(np.sum(~ok1 & ok2)), "introduites": int(np.sum(ok1 & ~ok2)),
               "champion": decision,
               "empreintes": {p.stem: hashlib.sha256(p.read_bytes()).hexdigest() for p in (candidat.MODELE, V2)}}
    with PAIRES.open("w", encoding="utf-8", newline="") as fichier:
        writer = csv.writer(fichier, lineterminator="\n")
        writer.writerow(["photo", "classe", "score_v1", "score_v2"])
        writer.writerows((r["photo"], r["classe"], a, b) for r, a, b in zip(validation, anciens, nouveaux, strict=True))
    ecrire_json(RAPPORT, rapport)
    print(RAPPORT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regularisation-inverse", default=1.0, type=float)
    main(parser.parse_args().regularisation_inverse)
