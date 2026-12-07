"""API de classification binaire des photos de pièces Casting."""

import hashlib
import csv
import hmac
import json
import os
from contextlib import asynccontextmanager
from io import BytesIO, StringIO
from pathlib import Path
from typing import Annotated, Literal

import torch
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pydantic import BaseModel, Field, StrictBool

if __package__ == "api":
    from src.candidat import construire_reseau, preparer_photo, scores
    from src import agent_lots
else:
    from controle_qualite_visuel.src.candidat import construire_reseau, preparer_photo, scores
    from controle_qualite_visuel.src import agent_lots

RACINE = Path(__file__).resolve().parents[1]
MAX_OCTETS = 10 * 1024 * 1024
MAX_PIXELS = 16_000_000
MAX_LOT_OCTETS = 40 * 1024 * 1024
FORMATS = {"image/jpeg": "JPEG", "image/png": "PNG"}
CLE = APIKeyHeader(name="X-API-Key", auto_error=False)


def erreur(statut: int, code: str) -> HTTPException:
    return HTTPException(statut, detail={"code": code})


@asynccontextmanager
async def demarrer(app: FastAPI):
    controle = os.environ.get("CQ_CLE_CONTROLEUR", "")
    lecture = os.environ.get("CQ_CLE_LECTEUR", "")
    if not controle or controle == lecture:
        raise RuntimeError("Configurer CQ_CLE_CONTROLEUR et utiliser des clés distinctes par rôle.")
    app.state.cles = {controle.encode(): "controleur"}
    if lecture:
        app.state.cles[lecture.encode()] = "lecteur"
    rapport = json.loads((RACINE / "docs/resultats/test-final-v2.json").read_text(encoding="utf-8"))
    poids = (RACINE / "models/candidat-v2.pt").read_bytes()
    if (rapport["champion"] != "candidat-v2" or rapport["seuil"] != 0.5
            or hashlib.sha256(poids).hexdigest() != rapport["sha256_modele"]):
        raise RuntimeError("Le modèle ou le seuil diffère de la qualification finale.")
    etat = torch.load(BytesIO(poids), map_location="cpu", weights_only=True)
    torch.set_num_threads(2)
    reseau = construire_reseau()
    reseau.load_state_dict(etat["extracteur"])
    app.state.modele = reseau, etat["coefficients"], etat["interception"]
    app.state.version = rapport["champion"]
    app.state.seuil = rapport["seuil"]
    stockage = RACINE if __package__ == "api" else Path.cwd()
    app.state.base_lots = Path(os.getenv("CQ_BASE_LOTS", stockage / "data/local/rapports.sqlite3"))
    agent_lots.initialiser(app.state.base_lots)
    yield


routes = APIRouter(prefix="/v1")


def role(request: Request, cle: Annotated[str | None, Depends(CLE)]) -> str:
    for secret, profil in request.app.state.cles.items():
        if hmac.compare_digest((cle or "").encode(), secret):
            return profil
    raise erreur(401, "CLE_INVALIDE")


class Prediction(BaseModel):
    version: str
    verdict: Literal["conforme", "defectueuse"]
    score_defaut: float = Field(ge=0, le=1)
    seuil: float


@routes.get("/modele", dependencies=[Depends(role)])
def modele(request: Request):
    return {"version": request.app.state.version, "seuil": request.app.state.seuil}


def controleur(profil: Annotated[str, Depends(role)]):
    if profil != "controleur":
        raise erreur(403, "ROLE_INSUFFISANT")


@routes.post("/predict", response_model=Prediction, dependencies=[Depends(controleur)])
def predire(request: Request, photo: UploadFile):
    return classer_photo(request, photo)


def classer_photo(request: Request, photo: UploadFile) -> Prediction:
    if photo.content_type not in FORMATS:
        raise erreur(415, "FORMAT_NON_PRIS_EN_CHARGE")
    contenu = photo.file.read(MAX_OCTETS + 1)
    if len(contenu) > MAX_OCTETS:
        raise erreur(413, "IMAGE_TROP_GRANDE")
    try:
        with Image.open(BytesIO(contenu)) as image:
            if image.format != FORMATS[photo.content_type]:
                raise erreur(415, "FORMAT_INCOHERENT")
            if image.width * image.height > MAX_PIXELS:
                raise erreur(413, "IMAGE_TROP_GRANDE")
            image.verify()
        tenseur = preparer_photo(contenu)
    except Image.DecompressionBombError:
        raise erreur(413, "IMAGE_TROP_GRANDE") from None
    except (OSError, SyntaxError, ValueError):
        raise erreur(422, "IMAGE_ILLISIBLE") from None
    score = float(scores(request.app.state.modele, tenseur.unsqueeze(0))[0])
    seuil = request.app.state.seuil
    return Prediction(version=request.app.state.version, seuil=seuil, score_defaut=score,
                      verdict="defectueuse" if score >= seuil else "conforme")


class Confirmation(BaseModel):
    confirmer: StrictBool


@routes.post("/lots", status_code=201, dependencies=[Depends(controleur)])
def analyser_lot(request: Request, photos: list[UploadFile]):
    if len(photos) > 20 or sum(p.size or 0 for p in photos) > MAX_LOT_OCTETS:
        raise erreur(413, "LOT_TROP_GRAND")
    lignes = []
    for numero, photo in enumerate(photos, 1):
        ligne = {"numero": numero, "nom": photo.filename}
        try:
            resultat = classer_photo(request, photo)
            ligne.update(verdict=resultat.verdict, score_defaut=resultat.score_defaut)
        except HTTPException as exc:
            ligne["erreur"] = exc.detail["code"]
        lignes.append(ligne)
    if all("erreur" in r for r in lignes):
        raise HTTPException(422, detail={"code": "AUCUNE_PHOTO_CLASSABLE", "photos": lignes})
    rapport = agent_lots.preparer(lignes, request.app.state.version, request.app.state.seuil,
                                  os.getenv("CQ_OLLAMA_MODELE", "qwen3:1.7b"), int(os.getenv("CQ_OLLAMA_PORT", "11434")))
    base = request.app.state.base_lots
    agent_lots.enregistrer(base, rapport)
    return agent_lots.consulter(base, rapport["id"])


def lire_rapport(request, identifiant, *, confirmer=False):
    rapport = agent_lots.consulter(request.app.state.base_lots, identifiant, confirmer=confirmer)
    if rapport is None:
        raise erreur(404, "RAPPORT_INCONNU")
    return rapport


@routes.get("/lots/{identifiant}", dependencies=[Depends(role)])
def lire_lot(request: Request, identifiant: str):
    return lire_rapport(request, identifiant)


@routes.post("/lots/{identifiant}/confirmation", dependencies=[Depends(controleur)])
def confirmer_lot(request: Request, identifiant: str, decision: Confirmation):
    if not decision.confirmer:
        raise erreur(422, "CONFIRMATION_REQUISE")
    return lire_rapport(request, identifiant, confirmer=True)


@routes.get("/lots/{identifiant}/export.csv", dependencies=[Depends(role)], response_class=Response)
def exporter_lot(request: Request, identifiant: str):
    lot = lire_rapport(request, identifiant)
    contenu = StringIO(newline="")
    writer = csv.writer(contenu, delimiter=";")
    writer.writerow(("lot", "etat", "confirme_le", "version", "seuil", "numero", "nom", "verdict", "score_defaut", "erreur"))
    for ligne in lot["photos"]:
        nom = ligne["nom"]
        if nom.lstrip().startswith(("=", "+", "-", "@")) or nom.startswith(("\t", "\r", "\n")):
            nom = "'" + nom
        writer.writerow((lot["id"], lot["etat"], lot["confirme_le"], lot["version"], lot["seuil"],
                         ligne["numero"], nom, ligne.get("verdict"), ligne.get("score_defaut"), ligne.get("erreur")))
    return Response(contenu.getvalue().encode("utf-8-sig"), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="lot-{lot["id"]}.csv"',
                             "Cache-Control": "no-store"})


def creer_app() -> FastAPI:
    application = FastAPI(title="Contrôle qualité visuel", version="1.0", lifespan=demarrer)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in os.getenv("CQ_ORIGINES", "").split(",") if o.strip()],
        allow_methods=["GET", "POST"], allow_headers=["X-API-Key", "Content-Type"],
    )
    application.include_router(routes)
    application.mount("/web", StaticFiles(directory=RACINE / "ui/web", html=True), name="web")
    return application


app = creer_app()
