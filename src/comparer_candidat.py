"""Entraîner la tête sur 710 photos et comparer les deux modèles sur 193 paires."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.preprocessing import StandardScaler
from torchvision.models import mobilenet_v3_small

from . import candidat, reference
from .donnees import ARCHIVE, MANIFESTE, MANIFESTE_SHA, PREFIX, SEED, verifier_archive
from .entrainer_reference import RAPPORT, ecrire_json

DOSSIER = Path("docs/resultats")
POIDS_INITIAUX = Path("models/mobilenet_v3_small-047dcff4.pth")
SHA_POIDS = "047dcff4addef86ea5bc2eff13c9614dc11f47ab1160d0a71a25e7db994f4e1f"


def lots(archive, lignes):
    for debut in range(0, len(lignes), 16):
        contenus = []
        for ligne in lignes[debut:debut + 16]:
            contenu = archive.read(PREFIX + ligne["photo"])
            if hashlib.sha256(contenu).hexdigest() != ligne["sha256"]:
                raise ValueError(f"Photo différente du manifeste : {ligne['photo']}")
            contenus.append(contenu)
        yield torch.stack([candidat.preparer_photo(c) for c in contenus]), contenus


def mesurer(verites, scores):
    predictions = np.asarray(scores) >= .5
    vn, fp, fn, vp = map(int, confusion_matrix(verites, predictions, labels=[0, 1]).ravel())
    return {"conformes_reconnues": vn, "fausses_alertes": fp, "defauts_manques": fn,
            "defauts_detectes": vp, "rappel_defauts": vp / (vp + fn),
            "precision_alertes": vp / (vp + fp) if vp + fp else 0.,
            "f1_macro": float(f1_score(verites, predictions, average="macro")),
            "exactitude": float(np.mean(verites == predictions))}


@torch.inference_mode()
def main(regularisation_inverse=1.0):
    verifier_archive()
    if hashlib.sha256(MANIFESTE.read_bytes()).hexdigest() != MANIFESTE_SHA:
        raise ValueError("Partitions différentes de la référence.")
    if hashlib.sha256(POIDS_INITIAUX.read_bytes()).hexdigest() != SHA_POIDS:
        raise ValueError("Empreinte inattendue pour les poids ImageNet.")
    with MANIFESTE.open(newline="", encoding="utf-8") as fichier:
        lignes = list(csv.DictReader(fichier))
    train = [r for r in lignes if r["partition"] == "apprentissage"]
    val = [r for r in lignes if r["partition"] == "validation"]
    torch.set_num_threads(2)
    torch.manual_seed(SEED)
    reseau = mobilenet_v3_small(weights=None)
    reseau.load_state_dict(torch.load(POIDS_INITIAUX, map_location="cpu", weights_only=True))
    reseau.classifier = torch.nn.Identity()
    reseau.eval()
    with ZipFile(ARCHIVE) as archive:
        x = np.concatenate([reseau(images).double().numpy() for images, _ in lots(archive, train)])
    y_train = [r["classe"] == "defectueuse" for r in train]
    normalisation = StandardScaler().fit(x)
    tete = LogisticRegression(C=regularisation_inverse, solver="liblinear", random_state=SEED, max_iter=1000)
    tete.fit(normalisation.transform(x), y_train)
    # Replier la standardisation dans la tête linéaire pour l'inférence autonome.
    coeff = tete.coef_[0] / normalisation.scale_
    biais = float(tete.intercept_[0] - coeff @ normalisation.mean_)
    torch.save({"extracteur": reseau.state_dict(), "coefficients": torch.from_numpy(coeff),
                "interception": biais}, candidat.MODELE)

    recharge = candidat.charger_modele()
    initial = json.loads(reference.MODELE.read_text(encoding="utf-8"))
    scores_ref, scores_cand = [], []
    with ZipFile(ARCHIVE) as archive:
        for images, contenus in lots(archive, val):
            s = candidat.scores(recharge, images)
            attendu = tete.predict_proba(normalisation.transform(reseau(images).double().numpy()))[:, 1]
            np.testing.assert_allclose(s, attendu, rtol=0, atol=1e-10)
            scores_cand.extend(s)
            scores_ref.extend(reference.predire(c, initial)["score_defaut"] for c in contenus)
    y_val = np.array([r["classe"] == "defectueuse" for r in val])
    ref, cand = mesurer(y_val, scores_ref), mesurer(y_val, scores_cand)
    precedent = json.loads(RAPPORT.read_text(encoding="utf-8"))
    for cle, valeur in ref.items():
        np.testing.assert_allclose(valeur, precedent[cle], rtol=0, atol=1e-12)
    ref_ok = (np.asarray(scores_ref) >= .5) == y_val
    cand_ok = (np.asarray(scores_cand) >= .5) == y_val
    retenu = (cand["rappel_defauts"] >= .90 and cand["precision_alertes"] >= .85
              and cand["defauts_manques"] <= ref["defauts_manques"] and cand["f1_macro"] > ref["f1_macro"])
    rapport = {"sha256_manifeste": MANIFESTE_SHA, "poids_imagenet_sha256": SHA_POIDS,
               "graine": SEED, "apprentissage": len(train), "validation": len(val), "seuil": .5,
               "reference": ref, "candidat": cand,
               "erreurs_corrigees": int(np.sum(~ref_ok & cand_ok)),
               "nouvelles_erreurs": int(np.sum(ref_ok & ~cand_ok)),
               "modele_retenu_sur_validation": candidat.VERSION if retenu else reference.VERSION}
    ecrire_json(DOSSIER / "comparaison-v1.json", rapport)
    with (DOSSIER / "validation-appariee.csv").open("w", encoding="utf-8", newline="") as fichier:
        writer = csv.writer(fichier, lineterminator="\n")
        writer.writerow(["photo", "classe", "score_reference", "score_candidat"])
        writer.writerows((r["photo"], r["classe"], a, b) for r, a, b in zip(val, scores_ref, scores_cand, strict=True))
    print(json.dumps(rapport, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regularisation-inverse", type=float, default=1.0)
    main(parser.parse_args().regularisation_inverse)
