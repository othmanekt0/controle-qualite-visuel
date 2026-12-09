# Descriptif du contrôle qualité visuel

**Trinôme** — KABBAJ Othmane, NAHHAL Abderahmane et BARRA Mohammed.

Projet 22, niveau avancé. Cadrage initial du 7 décembre 2026. Responsable proposé, KABBAJ Othmane. Relecteur proposé, NAHHAL Abderahmane. Validation et relecture en attente.

## Problème métier

Un contrôleur examine les pièces en sortie de production pour repérer les défauts visibles. Accepter une pièce défectueuse peut provoquer une réclamation. Rejeter une pièce conforme entraîne du gaspillage ou une inspection inutile. L'application propose une aide au tri à partir des photos d'un type de pièce.

## Objectif

Avant la remise du module, fournir une application qui classe les photos, signale les cas à vérifier et prépare un rapport de contrôle. Son modèle sera entraîné, réentraîné, évalué et distribué avec une procédure reproductible. La date officielle et le calendrier seront confirmés avec l'équipe et le professeur.

## Utilisateur et scénario

Le contrôleur importe une photo ou un lot. L'application vérifie les entrées, applique le modèle et affiche le verdict et le score. L'utilisateur consulte les photos prioritaires. L'agent prépare une synthèse à partir des sorties des outils et demande confirmation avant de conserver une décision de contrôle. Les résultats sont exportables.

## Fonctionnalités du MVP

| ID | Fonctionnalité | Résultat visible | Priorité |
| --- | --- | --- | --- |
| F1 | Classifier une photo | Verdict, score et erreur explicite si l'image est invalide | Indispensable |
| F2 | Analyser un lot | Tableau des résultats, graphiques et export | Indispensable |
| F3 | Assister le contrôle avec un agent | Outils de classification et synthèse, rapport de lot à valider | Indispensable |
| F4 | Comparer et qualifier les modèles | Évaluation automatisée, erreurs illustrées et décision de promotion | Indispensable, composant supplémentaire du trinôme |

« À vérifier » constitue une abstention de l'application. Les deux classes apprises seront conforme et défectueux. Une classification de photo ne certifie pas les propriétés mécaniques ni les défauts internes de la pièce.

## Données et séparation

Le dataset Casting de Ravirajsinh Dabhi est une piste initiale à confirmer. La version sans augmentation sera privilégiée pour examiner les originaux et définir nos partitions. Le volume, les étiquettes, la licence et les formats seront contrôlés à l'acquisition.

L'apprentissage, la validation et le test final auront des rôles distincts. Les doublons et quasi-doublons seront examinés avant séparation. Les vues identifiables d'une même pièce et les transformations d'une même photo resteront dans une partition commune. Les augmentations autorisées seront appliquées uniquement à l'apprentissage après séparation.

Les hyperparamètres et le seuil d'abstention seront réglés sur validation. Le test final sera réservé à l'évaluation du système fixé. Un lot supplémentaire d'apprentissage sera réservé pour démontrer le réentraînement sans ajouter d'images du test.

## Composants techniques proposés

| Composant | Choix envisagé | Justification et alternative |
| --- | --- | --- |
| Référence | Caractéristiques visuelles et classifieur scikit-learn | Référence rapide sur CPU avant un modèle plus complexe |
| Modèle candidat | Extracteur visuel préentraîné et tête de classification entraînée | Réduire le calcul. Un petit CNN est une alternative selon les mesures matérielles |
| Agent | Orchestrateur avec outils et sorties structurées | Classifier, synthétiser et demander confirmation. Le modèle de langage sera choisi après essai local et examen du budget |
| Mémoire | SQLite | Historiser les analyses et les versions de modèle utilisées |
| API | FastAPI et Pydantic | Contrats v1, clés, rôles et validation des images |
| Interfaces | Streamlit et HTML/JavaScript | Analyser les lots, visualiser et tester les échanges HTTP |
| Expériences | Git, DVC et MLflow | Tracer code, images, partitions, paramètres, métriques et modèles |
| Livraison | Paquet Python et Docker | Utiliser le moteur après installation hors dépôt. Le format du modèle dépendra du framework retenu |
| Qualité | pytest, Ruff, mypy et GitHub Actions | Vérifier données, modèle, API, agent et interfaces. Le client Java sera adapté pendant l'intégration |

## Qualification proposée

Les valeurs ci-dessous sont des objectifs initiaux à discuter avant les essais. Aucun résultat n'est encore mesuré.

| Critère | Cible proposée | Preuve |
| --- | --- | --- |
| Rappel des défauts | Au moins 90 % | Matrice de confusion et nombre de pièces défectueuses acceptées |
| Précision des alertes | Au moins 85 % | Faux rejets au seuil fixé sur validation |
| Réentraînement | Comparaison de deux versions sur le même test réservé | Données et runs identifiés, promotion ou refus argumenté |
| Abstention | Mesurer couverture automatique et erreurs conservées | Rapport avant et après application du seuil |
| Agent | Au moins 20 scénarios définis avant réglage | Cas valides, fichiers invalides, ambiguïtés et confirmations |
| Qualité logicielle | Tests obligatoires réussis et couverture API au moins 95 % | Rapport CI sur la version rendue |

Les métriques du classifieur seront aussi présentées avant abstention pour éviter qu'une couverture automatique très faible masque les erreurs. Les conclusions porteront sur le dataset étudié et ses conditions de prise de vue.

## Réentraînement

Une version initiale sera entraînée sur le premier lot. Une version candidate utilisera ce lot enrichi de photos supplémentaires réservées à l'apprentissage. Le jeu de test restera fixe. Les annotations et leur origine seront tracées. La promotion nécessitera de respecter les critères de qualification. Un réentraînement pourra être refusé.

## Hors périmètre initial

Le périmètre comprend un seul type de pièce et une classification globale. La localisation précise du défaut, l'explication de sa cause industrielle, une caméra de chaîne réelle, le rejet mécanique automatique et la certification de conformité constituent des extensions.

## Écart avec le catalogue

Le catalogue prévoit le contrôle en sortie de ligne, des décisions de tri et des statistiques par lot. Notre première version analysera des lots importés et présentera des propositions à un humain. La connexion à une ligne de production sera étudiée après le prototype. Cette adaptation sera soumise au professeur dans le dossier de lancement.

## Risques

Les doublons, augmentations et changements d'éclairage peuvent fausser l'évaluation. Le temps de calcul dépend du matériel et sera mesuré tôt. L'agent devra reprendre les résultats vérifiés des outils et reconnaître les entrées insuffisantes. La fiabilité visuelle sera présentée dans les limites des images étudiées.

## Source candidate

Ravirajsinh Dabhi, Casting product image data for quality inspection, fiche consultée le 7 décembre 2026. [Page du fournisseur](https://www.kaggle.com/datasets/ravirajsinh45/real-life-industrial-dataset-of-casting-product). Les conditions d'utilisation et de redistribution seront conservées lors de l'acquisition.
