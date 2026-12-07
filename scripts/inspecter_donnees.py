"""Inventaire des originaux Casting. Exécuter depuis la racine du dépôt."""

import hashlib
from collections import Counter, defaultdict
from io import BytesIO
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from PIL import Image


def main() -> None:
    archive = Path("data/raw/casting.zip")
    with archive.open("rb") as source:
        print("SHA-256 archive :", hashlib.file_digest(source, "sha256").hexdigest())

    classes = Counter()
    formats = Counter()
    pixels = defaultdict(list)
    prefix = "casting_512x512/casting_512x512/"
    with ZipFile(archive) as dataset:
        for entry in dataset.infolist():
            if entry.is_dir() or not entry.filename.startswith(prefix):
                continue
            label = PurePosixPath(entry.filename).parent.name
            if label not in {"def_front", "ok_front"}:
                raise ValueError(f"Classe inconnue : {entry.filename}")
            with Image.open(BytesIO(dataset.read(entry))) as image:
                image.load()
                formats[(image.format, image.size, image.mode)] += 1
                digest = hashlib.sha256(image.convert("RGB").tobytes()).digest()
                pixels[(image.size, digest)].append(label)
            classes[label] += 1

    if set(classes) != {"def_front", "ok_front"}:
        raise ValueError("Les deux classes attendues doivent être présentes.")
    print("Images décodées :", sum(classes.values()), dict(sorted(classes.items())))
    print("Formats, tailles et modes :", dict(formats))
    print("Copies supplémentaires aux pixels identiques :", sum(classes.values()) - len(pixels))
    print("Groupes identiques avec étiquettes opposées :", sum(len(set(group)) > 1 for group in pixels.values()))


if __name__ == "__main__":
    main()
