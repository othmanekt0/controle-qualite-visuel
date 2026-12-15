# Planning du trinôme · dossier de lancement

**Consolidateur :** KABBAJ Othmane. **Relecteur proposé :** BARRA Mohammed. Ce planning est une proposition à compléter individuellement. Chaque membre précisera ses propres tâches sur sa branche et reliera sa contribution aux issues correspondantes.

| Membre | Périmètre proposé | Charge |
| --- | --- | ---: |
| KABBAJ Othmane | Contrat de prédiction, référence, API, agent, intégration et livraison | 8 tâches · 16 j |
| NAHHAL Abderahmane | Partitions, DVC, MLflow, qualification et résultats du modèle | 8 tâches · 16 j |
| BARRA Mohammed | Scénarios d’usage, interfaces, tests de bout en bout et soutenance | 8 tâches · 16 j |

## Calendrier et jalons

Hypothèse de travail : quatre semaines à partir du lundi 7 décembre 2026. Les dates sont indicatives, en attendant l’échéance du professeur et les disponibilités du trinôme. Chaque membre dispose de deux créneaux de deux jours par semaine. Le cinquième jour est réservé aux relectures, à l’intégration et à la démonstration du jalon. Les estimations supposent quatre jours-personne disponibles par membre et par semaine.

| Semaine | Jalon attendu | Travaux associés |
| --- | --- | --- |
| S1 · 7–11 déc. | Quatre livrables relus et fusionnés, puis première prédiction en ligne de commande | T01–T06 |
| S2 · 14–18 déc. | Agent accessible par API sur un lot mixte, interface connectée et premiers tests | T07–T12 |
| S3 · 21–25 déc. | MVP F1 à F4 démontrable, Docker opérationnel et CI au vert | T13–T18 |
| S4 · 28 déc.–1er janv. | Évaluation finale, version gelée, rapport et soutenance préparés | T19–T24 |

## Tâches et critères de fin

Chaque ligne représente **deux jours-personne**. F1 désigne la classification d’une photo, F2 l’analyse de lot, F3 le rapport de l’agent avec confirmation humaine et F4 la qualification des modèles.

| Issue | Semaine | Tâche | Fonction | Responsable proposé | Dépend de | Critère vérifiable |
| --- | --- | --- | --- | --- | --- | --- |
| [T01](https://github.com/othmanekt0/controle-qualite-visuel/issues/3) | S1 | Fixer le contrat de prédiction | F1, F2 | Othmane | — | Un exemple JSON précise identifiant, verdict, score, version et erreur de lecture. Les entrées et sorties sont validées sur deux exemples. |
| [T02](https://github.com/othmanekt0/controle-qualite-visuel/issues/4) | S1 | Figer les partitions et le lot de réentraînement | F1, F4 | Abderahmane | — | Un manifeste sépare apprentissage, enrichissement, validation et test. Les groupes de vues apparentées identifiés restent ensemble. L’échantillon public est exclu du test. |
| [T03](https://github.com/othmanekt0/controle-qualite-visuel/issues/5) | S1 | Écrire les 20 scénarios de l’agent | F1–F3 | Mohammed | — | Vingt cas numérotés indiquent entrée et résultat attendu, dont lot mixte, photo illisible, abstention et confirmation. |
| [T04](https://github.com/othmanekt0/controle-qualite-visuel/issues/6) | S1 | Entraîner la référence et livrer le script photo | F1, F4 | Othmane | T01, T02 | Le script recharge la référence sauvegardée et rend un verdict sur une photo. La métrique de validation, la graine et la commande sont consignées. |
| [T05](https://github.com/othmanekt0/controle-qualite-visuel/issues/7) | S1 | Versionner les données avec DVC | F4 | Abderahmane | T02 | Un second répertoire récupère les données par DVC depuis un stockage autorisé et reproduit les empreintes du manifeste. |
| [T06](https://github.com/othmanekt0/controle-qualite-visuel/issues/8) | S1 | Coordonner la relecture du dossier de lancement | F1–F4 | Mohammed | T01, T02, T03 | Les quatre livrables ont une PR approuvée par une autre personne et fusionnée. Chaque membre a saisi ses tâches. Othmane pose le tag semaine1-remis après ces vérifications. |
| [T07](https://github.com/othmanekt0/controle-qualite-visuel/issues/9) | S2 | Exposer la prédiction avec FastAPI | F1 | Othmane | T04 | Une photo valide donne un verdict via /v1 ; un fichier illisible renvoie une erreur structurée. Les tests couvrent clés, rôles et CORS. |
| [T08](https://github.com/othmanekt0/controle-qualite-visuel/issues/10) | S2 | Entraîner le candidat et tracer les essais | F1, F4 | Abderahmane | T04, T05 | Deux runs MLflow comparables lient version DVC, paramètres, métriques de validation et artefact rechargeable. |
| [T09](https://github.com/othmanekt0/controle-qualite-visuel/issues/11) | S2 | Construire les vues inspection et lot | F1, F2 | Mohammed | T01, T03 | Sur réponses de test, les deux vues affichent score et verdict, les compteurs concordent avec les lignes et une erreur de fichier reste visible. |
| [T10](https://github.com/othmanekt0/controle-qualite-visuel/issues/12) | S2 | Exposer l’agent et ses outils | F2, F3 | Othmane | T07 | Un appel API sur lot mixte classe les images valides, signale les refus et produit un brouillon dont les compteurs correspondent aux sorties des outils. |
| [T11](https://github.com/othmanekt0/controle-qualite-visuel/issues/13) | S2 | Régler les seuils et analyser les erreurs | F1, F4 | Abderahmane | T08 | Le rapport de validation donne rappel, précision, faux négatifs et couverture avant et après abstention ; les seuils retenus sont enregistrés. |
| [T12](https://github.com/othmanekt0/controle-qualite-visuel/issues/14) | S2 | Connecter les écrans à l’API | F1, F2 | Mohammed | T07, T09 | Streamlit analyse une photo et un lot sur API réelle. Un test d’indisponibilité affiche un message exploitable. |
| [T13](https://github.com/othmanekt0/controle-qualite-visuel/issues/15) | S3 | Enregistrer les revues et confirmations | F2, F3 | Othmane | T10 | SQLite relie versions, lots et décisions. Confirmer deux fois conserve un seul rapport ; une pièce en attente reste signalée. |
| [T14](https://github.com/othmanekt0/controle-qualite-visuel/issues/16) | S3 | Réentraîner et qualifier avec DVC et MLflow | F4 | Abderahmane | T08, T11 | Le pipeline DVC reproduit le candidat sur le lot enrichi. Deux cas testent acceptation et refus ; la décision réelle sur validation est justifiée et enregistrée. |
| [T15](https://github.com/othmanekt0/controle-qualite-visuel/issues/17) | S3 | Finaliser le rapport de lot et les clients | F2, F3 | Mohammed | T10, T12 | L’interface affiche le brouillon et exporte le CSV. Les clients web et Java lisent un résultat API et gèrent un service indisponible. |
| [T16](https://github.com/othmanekt0/controle-qualite-visuel/issues/18) | S3 | Conteneuriser et intégrer les tests en CI | F1–F4 | Othmane | T13, T14, T15 | L’image Docker démarre ; un test de bout en bout traverse analyse, rapport et confirmation. Les contrôles de qualité passent dans GitHub Actions. |
| [T17](https://github.com/othmanekt0/controle-qualite-visuel/issues/19) | S3 | Rendre la qualification consultable | F4 | Abderahmane | T14 | La vue affiche métriques, seuil manqué, version retenue et erreurs du candidat à partir des résultats enregistrés. |
| [T18](https://github.com/othmanekt0/controle-qualite-visuel/issues/20) | S3 | Vérifier le parcours complet du contrôleur | F1–F3 | Mohammed | T13, T15 | Sur l’API réelle, un lot passe de l’import au rapport confirmé et au CSV ; nombres, réserve et décisions enregistrées concordent. |
| [T19](https://github.com/othmanekt0/controle-qualite-visuel/issues/21) | S4 | Construire et tester les distributions | F1–F4 | Othmane | T16, T17, T18 | La roue et la distribution source sont construites. Une installation hors dépôt charge le modèle qualifié et classe une photo. |
| [T20](https://github.com/othmanekt0/controle-qualite-visuel/issues/22) | S4 | Mesurer le système figé sur le test final | F1, F4 | Abderahmane | T14, T16, T17 | Le modèle et ses seuils sont identifiés avant ouverture du test. Le rapport donne matrice de confusion, rappel, précision, couverture et limites. |
| [T21](https://github.com/othmanekt0/controle-qualite-visuel/issues/23) | S4 | Exécuter le jeu de scénarios et préparer la démonstration | F1–F3 | Mohammed | T03, T16, T18 | Les 20 cas disposent d’un résultat observé et d’un statut. Le parcours de soutenance a été répété avec un lot local. |
| [T22](https://github.com/othmanekt0/controle-qualite-visuel/issues/24) | S4 | Geler la version et préparer la remise | F1–F4 | Othmane | T19, T20, T21 | Le commit candidat est identifié ; les checks passent, la couverture API atteint la cible de 95 % ou l’écart est documenté. Le tag et les distributions identifient le même code. |
| [T23](https://github.com/othmanekt0/controle-qualite-visuel/issues/25) | S4 | Rédiger les résultats et leurs limites | F1, F4 | Abderahmane | T20 | La section évaluation du rapport LaTeX renvoie aux runs, à la version des données, aux erreurs et à la décision de promotion. |
| [T24](https://github.com/othmanekt0/controle-qualite-visuel/issues/26) | S4 | Assembler le rapport et préparer la soutenance | F1–F4 | Mohammed | T19, T20, T21 | Le PDF issu du modèle du cours contient les sections des trois membres et la déclaration d’usage de l’IA. Le trinôme vérifie le PDF final avec la section évaluation de T23 et répète la démonstration. |

## Vue chronologique

Les libellés suivent l’ordre des créneaux dans chaque semaine. Les vendredis servent aux revues de PR et aux contrôles croisés.

```mermaid
gantt
    title Planning prévisionnel · créneaux de deux jours
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    excludes weekends
    section Othmane
    T01 Contrat :t1, 2026-12-07, 2d
    T04 Référence :t4, 2026-12-09, 2d
    T07 API :t7, 2026-12-14, 2d
    T10 Agent :t10, 2026-12-16, 2d
    T13 Historique :t13, 2026-12-21, 2d
    T16 Docker et CI :t16, 2026-12-23, 2d
    T19 Distributions :t19, 2026-12-28, 2d
    T22 Version :t22, 2026-12-30, 2d
    section Abderahmane
    T02 Partitions :t2, 2026-12-07, 2d
    T05 DVC :t5, 2026-12-09, 2d
    T08 Candidat :t8, 2026-12-14, 2d
    T11 Seuils :t11, 2026-12-16, 2d
    T14 Réentraînement :t14, 2026-12-21, 2d
    T17 Qualification :t17, 2026-12-23, 2d
    T20 Test final :t20, 2026-12-28, 2d
    T23 Résultats :t23, 2026-12-30, 2d
    section Mohammed
    T03 Scénarios :t3, 2026-12-07, 2d
    T06 Dossier :t6, 2026-12-09, 2d
    T09 Interfaces :t9, 2026-12-14, 2d
    T12 Connexion API :t12, 2026-12-16, 2d
    T15 Clients :t15, 2026-12-21, 2d
    T18 Parcours :t18, 2026-12-23, 2d
    T21 Démonstration :t21, 2026-12-28, 2d
    T24 Rapport :t24, 2026-12-30, 2d
```

## Dépendances qui conditionnent la remise

Une chaîne critique relie **T02 → T04 → T07 → T10 → T13 → T16 → T20 → T22**. Elle occupe les huit créneaux successifs. Un retard sur les partitions décale le modèle, puis l’API, l’agent, l’intégration et la qualification finale si la marge de revue est consommée. D’autres branches convergent sur les mêmes jalons, notamment T14 et T15 avant T16. Le vendredi de S4, le trinôme rassemble la version de T22, l’évaluation de T23 et le PDF de T24.

Le projet peut avancer en parallèle dès S1. Mohammed prépare les parcours à partir des maquettes et d’exemples de réponses. Abderahmane contrôle les groupes d’images avant qu’Othmane entraîne la référence. L’écart de charge planifié est de **0 jour**.

## Suivi de T18

BARRA Mohammed a exécuté la [recette Web et Streamlit](../verification-interfaces-barra.md) sur la version 1.0.0.

Pour T18 et la partie technique de T21, voir la [recette en 22 scénarios](../recette-barra.md). Les preuves couvrent le lot Web, la confirmation, le CSV, les droits et la persistance. La répétition orale du groupe reste distincte.

Pour la vérification associée à T20, voir le [recalcul des métriques et l’analyse des erreurs](../verification-qualification-v2.md) réalisés par Abderahmane.
