"""Inférence CPU du candidat MobileNetV3, depuis la racine du projet."""

import argparse
import hashlib
import json
from io import BytesIO
from pathlib import Path

import torch
from PIL import Image
from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small

VERSION = "candidat-v1"
MODELE = Path("models/candidat-v1.pt")
POIDS = MobileNet_V3_Small_Weights.IMAGENET1K_V1
TRANSFORMER = POIDS.transforms()


def construire_reseau():
    reseau = mobilenet_v3_small(weights=None)
    reseau.classifier = torch.nn.Identity()
    return reseau.eval()


def preparer_photo(contenu):
    with Image.open(BytesIO(contenu)) as image:
        return TRANSFORMER(image.convert("RGB"))


def charger_modele():
    etat = torch.load(MODELE, map_location="cpu", weights_only=True)
    reseau = construire_reseau()
    reseau.load_state_dict(etat["extracteur"])
    return reseau, etat["coefficients"], etat["interception"]


@torch.inference_mode()
def scores(modele, images):
    reseau, coefficients, interception = modele
    vecteurs = reseau(images).double()
    return torch.sigmoid(vecteurs @ coefficients + interception).numpy()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", type=Path)
    args = parser.parse_args()
    try:
        contenu = args.photo.read_bytes()
        image = preparer_photo(contenu)
    except (OSError, Image.DecompressionBombError, ValueError):
        print(json.dumps({"erreur": "IMAGE_ILLISIBLE", "fichier": args.photo.name}))
        raise SystemExit(2)
    torch.set_num_threads(2)
    score = float(scores(charger_modele(), image.unsqueeze(0))[0])
    print(json.dumps({"id": hashlib.sha256(contenu).hexdigest(), "version": VERSION,
                      "score_defaut": score, "verdict": "defectueuse" if score >= 0.5 else "conforme"}, indent=2))
