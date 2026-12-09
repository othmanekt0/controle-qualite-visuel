# Contrôle qualité visuel 1.0.0

Cette distribution installe le champion V2, ses poids et leur empreinte de qualification, l’API FastAPI, l’interface web et le client Streamlit. Elle permet de classer une photo ou un lot sur CPU, de confirmer le rapport et d’exporter les résultats. La synthèse locale utilise un gabarit si Ollama est indisponible.

## Installation hors dépôt avec Python 3.11

Télécharger la roue et le fichier `SHA256SUMS.txt` dans un dossier neuf. Dans PowerShell, comparer l’empreinte affichée par `Get-FileHash .\*.whl` à celle publiée. Puis exécuter les commandes depuis ce dossier.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.8.0+cpu torchvision==0.23.0+cpu
.\.venv\Scripts\python.exe -m pip install .\controle_qualite_visuel-1.0.0-py3-none-any.whl
.\.venv\Scripts\controle-qualite.exe --version
$env:CQ_CLE_CONTROLEUR = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
Set-Clipboard -Value $env:CQ_CLE_CONTROLEUR
.\.venv\Scripts\controle-qualite.exe api
```

Ouvrir [l’interface web locale](http://127.0.0.1:8012/web/) et coller la clé dans le champ **Clé API**. Pour Streamlit, ouvrir un second PowerShell dans le même dossier, exécuter `.\.venv\Scripts\controle-qualite.exe streamlit` puis ouvrir [Streamlit](http://127.0.0.1:8502). L’API stocke ses rapports dans `data/local/rapports.sqlite3` sous le répertoire de lancement. La variable `CQ_BASE_LOTS` permet de choisir un emplacement persistant.

## Archive source

L’archive `controle_qualite_visuel-1.0.0.tar.gz` permet aussi l’installation avec `pip install` à la place de la roue. Elle contient la documentation, les tests, un échantillon pédagogique crédité et les fichiers nécessaires à la reconstruction. Pour refaire les distributions, extraire l’archive, ouvrir un terminal dans le dossier contenant `pyproject.toml`, installer `build` puis lancer `python -m build`. Le répertoire `dist` recevra l’archive et la roue reconstruite à partir de celle-ci.

## Docker Compose

À la racine d’un clone du dépôt, avec Docker et Compose v2, lancer cette commande.

```powershell
docker compose up --build --wait
```

Compose construit l’image, démarre FastAPI et attend le contrôle de santé. Ouvrir http://127.0.0.1:8012/web/ et saisir la clé locale de démonstration `controle-local-demo`. Le port est limité à la boucle locale. Les variables `CQ_PORT` et `CQ_CLE_CONTROLEUR` permettent de modifier le port et la clé avant le lancement. Le résumé utilise le gabarit intégré.

Arrêter avec `docker compose down`. Le volume nommé conserve les rapports SQLite.
## Vérification de livraison

GitHub Actions exécute Ruff, un contrôle mypy du lanceur et la suite fonctionnelle avec un seuil de couverture de 95 % pour l’API et l’agent. Le workflow construit d’abord l’archive source, puis la roue. Il installe chaque distribution dans un environnement distinct hors du dépôt, démarre l’API et exerce V2 en HTTP sur un JPEG du jeu de démonstration. L’essai vérifie aussi l’interface web, la confirmation et le CSV. Un deuxième job construit et démarre l’image Docker puis exécute le même parcours HTTP. Pour un tag de version, le job de publication attend la réussite des deux jobs et joint les distributions vérifiées et leurs empreintes.
