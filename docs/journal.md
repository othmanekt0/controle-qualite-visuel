# Journal de bord

## 7 décembre 2026 — Étape 1

L'utilisateur a choisi le projet 22, agent de contrôle qualité visuel. À sa demande, l'assistant a préparé la structure locale, le descriptif, l'organisation proposée et le processus du cours.

Le nom local `controle-qualite-visuel`, le périmètre limité à un type de pièce, le dataset Casting et les cibles de rappel et précision sont des propositions de cadrage. La répartition du trinôme reste à confirmer.

La fiche du fournisseur décrit une version de 1 300 images sans augmentation préalable et affiche une licence CC BY-NC-ND 4.0. L'acquisition, l'inspection des photos et les conditions de publication des échantillons restent à examiner à l'étape suivante.

La documentation et ses liens locaux sont vérifiés avant le premier commit. Aucun entraînement ou score de modèle n'est déclaré à cette étape.

Validation et relecture du cadrage en attente. Publication GitHub en attente de l'URL du nouveau dépôt. Le projet actif devient le contrôle qualité visuel.

## 7 décembre 2026 — Étape 2

Le cadrage a été publié dans le commit `65be341` et le projet cloné sur le Bureau. Othmane a demandé de poursuivre et a précisé qu'il travaille seul pour le moment. Les rôles du trinôme restent des propositions pour la suite.

L'archive Casting a été récupérée depuis Kaggle. Le script a décodé 1 300 originaux et vérifié les effectifs et les doublons exacts. La procédure et les résultats figurent dans le [relevé d'inspection](inventaire-images.md). Les partitions, l'entraînement et la relecture par un camarade restent à faire.

## 15 décembre 2026 — Recette des interfaces

BARRA Mohammed a testé Web et Streamlit sur la roue 1.0.0 et documenté les verdicts, le refus des fichiers invalides, la confirmation, le CSV et la réouverture. [Compte rendu](verification-interfaces-barra.md) intégré via la [PR #38](https://github.com/othmanekt0/controle-qualite-visuel/pull/38).

## 15 décembre 2026 — Recette complémentaire

BARRA Mohammed a documenté 22 scénarios, dont 3 avec simulations. Le lot Web mixte a conservé sa réserve après confirmation et son fichier illisible figure dans le CSV. La recette vérifie aussi la stabilité de la date de confirmation et la relecture après redémarrage. [Compte rendu](recette-barra.md) et [PR #39 fusionnée](https://github.com/othmanekt0/controle-qualite-visuel/pull/39).

## Vérification du test final

NAHHAL Abderahmane a vérifié les 193 prédictions publiées, la cohérence du seuil et la matrice de confusion. Il a confirmé 99,14 % de rappel et de précision et analysé le défaut manqué et la fausse alerte à partir du CSV. [Compte rendu](verification-qualification-v2.md) et [PR #40](https://github.com/othmanekt0/controle-qualite-visuel/pull/40).
