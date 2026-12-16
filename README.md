# Agent de contrôle qualité visuel

Projet 22 du catalogue du module, niveau avancé. Le trinôme réunit **KABBAJ Othmane**, **NAHHAL Abderahmane** et **BARRA Mohammed**.

L'application aidera un contrôleur à examiner les photos d'un type de pièce industrielle. Elle proposera un verdict conforme, défectueux ou à vérifier, puis préparera un rapport de lot soumis à validation humaine.

## Avancement

Après réentraînement sur 904 photos et sélection sur la validation, MobileNetV3 V2 a été évalué sur 193 photos réservées au test final. Il détecte 115 des 116 pièces défectueuses et signale à tort une pièce conforme. Les scores individuels et la matrice de confusion sont publiés ci-dessous.

| Document | Contenu |
| --- | --- |
| [Descriptif](docs/semaine1/1-descriptif.md) | Besoin, fonctionnalités, cibles et limites |
| [Inspection des images](docs/inventaire-images.md) | Acquisition, environnement, licence et résultats reproductibles |
| [Préparation et modèle de référence](docs/etape4-reference.md) | Tester une photo, reproduire l’entraînement et interpréter la validation |
| [Candidat MobileNetV3 et comparaison](docs/etape5-candidat.md) | Essayer le candidat et comparer les deux modèles sur les mêmes photos |
| [Reproduction avec DVC](docs/etape6-dvc.md) | Récupérer les entrées versionnées, recalculer le pipeline et vérifier les empreintes |
| [Réentraînement et registre MLflow](docs/etape7-mlflow.md) | Comparer V1 et V2, reproduire la décision et consulter le champion |
| [Test final du champion V2](docs/etape8-test-final.md) | Résultats sur 193 photos, deux erreurs de classification et procédure de vérification |
| [Envoyer une photo à FastAPI](docs/etape8-api.md) | Lancer le serveur, essayer Swagger et interpréter le score de défaut de V2 |
| [Analyser un lot et confirmer le rapport](docs/etape9-agent.md) | Plusieurs photos, synthèse locale et confirmation du contrôleur |
| [Interfaces web et Streamlit](docs/etape10-interfaces.md) | Importer les photos, consulter les scores, confirmer le rapport et télécharger le CSV |
| [Release v1.0.1](https://github.com/othmanekt0/controle-qualite-visuel/releases/tag/v1.0.1) et [guide d’installation](docs/etape11-livraison.md) | Installer la roue ou l’archive source, lancer Docker et vérifier le paquet hors dépôt |
| [Compte rendu de remise (6 pages)](docs/rapport/compte-rendu.pdf) | Projet 22, évaluation de V2, limites, contributions et déclaration IA |
| [Soutenance du trinôme](docs/soutenance/README.md) | Support à projeter, démonstration, temps de parole et questions du jury |
| [Organisation](docs/semaine1/README.md) | Répartition proposée et remise du dossier de lancement |
| [Processus](docs/processus.md) | Étapes du cours et preuves à publier |
| [Journal](docs/journal.md) | Travail réalisé et décisions |

## Organisation du trinôme

| Membre | GitHub | Responsabilité proposée |
| --- | --- | --- |
| KABBAJ Othmane | othmanekt0 | Coordination, modèle et intégration |
| NAHHAL Abderahmane | AbderrahmaneNahhal | [Vérification du test final de V2](docs/verification-qualification-v2.md) (PR #40) |
| BARRA Mohammed | mohammedbarra2005-arch | Recette Web et Streamlit ([PR #38](docs/verification-interfaces-barra.md)) et [recette de 22 scénarios](docs/recette-barra.md) (PR #39) |

Les responsabilités attendent confirmation. Chaque membre contribuera sous son identité et les relectures seront consignées après réalisation.

## Données retenues

L'inventaire confirme 519 photos étiquetées conformes et 781 défectueuses. La procédure d'acquisition et les conditions de partage figurent dans le relevé d'inspection ci-dessus.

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

L'inspection utilise Python 3.11 et Pillow. Les dépendances nécessaires à cette étape figurent dans `requirements.txt`.

## Fiches de suivi

- [L1 — Cadrage](docs/suivi/Fiche-L1.md)
- [L2 — MVP mesuré](docs/suivi/Fiche-L2.md)
- [L3 — Livraison et évaluation](docs/suivi/Fiche-L3.md)
