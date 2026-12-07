"""Évaluer le champion figé à l'étape 7 sur les seules photos du test final."""

import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import mlflow
import numpy as np
import pandas as pd
from mlflow import MlflowClient
from mlflow.models import Model

from .comparer_candidat import DOSSIER, mesurer
from .donnees import ARCHIVE, MANIFESTE, MANIFESTE_SHA, PREFIX, verifier_archive
from .entrainer_reference import ecrire_json
from .reentrainer import RAPPORT
from .suivi_mlflow import NOM, empreinte

PREDICTIONS = DOSSIER / "predictions-test-final-v2.csv"
BILAN = DOSSIER / "test-final-v2.json"


def main():
    choix = json.loads(RAPPORT.read_text(encoding="utf-8"))
    if choix["champion"] != "candidat-v2" or choix["seuil"] != 0.5:
        raise ValueError("Le champion ou le seuil diffère du protocole de l’étape 8.")
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    client = MlflowClient()
    version = client.get_model_version_by_alias(NOM, "champion")
    uri = f"models:/{NOM}/{version.version}"
    dossier = Path(mlflow.artifacts.download_artifacts(artifact_uri=uri))
    poids = Model.load(str(dossier)).flavors["python_function"]["artifacts"]["poids"]["path"]
    sha = choix["empreintes"]["candidat-v2"]
    if version.tags.get("version_projet") != "candidat-v2" or empreinte(dossier / poids) != sha:
        raise ValueError("Les poids enregistrés ne correspondent pas au champion V2.")
    modele = mlflow.pyfunc.load_model(str(dossier))

    verifier_archive()
    if empreinte(MANIFESTE) != MANIFESTE_SHA:
        raise ValueError("Le manifeste figé a changé.")
    with MANIFESTE.open(newline="", encoding="utf-8") as fichier:
        test = [r for r in csv.DictReader(fichier) if r["partition"] == "test"]
    if len(test) != 193:
        raise ValueError("Le test final doit contenir 193 photos.")
    photos = []
    with ZipFile(ARCHIVE) as archive:
        for ligne in test:
            photo = archive.read(PREFIX + ligne["photo"])
            if hashlib.sha256(photo).hexdigest() != ligne["sha256"]:
                raise ValueError(f"Photo différente du manifeste : {ligne['photo']}")
            photos.append(photo)
    scores = modele.predict(pd.DataFrame({"photo": photos}))["score_defaut"].to_numpy()
    if scores.shape != (len(test),) or not np.all((0 <= scores) & (scores <= 1)):
        raise ValueError("Une prédiction est manquante ou hors limites.")
    mesures = mesurer(np.array([r["classe"] == "defectueuse" for r in test]), scores)
    with PREDICTIONS.open("w", newline="", encoding="utf-8") as fichier:
        writer = csv.writer(fichier, lineterminator="\n")
        writer.writerow(["photo", "classe", "score_defaut", "prediction"])
        for ligne, score in zip(test, scores, strict=True):
            prediction = "defectueuse" if score >= choix["seuil"] else "conforme"
            writer.writerow([ligne["photo"], ligne["classe"], score, prediction])
    rapport = {"champion": choix["champion"], "sha256_modele": sha, "sha256_manifeste": MANIFESTE_SHA,
               "seuil": choix["seuil"], "partition": "test", "photos": len(test),
               "couverture": len(scores) / len(test), "mesures": mesures,
               "cibles_atteintes": mesures["rappel_defauts"] >= .90 and mesures["precision_alertes"] >= .85}
    ecrire_json(BILAN, rapport)
    for cle, valeur in {**mesures, "couverture": rapport["couverture"]}.items():
        client.log_metric(version.run_id, "test_final_" + cle, valeur)
    for path in (BILAN, PREDICTIONS):
        client.log_artifact(version.run_id, str(path), artifact_path="test-final")
    print(BILAN.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
