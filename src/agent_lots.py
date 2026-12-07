"""Synthèse des décisions de V2 et conservation des rapports de lot."""

import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen
from uuid import uuid4


def rediger(compteurs, modele, port):
    total, conformes, defauts, erreurs = (compteurs[k] for k in ("photos", "conformes", "defectueuses", "erreurs"))
    choix = {
        "bilan": [f"Photos reçues : {total}. Pièces classées conformes : {conformes}. Défauts signalés : {defauts}.",
                  f"Sur ce lot de {total} photos, le décompte de V2 est le suivant : conformes ({conformes}), défectueuses ({defauts})."],
        "reserve": ([f"Fichiers à soumettre de nouveau : {erreurs}.",
                     f"Le contrôle reste incomplet. Fichiers en erreur : {erreurs}."]
                    if erreurs else ["Toutes les photos ont pu être classées.", "Aucun fichier en erreur."]),
    }
    secours = " ".join(phrases[0] for phrases in choix.values())
    if not modele:
        return secours, "gabarit"
    schema = {"type": "object", "properties": {k: {"type": "string", "enum": v} for k, v in choix.items()},
              "required": list(choix), "additionalProperties": False}
    requete = Request(f"http://127.0.0.1:{port}/api/chat", method="POST", headers={"Content-Type": "application/json"},
                      data=json.dumps({"model": modele, "stream": False, "think": False, "format": schema,
                                       "options": {"temperature": 0, "num_predict": 180},
                                       "messages": [{"role": "user", "content": "Rédige un bref rapport en français. "
                                         "Choisis une phrase autorisée pour le bilan et une pour la réserve. "
                                         + json.dumps(choix, ensure_ascii=False)}]}).encode())
    try:
        with urlopen(requete, timeout=60) as reponse:
            texte = json.loads(json.load(reponse)["message"]["content"])
        if isinstance(texte, dict) and all(texte.get(k) in v for k, v in choix.items()):
            return " ".join(texte[k] for k in choix), f"ollama/{modele}"
    except (OSError, URLError, ValueError, KeyError, TypeError):
        pass
    return secours, "gabarit_secours"


def preparer(lignes, version, seuil, modele, port):
    compteurs = {"photos": len(lignes), "conformes": sum(r.get("verdict") == "conforme" for r in lignes),
                "defectueuses": sum(r.get("verdict") == "defectueuse" for r in lignes),
                "erreurs": sum("erreur" in r for r in lignes)}
    resume, origine = rediger(compteurs, modele, port)
    return {"id": str(uuid4()), "version": version, "seuil": seuil, "compteurs": compteurs,
            "photos": lignes, "resume": resume, "redacteur": origine}


def initialiser(chemin: Path):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(chemin)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS rapports (id TEXT PRIMARY KEY, contenu TEXT NOT NULL, confirme_le TEXT)")


def enregistrer(chemin, rapport):
    with closing(sqlite3.connect(chemin)) as db, db:
        db.execute("INSERT INTO rapports (id, contenu) VALUES (?, ?)", (rapport["id"], json.dumps(rapport)))


def consulter(chemin, identifiant, *, confirmer=False):
    with closing(sqlite3.connect(chemin)) as db, db:
        if confirmer:
            db.execute("UPDATE rapports SET confirme_le=? WHERE id=? AND confirme_le IS NULL",
                       (datetime.now(timezone.utc).isoformat(), identifiant))
        ligne = db.execute("SELECT contenu, confirme_le FROM rapports WHERE id=?", (identifiant,)).fetchone()
    if ligne is None:
        return None
    contenu, date = ligne
    return {**json.loads(contenu), "etat": "confirme" if date else "brouillon", "confirme_le": date,
            "question": None if date else "Confirmez-vous la conservation de ce rapport de lot ?"}
