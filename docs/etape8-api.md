# Étape 8 · Inspecter une photo avec FastAPI

Le contrôleur envoie une photo de pièce et reçoit un verdict binaire, un score de défaut compris entre 0 et 1 et la version du modèle. Au démarrage, l’API vérifie l’empreinte des poids locaux avec le rapport du test final, puis charge une fois V2 sur CPU. Elle reprend le prétraitement du candidat et son seuil validé de 0,50. Le serveur fonctionne indépendamment du registre MLflow. [Qualification du modèle](etape8-test-final.md)

## Essayer une photo sur le Bureau

Dans PowerShell, se placer dans le dossier du projet. Sur un clone neuf, créer au préalable l’environnement avec `py -3.11 -m venv .venv`.

```powershell
cd "$env:USERPROFILE\Desktop\controle-qualite-visuel"
.\.venv\Scripts\python.exe -m pip install -r requirements-api.txt
$env:CQ_CLE_CONTROLEUR = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
Set-Clipboard -Value $env:CQ_CLE_CONTROLEUR
.\.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8012
```

1. Attendre que le terminal affiche `Application startup complete`, puis ouvrir [Swagger sur ce PC](http://127.0.0.1:8012/docs). Laisser le terminal ouvert pendant l’essai.
2. Cliquer sur **Authorize**, coller la clé déjà copiée, valider et fermer la fenêtre.
3. Ouvrir **POST /v1/predict**, puis **Try it out**. Dans le champ **photo**, choisir `data/sample/def_front/cast_def_0_238.jpeg`. Cliquer sur **Execute**.
4. Lire **Response body**. Répéter avec `data/sample/ok_front/cast_ok_0_1450.jpeg` pour comparer. Arrêter le serveur avec **Ctrl+C** à la fin.

### Résultats observés sur HTTP

| Photo du dépôt | Verdict | Score de défaut arrondi |
| --- | --- | ---: |
| `cast_def_0_238.jpeg` | `defectueuse` | 0,996935 |
| `cast_ok_0_1450.jpeg` | `conforme` | 0,001635 |

Voici la réponse obtenue sur la première photo.

```json
{"version":"candidat-v2","verdict":"defectueuse","score_defaut":0.9969347928397947,"seuil":0.5}
```

Le verdict devient `defectueuse` dès que le score atteint 0,50. Un score inférieur donne `conforme`. Ce score porte sur les défauts visibles de la pièce photographiée.

## Contrat HTTP v1

| Route | Rôle autorisé | Entrée et résultat |
| --- | --- | --- |
| `GET /v1/modele` | Lecteur ou contrôleur | Renvoie la version active et son seuil. |
| `POST /v1/predict` | Contrôleur | Champ `photo` en `multipart/form-data`, JPEG ou PNG. Renvoie la prédiction en JSON. |

Les deux routes lisent l’en-tête `X-API-Key`. Pour activer la consultation seule, définir `CQ_CLE_LECTEUR` avec une clé différente avant le démarrage. Pour un client web servi par une autre origine, définir `CQ_ORIGINES` avec les origines autorisées séparées par des virgules, par exemple `http://localhost:8501`. Swagger est servi par l’API elle-même.

| Code HTTP | Interprétation |
| --- | --- |
| 401 / 403 | Clé absente ou invalide / rôle insuffisant pour prédire. |
| 413 | Le fichier dépasse 10 Mio ou l’image dépasse 16 millions de pixels. |
| 415 | Type non pris en charge ou type déclaré différent du format décodé. |
| 422 | Image illisible ou champ obligatoire manquant. |

Les erreurs applicatives portent un code dans `detail.code`. Pour un champ obligatoire manquant, FastAPI renvoie le détail standard de validation dans `detail`.

## Vérification automatisée

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-tests-api.txt
.\.venv\Scripts\python.exe -m coverage run --source=api.main -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m coverage report -m --fail-under=95
```

Les tests exercent le vrai modèle, les formats JPEG et PNG, les deux rôles, les accès refusés, les limites d’image, les prévols CORS et le refus de démarrage si les poids diffèrent de la qualification. [Tests de l’API](../tests/test_api.py)
