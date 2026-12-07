"""Partitions reproductibles des originaux Casting, depuis la racine du dépôt."""

import csv
import hashlib
import random
from collections import Counter, defaultdict
from io import BytesIO, StringIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

ARCHIVE = Path("data/raw/casting.zip")
ARCHIVE_SHA = "a11236976a65d77edd41fa3f8a2803a583157bd7401efc5e7ef5532cf3a00437"
PREFIX = "casting_512x512/casting_512x512/"
MANIFESTE = Path("data/partitions/reference-v1.csv")
MANIFESTE_SHA = "468f7b7eca8a4624e56cc16fd779a4bc8338995265f1835135bb5655da8af8b0"
SEED = 22
RATIOS = {"apprentissage": .55, "enrichissement": .15, "validation": .15, "test": .15}


def verifier_archive():
    with ARCHIVE.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != ARCHIVE_SHA:
            raise ValueError("L'empreinte du ZIP diffère de celle du jeu Casting vérifié.")


def groupes_visuels(vignettes):
    """Composantes connexes des paires proches pour les huit symétries du carré."""
    images = np.array(vignettes, dtype=np.float64)
    moyennes = images.mean(axis=(1, 2))
    centres = images - moyennes[:, None, None]
    arbre = cKDTree(centres.reshape(len(images), -1))
    parents = list(range(len(images)))

    def racine(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    for base in (centres, centres[:, :, ::-1]):
        for k in range(4):
            vues = np.rot90(base, k, axes=(1, 2)).reshape(len(images), -1)
            # Distance euclidienne = erreur quadratique moyenne (racine) × 32.
            for i, voisins in enumerate(arbre.query_ball_point(vues, r=4 * 32)):
                for j in voisins:
                    if i < j and abs(moyennes[i] - moyennes[j]) <= 12:
                        a, b = sorted((racine(i), racine(j)))
                        parents[b] = a
    return [racine(i) for i in range(len(images))]


def preparer():
    verifier_archive()
    exemples = {p.relative_to("data/sample").as_posix(): p.read_bytes()
                for p in Path("data/sample").rglob("*.jpeg")}
    if len(exemples) != 10:
        raise ValueError("Les dix exemples publics sont nécessaires.")
    lignes, vignettes = [], []
    with ZipFile(ARCHIVE) as archive:
        for chemin in sorted(n for n in archive.namelist() if n.startswith(PREFIX) and n.endswith(".jpeg")):
            relatif = chemin.removeprefix(PREFIX)
            classe = {"ok_front": "conforme", "def_front": "defectueuse"}[relatif.split("/")[0]]
            contenu = archive.read(chemin)
            if relatif in exemples and contenu != exemples[relatif]:
                raise ValueError(f"Échantillon public différent : {relatif}")
            with Image.open(BytesIO(contenu)) as image:
                vignettes.append(np.asarray(image.convert("L").resize((32, 32), Image.Resampling.BOX)))
            lignes.append(dict(photo=relatif, classe=classe, sha256=hashlib.sha256(contenu).hexdigest()))

    if len(lignes) != 1300 or not exemples.keys() <= {r["photo"] for r in lignes}:
        raise ValueError("Originaux ou exemples publics manquants.")
    groupes = defaultdict(list)
    for ligne, groupe in zip(lignes, groupes_visuels(vignettes), strict=True):
        ligne["groupe"] = f"G{groupe:04d}"
        groupes[groupe].append(ligne)

    par_classe = defaultdict(list)
    for membres in groupes.values():
        classes = {r["classe"] for r in membres}
        if any(r["photo"] in exemples for r in membres):
            partition = "demonstration"
        elif len(classes) > 1:
            partition = "a_revoir"
        else:
            par_classe[membres[0]["classe"]].append(membres)
            continue
        for r in membres:
            r["partition"] = partition

    hasard = random.Random(SEED)
    for classe in sorted(par_classe):
        lots = par_classe[classe]
        hasard.shuffle(lots)
        total = sum(map(len, lots))
        effectifs = Counter()
        for membres in sorted(lots, key=len, reverse=True):
            choix = max(RATIOS, key=lambda p: total * RATIOS[p] - effectifs[p])
            for ligne in membres:
                ligne["partition"] = choix
            effectifs[choix] += len(membres)
    return lignes


if __name__ == "__main__":
    lignes = preparer()
    tampon = StringIO(newline="")
    writer = csv.DictWriter(tampon, fieldnames=["photo", "classe", "sha256", "groupe", "partition"], lineterminator="\n")
    writer.writeheader()
    writer.writerows(lignes)
    contenu = tampon.getvalue().encode()
    if hashlib.sha256(contenu).hexdigest() != MANIFESTE_SHA:
        raise ValueError("Partitions différentes de la référence v1 figée.")
    MANIFESTE.parent.mkdir(parents=True, exist_ok=True)
    MANIFESTE.write_bytes(contenu)
    print(MANIFESTE, sorted(Counter((r["partition"], r["classe"]) for r in lignes).items()))
