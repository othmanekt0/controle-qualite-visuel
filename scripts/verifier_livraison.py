"""Vérifie un serveur livré par roue ou Docker, en HTTP avec la bibliothèque standard."""

import argparse
import csv
import json
import os
import time
from io import StringIO
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen
from uuid import uuid4


def verifier(url, photo):
    cle = os.environ["CQ_CLE_CONTROLEUR"]

    def appeler(chemin, contenu=None, mime=None):
        headers = {"X-API-Key": cle}
        if mime:
            headers["Content-Type"] = mime
        with urlopen(Request(url + chemin, data=contenu, headers=headers), timeout=30) as rep:
            return rep.read()

    for tentative in range(90):
        try:
            meta = json.loads(appeler("/v1/modele"))
            break
        except (URLError, ConnectionError):
            if tentative == 89:
                raise
            time.sleep(1)
    assert meta == {"version": "candidat-v2", "seuil": 0.5}
    assert b"Inspection de lot" in appeler("/web/")
    borne = uuid4().hex
    corps = (f'--{borne}\r\nContent-Disposition: form-data; name="photos"; filename="piece.jpeg"\r\n'
             'Content-Type: image/jpeg\r\n\r\n').encode() + photo.read_bytes() + f'\r\n--{borne}--\r\n'.encode()
    lot = json.loads(appeler("/v1/lots", corps, f"multipart/form-data; boundary={borne}"))
    assert lot["etat"] == "brouillon" and lot["photos"][0]["verdict"] == "defectueuse"
    assert abs(lot["photos"][0]["score_defaut"] - 0.99693479) < 0.0001
    route = "/v1/lots/" + lot["id"]
    confirme = json.loads(appeler(route + "/confirmation", b'{"confirmer":true}', "application/json"))
    assert confirme["etat"] == "confirme" and confirme["confirme_le"]
    lignes = list(csv.DictReader(StringIO(appeler(route + "/export.csv").decode("utf-8-sig")), delimiter=";"))
    assert len(lignes) == 1 and lignes[0]["etat"] == "confirme" and lignes[0]["verdict"] == "defectueuse"
    print("V2, web, analyse, confirmation et CSV vérifiés.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("photo", type=Path)
    args = parser.parse_args()
    verifier(args.url, args.photo)
