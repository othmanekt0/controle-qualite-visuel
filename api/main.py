"""API de classification binaire des photos de pièces Casting."""

import hashlib
import hmac
import json
import os
from contextlib import asynccontextmanager
from io import BytesIO
from pathlib import Path
from typing import Annotated, Literal

import torch
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from PIL import Image
from pydantic import BaseModel, Field

from src.candidat import construire_reseau, preparer_photo, scores

RACINE = Path(__file__).resolve().parents[1]
MAX_OCTETS = 10 * 1024 * 1024
MAX_PIXELS = 16_000_000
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


@routes.post("/predict", response_model=Prediction)
def predire(request: Request, photo: UploadFile, profil: Annotated[str, Depends(role)]):
    if profil != "controleur":
        raise erreur(403, "ROLE_INSUFFISANT")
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


def creer_app() -> FastAPI:
    application = FastAPI(title="Contrôle qualité visuel", version="1.0", lifespan=demarrer)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in os.getenv("CQ_ORIGINES", "").split(",") if o.strip()],
        allow_methods=["GET", "POST"], allow_headers=["X-API-Key", "Content-Type"],
    )
    application.include_router(routes)
    return application


app = creer_app()
