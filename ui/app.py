"""Interface Streamlit du contrôleur et du lecteur."""

import os
from urllib.parse import quote

import requests
import streamlit as st


API = os.environ.get("CQ_API_URL", "http://127.0.0.1:8012").rstrip("/") + "/v1/lots"


def oublier_lot():
    st.session_state.pop("lot", None)
    st.session_state.pop("csv", None)


def appeler(method, chemin="", **options):
    try:
        rep = requests.request(method, API + chemin, headers={"X-API-Key": cle}, timeout=(5, 150), **options)
    except requests.RequestException:
        st.error("API indisponible. Vérifiez que le serveur fonctionne.")
        return None
    if not rep.ok:
        messages = {401: "Clé API invalide.", 403: "Une clé contrôleur est nécessaire.",
                    404: "Rapport introuvable.", 413: "Lot trop volumineux.", 422: "Vérifiez les fichiers envoyés."}
        message = messages.get(rep.status_code, f"Erreur HTTP {rep.status_code}.")
        try:
            detail = rep.json().get("detail")
        except ValueError:
            detail = None
        if isinstance(detail, dict):
            message += " " + ", ".join(f"{p['nom']} ({p['erreur']})" for p in detail.get("photos", []))
        st.error(message)
        return None
    return rep


st.set_page_config(page_title="Inspection de lot", layout="wide")
st.title("Inspection de lot")
with st.sidebar:
    st.header("Accès au contrôle")
    cle = st.text_input("Clé API", type="password", on_change=oublier_lot,
                        help="Collez votre clé, puis appuyez sur Entrée.")
    cle = cle.strip()
    st.caption("Pour analyser de nouvelles photos, seule la clé API est nécessaire.")
    identifiant = st.text_input("Identifiant du lot", help="Facultatif. Sert à retrouver un rapport existant.")
    ouvrir = st.button("Ouvrir le rapport", disabled=not (cle and identifiant.strip()))

if ouvrir:
    oublier_lot()
    reponse = appeler("GET", "/" + quote(identifiant.strip(), safe=""))
    if reponse is not None:
        st.session_state.lot = reponse.json()

photos = st.file_uploader("Sélectionner les photos", type=["jpg", "jpeg", "png"], accept_multiple_files=True,
                          help="20 fichiers maximum, 10 Mio par photo et 40 Mio par lot.")
if st.button("Analyser le lot", type="primary"):
    if not cle:
        st.warning("Saisissez la clé API dans Accès au contrôle, puis appuyez sur Entrée.")
    elif not photos:
        st.warning("Sélectionnez au moins une photo.")
    elif len(photos) > 20 or sum(p.size for p in photos) > 40 * 1024 * 1024:
        st.error("Lot trop volumineux.")
    else:
        oublier_lot()
        with st.spinner("Analyse du lot…"):
            reponse = appeler("POST", files=[("photos", (p.name, p.getvalue(), p.type)) for p in photos])
        if reponse is not None:
            st.session_state.lot = reponse.json()

if lot := st.session_state.get("lot"):
    st.header("Résultats du lot")
    st.text(f"{lot['id']} · {lot['version']} · seuil {lot['seuil']}")
    compteurs = {label: lot["compteurs"][k] for k, label in
                 [("conformes", "Conformes"), ("defectueuses", "Défectueuses"), ("erreurs", "Erreurs")]}
    for colonne, (label, nombre) in zip(st.columns(3), compteurs.items()):
        colonne.metric(label, nombre)
    st.bar_chart({"Catégorie": list(compteurs), "Photos": list(compteurs.values())}, x="Catégorie", y="Photos", height=170)
    st.dataframe([{"Nº": p["numero"], "Fichier": p["nom"], "Verdict": p.get("verdict", "Non classée"),
                   "Score de défaut": p.get("score_defaut"), "Erreur": p.get("erreur", "")} for p in lot["photos"]],
                 hide_index=True)
    st.subheader("Rapport de contrôle")
    st.text(lot["resume"])
    chemin = "/" + lot["id"]
    if lot["etat"] == "brouillon":
        st.write("Brouillon · " + lot["question"])
        if st.button("Confirmer le rapport"):
            reponse = appeler("POST", chemin + "/confirmation", json={"confirmer": True})
            if reponse is not None:
                st.session_state.lot = reponse.json()
                st.session_state.pop("csv", None)
                st.rerun()
    else:
        st.success("Confirmé le " + lot["confirme_le"])
    if "csv" not in st.session_state:
        reponse = appeler("GET", chemin + "/export.csv")
        if reponse is not None:
            st.session_state.csv = reponse.content
    if "csv" in st.session_state:
        st.download_button("Exporter le CSV", st.session_state.csv, file_name=f"lot-{lot['id']}.csv", mime="text/csv")
