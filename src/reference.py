"""Descripteurs de référence et prédiction d'une photo avec les poids exportés."""

import argparse
import hashlib
import json
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.special import expit

MODELE = Path("models/reference-v1.json")
VERSION = "reference-v1"


def caracteristiques(image):
    gris = np.asarray(image.convert("L").resize((128, 128), Image.Resampling.BILINEAR),
                      dtype=np.float64) / 255
    dy, dx = np.gradient(gris)
    bords = np.hypot(dx, dy)
    # À chaque cellule de 16 × 16 pixels correspondent trois mesures locales.
    cellules = gris.reshape(8, 16, 8, 16)
    mesures = [cellules.mean(axis=(1, 3)), cellules.std(axis=(1, 3)),
               bords.reshape(8, 16, 8, 16).mean(axis=(1, 3))]
    return np.concatenate([m.ravel() for m in mesures])


def predire(contenu, modele):
    with Image.open(BytesIO(contenu)) as image:
        x = caracteristiques(image)
    x = (x - modele["moyennes"]) / modele["echelles"]
    score = float(expit(np.dot(x, modele["coefficients"]) + modele["interception"]))
    return {"id": hashlib.sha256(contenu).hexdigest(), "version": modele["version"],
            "score_defaut": score, "verdict": "defectueuse" if score >= modele["seuil"] else "conforme"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", type=Path)
    args = parser.parse_args()
    modele = json.loads(MODELE.read_text(encoding="utf-8"))
    try:
        resultat = predire(args.photo.read_bytes(), modele)
    except (OSError, Image.DecompressionBombError, ValueError):
        print(json.dumps({"erreur": "IMAGE_ILLISIBLE", "fichier": args.photo.name}))
        raise SystemExit(2)
    print(json.dumps(resultat, indent=2))
