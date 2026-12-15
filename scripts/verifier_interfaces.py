"""Essai navigateur des deux interfaces avec de vrais services et une base temporaire."""

import csv
import os
import secrets
import socket
import subprocess
import sys
import time
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory

import requests
from playwright.sync_api import expect, sync_playwright


def port_libre():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def service(stack, env, module, arguments, adresse):
    processus = subprocess.Popen([sys.executable, "-m", module, *arguments], env=env)
    def arreter():
        if processus.poll() is None:
            processus.terminate()
        processus.wait(timeout=15)
    stack.callback(arreter)
    for _ in range(120):
        if processus.poll() is not None:
            raise RuntimeError(f"Démarrage impossible pour {module}")
        try:
            if requests.get(adresse, timeout=1).ok:
                return processus
        except requests.RequestException:
            pass
        time.sleep(1)
    raise RuntimeError(f"Délai de démarrage dépassé pour {module}")


def verifier(page, adresse, web, cle, dossier):
    page.goto(adresse)
    champ_cle = page.get_by_label("Clé API", exact=True)
    analyser = page.get_by_role("button", name="Analyser le lot")
    if not web:
        analyser.click()
        expect(page.get_by_text("Saisissez la clé API", exact=False)).to_be_visible()
        champ_cle.press_sequentially(cle)
        champ_cle.press("Enter")
        analyser.click()
        expect(page.get_by_text("Sélectionnez au moins une photo.")).to_be_visible()
    else:
        champ_cle.fill(cle)
    fichiers = []
    for nom in ["ok_front/cast_ok_0_1450.jpeg", "def_front/cast_def_0_238.jpeg"]:
        path = Path("data/sample") / nom
        fichiers.append({"name": path.name, "mimeType": "image/jpeg", "buffer": path.read_bytes()})
    fichiers.append({"name": "illisible.jpeg", "mimeType": "image/jpeg", "buffer": b"illisible"})
    page.locator('input[type="file"]').set_input_files(fichiers)
    if not web:
        expect(page.get_by_role("button", name="Remove illisible.jpeg")).to_be_visible()
    analyser.click()
    confirmer = page.get_by_role("button", name="Confirmer le rapport")
    expect(confirmer).to_be_visible(timeout=60000)
    expect(page.get_by_text("Brouillon", exact=False).first).to_be_visible()
    confirmer.click()
    expect(page.get_by_text("Confirmé", exact=False).first).to_be_visible(timeout=30000)
    with page.expect_download() as telechargement:
        page.get_by_text("Exporter le CSV", exact=True).click()
    chemin = Path(dossier) / telechargement.value.suggested_filename
    telechargement.value.save_as(chemin)
    with chemin.open(encoding="utf-8-sig", newline="") as source:
        lignes = list(csv.DictReader(source, delimiter=";"))
    assert [r["verdict"] for r in lignes] == ["conforme", "defectueuse", ""], lignes
    assert lignes[2]["erreur"] == "IMAGE_ILLISIBLE"
    assert all(r["etat"] == "confirme" and r["confirme_le"] for r in lignes)
    return lignes[0]["lot"]


def main():
    with TemporaryDirectory() as dossier, ExitStack() as stack:
        cle = secrets.token_hex(24)
        port_api = str(port_libre())
        api = "http://127.0.0.1:" + port_api
        env = {**os.environ, "CQ_CLE_CONTROLEUR": cle, "CQ_API_URL": api, "CQ_OLLAMA_MODELE": "",
               "CQ_BASE_LOTS": str(Path(dossier) / "lots.sqlite3"), "STREAMLIT_BROWSER_GATHER_USAGE_STATS": "false"}
        serveur = service(stack, env, "uvicorn", ["api.main:app", "--port", port_api], api + "/openapi.json")
        port_ui = str(port_libre())
        ui = "http://127.0.0.1:" + port_ui
        service(stack, env, "streamlit", ["run", "ui/app.py", "--server.address=127.0.0.1",
                "--server.headless=true", "--server.port=" + port_ui], ui + "/_stcore/health")
        pw = stack.enter_context(sync_playwright())
        navigateur = pw.chromium.launch(channel=os.environ.get("CQ_NAVIGATEUR_TEST", "chrome"))
        stack.callback(navigateur.close)
        pages = []
        for web, adresse in [(True, api + "/web/"), (False, ui)]:
            page = navigateur.new_page()
            identifiant = verifier(page, adresse, web, cle, dossier)
            pages.append((page, web, identifiant))
            print(f"{adresse} : analyse, confirmation et CSV contrôlés.", flush=True)
        serveur.terminate()
        serveur.wait(timeout=15)
        for page, web, identifiant in pages:
            champ = page.locator("#lot-id") if web else page.get_by_label("Identifiant du lot", exact=True)
            champ.fill(identifiant)
            if not web:
                champ.press("Enter")
            page.get_by_role("button", name="Ouvrir le rapport").click()
            expect(page.get_by_text("API indisponible", exact=False)).to_be_visible(timeout=20000)
        print("Indisponibilité de l’API signalée dans les deux interfaces.")


if __name__ == "__main__":
    main()
