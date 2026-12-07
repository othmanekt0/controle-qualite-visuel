# Agent de contrôle qualité visuel

Projet 22 du catalogue du module, niveau avancé.

L'application aidera un contrôleur à examiner les photos d'un type de pièce industrielle. Elle proposera un verdict conforme, défectueux ou à vérifier, puis préparera un rapport de lot soumis à validation humaine.

## Avancement

Étape 1 préparée, en attente de validation. Aucun modèle n'est encore entraîné. Les données et l'environnement seront préparés après validation du cadrage.

| Document | Contenu |
| --- | --- |
| [Descriptif](docs/semaine1/1-descriptif.md) | Besoin, fonctionnalités, cibles et limites |
| [Organisation](docs/semaine1/README.md) | Répartition proposée et remise du dossier de lancement |
| [Processus](docs/processus.md) | Étapes du cours et preuves à publier |
| [Journal](docs/journal.md) | Travail réalisé et décisions |

## Équipe proposée

| Membre | GitHub | Responsabilité proposée |
| --- | --- | --- |
| KABBAJ Othmane | othmanekt0 | Coordination, modèle et intégration |
| NAHHAL Abderahmane | AbderrahmaneNahhal | Données, DVC et évaluation |
| BARRA Mohammed | mohammedbarra2005-arch | Interface, tests d'usage et documentation |

Les responsabilités attendent confirmation. Chaque membre contribuera sous son identité et les relectures seront consignées après réalisation.

## Données candidates

La fiche [Casting product image data for quality inspection](https://www.kaggle.com/datasets/ravirajsinh45/real-life-industrial-dataset-of-casting-product) décrit notamment 1 300 photos de pièces moulées sans augmentation préalable, dont 519 conformes et 781 défectueuses. Ces effectifs seront contrôlés sur les fichiers acquis. Sa licence affichée est CC BY-NC-ND 4.0. Les conditions d'utilisation et de publication des échantillons seront documentées avant redistribution.

## Architecture envisagée

```mermaid
flowchart LR
    U[Contrôleur] --> UI[Web et Streamlit]
    UI --> API[FastAPI v1]
    API --> A[Agent et outils]
    A --> M[Modèle qualifié]
    A --> R[Rapport de lot]
    R --> H[Validation humaine]
    D[Photos annotées] --> P[Préparation et partitions]
    P --> T[Entraînement et qualification]
    T --> M
    V[DVC] -. versions .-> P
    E[MLflow] -. expériences .-> T
```

Les versions logicielles et commandes d'installation seront fixées et testées pendant la préparation de l'environnement. Le dépôt GitHub sera raccordé lorsque son URL sera disponible.
