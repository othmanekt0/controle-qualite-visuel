# Étape 10 · Contrôler un lot dans le navigateur

Deux interfaces utilisent la même API et la même base de rapports. La page web est servie par FastAPI. Streamlit tourne dans un deuxième processus. Un contrôleur peut ouvrir dans Streamlit un brouillon créé sur le web, le confirmer puis retrouver le résultat dans les deux interfaces grâce à son identifiant.

## Démarrer sur le Bureau

Dans un premier terminal PowerShell, lancer le serveur depuis le dépôt. La commande `Set-Clipboard` copie la clé de cette session pour la coller dans les interfaces.

```powershell
cd "$env:USERPROFILE\Desktop\controle-qualite-visuel"
.\.venv\Scripts\python.exe -m pip install -r requirements-ui.txt
$env:CQ_CLE_CONTROLEUR = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
Set-Clipboard -Value $env:CQ_CLE_CONTROLEUR
.\.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8012
```

Après le démarrage de l’API, ouvrir [l’interface web locale](http://127.0.0.1:8012/web/). Pour essayer également Streamlit, garder le premier terminal ouvert et lancer ces commandes dans un second terminal.

```powershell
cd "$env:USERPROFILE\Desktop\controle-qualite-visuel"
$env:CQ_API_URL = "http://127.0.0.1:8012"
.\.venv\Scripts\python.exe -m streamlit run ui/app.py --server.address 127.0.0.1 --server.port 8502
```

Ouvrir [Streamlit local](http://127.0.0.1:8502). Les deux adresses fonctionnent pendant l’exécution des services correspondants.

## Essai manuel

1. Coller la clé de contrôleur dans **Clé API**. Sélectionner `data/sample/ok_front/cast_ok_0_1450.jpeg` et `data/sample/def_front/cast_def_0_238.jpeg`. Pour tester une erreur, ajouter un fichier de texte enregistré avec l’extension `.jpeg`.
2. Cliquer sur **Analyser le lot**. Sur ce lot mixte, les compteurs et le graphique affichent une pièce conforme, une pièce signalée défectueuse et un fichier en erreur. Le tableau détaille chaque score ou motif de refus.
3. Lire le résumé et conserver l’identifiant affiché. Le rapport est un **brouillon**. Dans l’autre interface, coller le même identifiant et cliquer sur **Ouvrir le rapport** pour reprendre ce lot.
4. Cliquer sur **Confirmer le rapport** pour enregistrer la décision. Vérifier l’horodatage. Pour actualiser un rapport déjà affiché dans l’autre interface, le rouvrir avec son identifiant.
5. Cliquer sur **Exporter le CSV**. L’export comprend une ligne par fichier reçu, même illisible. Un export réalisé en brouillon porte la mention `brouillon`. Après confirmation, un nouvel export contient `confirme` et l’horodatage UTC.

Le lot accepte 20 fichiers et 40 Mio cumulés, dont 10 Mio maximum par image. L’API conserve sa règle de décision à 0,50. Une clé lecteur permet de reprendre et d’exporter un rapport existant. La création et la confirmation exigent une clé contrôleur. [Contrat de l’agent](etape9-agent.md)

## Format commun de l’export

La route authentifiée `GET /v1/lots/{identifiant}/export.csv` génère le CSV depuis SQLite. Le fichier est encodé en UTF-8 avec marqueur BOM, utilise le point-virgule comme séparateur et le point décimal pour les scores. L’ordre et les valeurs correspondent au rapport.

```text
lot;etat;confirme_le;version;seuil;numero;nom;verdict;score_defaut;erreur
```

Le client Java fourni télécharge aussi cet export. Avec un JDK 17 ou plus récent, exécuter depuis le dépôt en renseignant un identifiant réel. La variable `CQ_CLE_API` doit contenir une clé autorisée dans l’API en cours.

```powershell
java examples/ExporterLot.java IDENTIFIANT_DU_LOT
```

## Vérifications

L’essai navigateur lance FastAPI et Streamlit sur des ports temporaires, utilise le vrai champion V2 et la synthèse de secours déterministe, et isole les rapports de démonstration dans une base temporaire. Il envoie le lot mixte dans chaque interface, confirme le rapport, télécharge et relit les deux CSV, puis coupe l’API et vérifie le message d’indisponibilité des deux clients. Chrome doit être installé. [Scénario navigateur](../scripts/verifier_interfaces.py)

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-tests-api.txt playwright==1.65.3
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts/verifier_interfaces.py
```

## Recette de BARRA Mohammed

Le [compte rendu](verification-interfaces-barra.md) détaille les essais sur les deux interfaces et leurs limites.

La [recette complémentaire](recette-barra.md) fournit les captures Web, les traces et l’export à trois lignes. Trois des 22 cas utilisent des simulations. La rédaction réelle avec Qwen est hors de cette recette.
