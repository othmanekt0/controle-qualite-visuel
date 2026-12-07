"""Consigner les résultats DVC et vérifier les modèles avant d'attribuer champion."""

import csv
import hashlib
import json
import subprocess
from pathlib import Path
from zipfile import ZipFile

import mlflow
import numpy as np
import pandas as pd
from mlflow import MlflowClient
from mlflow.models import ModelSignature
from mlflow.types import ColSpec, Schema

from .donnees import ARCHIVE, PREFIX
from .reentrainer import PAIRES, RAPPORT, promouvoir

NOM = "controle-qualite-mobilenet"
EXPERIENCE = "Controle visuel - reentrainement"


def empreinte(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    rapport = json.loads(RAPPORT.read_text(encoding="utf-8"))
    with PAIRES.open(newline="", encoding="utf-8") as fichier:
        lignes = list(csv.DictReader(fichier))
    with ZipFile(ARCHIVE) as archive:
        exemples = pd.DataFrame({"photo": [archive.read(PREFIX + r["photo"]) for r in lignes]})
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    client = MlflowClient()
    exp = client.get_experiment_by_name(EXPERIENCE)
    if exp is None:
        exp_id = client.create_experiment(EXPERIENCE, Path("mlartifacts").resolve().as_uri())
    else:
        exp_id = exp.experiment_id
    git = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    verrou = empreinte("dvc.lock")
    signature = ModelSignature(inputs=Schema([ColSpec("binary", "photo")]),
                               outputs=Schema([ColSpec("double", "score_defaut")]))
    deps = [s for s in Path("requirements.txt").read_text().splitlines() if s.strip()]
    deps += ["--extra-index-url https://download.pytorch.org/whl/cpu", "torch==2.8.0+cpu",
             "torchvision==0.23.0+cpu", f"mlflow=={mlflow.__version__}", f"pandas=={pd.__version__}"]
    versions = {}
    for numero, taille in [(1, rapport["initial"]), (2, rapport["total_v2"])]:
        nom = f"candidat-v{numero}"
        poids = Path("models") / f"{nom}.pt"
        if empreinte(poids) != rapport["empreintes"][nom]:
            raise ValueError(f"Artefact différent du rapport : {nom}")
        tags = {"version_projet": nom, "sha256_modele": empreinte(poids),
                "sha256_verrou": verrou, "sha256_adaptateur": empreinte("src/modele_mlflow.py")}
        existantes = client.search_model_versions(f"name='{NOM}'")
        trouve = next((v for v in existantes if all(v.tags.get(k) == val for k, val in tags.items())
                       and client.get_run(v.run_id).info.status == "FINISHED"), None)
        if trouve is None:
            with mlflow.start_run(experiment_id=exp_id, run_name=nom, tags={**tags, "git_commit": git}) as run:
                mlflow.log_params({"effectif_train": taille, "ajout": 0 if numero == 1 else rapport["ajout"],
                                   "effectif_validation": rapport["validation"], "seuil": rapport["seuil"],
                                   "seed": rapport["graine"], "C": rapport["C"],
                                   "manifeste_sha256": rapport["sha256_manifeste"], "extracteur": "MobileNetV3 Small figé"})
                mlflow.log_metrics(rapport[nom])
                mlflow.log_artifacts("data/partitions", artifact_path="partitions")
                for path in (RAPPORT, PAIRES, Path("dvc.lock"), Path("params.yaml")):
                    mlflow.log_artifact(str(path))
                info = mlflow.pyfunc.log_model(name="modele", python_model="src/modele_mlflow.py",
                                               artifacts={"poids": str(poids)}, code_paths=["src"],
                                               signature=signature, pip_requirements=deps)
                trouve = mlflow.register_model(info.model_uri, NOM, tags=tags)
                run_id = run.info.run_id
        else:
            run_id = trouve.run_id
        uri = f"models:/{NOM}/{trouve.version}"
        observes = mlflow.pyfunc.load_model(uri).predict(exemples)["score_defaut"]
        np.testing.assert_allclose(observes, [float(r[f"score_v{numero}"]) for r in lignes], rtol=0, atol=1e-10)
        versions[nom] = {"run": run_id, "version_registre": str(trouve.version)}

    elu = "candidat-v2" if promouvoir(rapport["candidat-v1"], rapport["candidat-v2"]) else "candidat-v1"
    if elu != rapport["champion"]:
        raise ValueError("Décision incohérente avec le rapport DVC.")
    for nom, details in versions.items():
        client.set_tag(details["run"], "decision_validation", "retenu" if nom == elu else "non_retenu")
    client.set_registered_model_alias(NOM, "champion", versions[elu]["version_registre"])
    version_active = client.get_model_version_by_alias(NOM, "champion")
    if str(version_active.version) != versions[elu]["version_registre"]:
        raise RuntimeError("L’alias champion pointe sur une version inattendue.")
    print(json.dumps({"experience": exp_id, "modeles": versions, "champion": elu,
                      "uri": f"models:/{NOM}@champion"}, indent=2))


if __name__ == "__main__":
    main()
