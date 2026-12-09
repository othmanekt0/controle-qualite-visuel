# Architecture et maquettes du contrôle qualité visuel

**Trinôme** — KABBAJ Othmane, NAHHAL Abderahmane et BARRA Mohammed.

Préparé pour le dossier de lancement sous la responsabilité de KABBAJ Othmane. Relecture proposée à BARRA Mohammed.

## Architecture prévue

![Architecture du contrôle visuel, de l’import d’une photo à la confirmation du rapport, et du réentraînement à la sélection du modèle actif](img/architecture.png)

Sur la ligne du haut, les flèches vers la droite suivent la requête. Au retour, chaque photo reçoit un score de défaut, un verdict proposé et la version du modèle. Une photo illisible produit une erreur attachée au fichier et reste hors du décompte des pièces classées.

| Composant | Responsabilité | Fonction |
| --- | --- | --- |
| Interfaces Streamlit et web | Importer une ou plusieurs photos, consulter les résultats et exporter le lot. | F1, F2, F3, F4 |
| API FastAPI et Pydantic | Valider l’image et les droits, transmettre la demande, renvoyer un résultat structuré. Le client Java pourra utiliser le même contrat HTTP. | F1 à F4 |
| Agent et outils | Appeler le classifieur, agréger les verdicts par lot et fournir ces chiffres au modèle de langage pour rédiger un brouillon. L’API vérifie les chiffres du rapport avant affichage. | F1, F2, F3 |
| Modèle actif | Produire un score pour les deux classes apprises. Le seuil de revue, réglé sur validation, détermine quand afficher « À vérifier ». | F1, F2 |
| SQLite | Associer le lot, les verdicts proposés, la version du modèle, la décision du contrôleur et l’état du rapport. | F2, F3 |
| Données et DVC | Versionner les photos et les partitions, dont le lot supplémentaire réservé au réentraînement. | F4 |
| Entraînement | Entraîner la référence, puis le candidat sur les données enrichies. | F4 |
| Évaluation et MLflow | Enregistrer les paramètres, versions de données, mesures et erreurs par essai. | F4 |
| Qualification | Comparer sur validation, conserver la version active en cas de refus et réserver le test final au système fixé. Exposer le résultat au responsable modèle. | F4 |

Le paquet Python et Docker serviront à livrer l’application. GitHub Actions exécutera les tests du modèle, de l’API et de ses clients avant livraison.

## Écrans et parcours

Les quatre écrans représentent l’application prévue. Le lot L-024, les scores, les versions et les métriques sont fictifs. Les cibles de qualification reprennent les propositions du [descriptif](1-descriptif.md).

| Écran | Fonctionnalités visibles | Action principale |
| --- | --- | --- |
| [Inspection d’une pièce](img/inspection.png) | F1 — Photo, score, verdict et revue humaine | Importer une photo ou plusieurs fichiers, puis examiner une pièce incertaine. |
| [Résultats du lot](img/lot.png) | F2 — Répartition, tableau des pièces et export CSV | Ouvrir une photo depuis sa ligne, exporter le lot ou préparer un rapport. |
| [Rapport de contrôle](img/rapport.png) | F3 — Synthèse chiffrée, réserve et confirmation | Vérifier la synthèse puis confirmer sa conservation. |
| [Qualification des modèles](img/qualification.png) | F4 — Comparaison, seuils et décision | Examiner le critère manqué et ouvrir les erreurs du candidat. |

### 1. Examiner une pièce

![Photo d’une roue, score illustratif de 0,48, verdict à vérifier et boutons de revue](img/inspection.png)

Le contrôleur importe quatre photos. Il peut examiner la pièce P-003, dont le score de défaut de 0,48 déclenche une demande de revue dans cet exemple. La photo affichée est issue du jeu de Ravirajsinh Dabhi, qui remercie PILOT TECHNOCAST. [Original, crédits et licence CC BY-NC-ND 4.0](../../data/sample/)

### 2. Parcourir le lot

![Lot de quatre pièces, deux proposées conformes, une défectueuse et une à vérifier, avec accès aux photos et au CSV](img/lot.png)

Le contrôleur laisse P-003 en attente et ouvre le lot. Il retrouve les quatre propositions, puis choisit « Préparer le rapport ».

### 3. Confirmer la synthèse

![Brouillon de rapport avec les trois compteurs, la réserve sur P-003 et la confirmation humaine](img/rapport.png)

L’agent reprend les compteurs du tableau. Le contrôleur peut revenir au lot ou confirmer le rapport avec la réserve sur P-003. Cette confirmation enregistre le document. La décision sur la pièce exige une action distincte dans l’écran d’inspection.

### 4. Examiner un réentraînement

![Qualification du candidat avec un rappel de 88 % pour une cible de 90 % et décision de conserver la version active](img/qualification.png)

Depuis « Modèles », le responsable compare les versions sur la même validation. Dans cet exemple, la précision du candidat passe de 87 % à 90 %, mais son rappel des défauts tombe à 88 %, sous la cible de 90 %. La version v1 reste active.
