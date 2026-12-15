# Fiche de suivi L3 — Version déployée, évaluée et soutenue

**Projet 22 · Contrôle qualité visuel de pièces moulées**

**Trinôme** · KABBAJ Othmane, NAHHAL Abderahmane et BARRA Mohammed

**Encadrant** · A. Larhlimi

**Statut** · Brouillon rétrospectif pour validation du trinôme. Date de séance et de remise à confirmer.

## 1. Livrable et résultats

V2 est réentraîné sur 904 photos, dont 194 d’enrichissement, puis retenu sur la validation avec une erreur corrigée et trois fausses alertes conservées. Le test final indépendant compte 193 photos. V2 détecte 115 défauts sur 116 et donne une fausse alerte. Rappel et précision des alertes atteignent 99,14 %. L’application analyse un lot mixte, prépare un brouillon, conserve la confirmation humaine et exporte le CSV. La CI a vérifié les distributions hors dépôt et le parcours HTTP dans Docker.

- [Rapport chiffré du test indépendant](https://github.com/othmanekt0/controle-qualite-visuel/blob/cdbe66f/docs/resultats/test-final-v2.json)
- [Décision de promotion et résultats de validation](https://github.com/othmanekt0/controle-qualite-visuel/blob/d99a33f/docs/resultats/reentrainement.json)
- [CI du commit de fusion](https://github.com/othmanekt0/controle-qualite-visuel/actions/runs/47913442267)
- [Release v1.0.0](https://github.com/othmanekt0/controle-qualite-visuel/releases/tag/v1.0.0) · [Rapport corrigé](https://github.com/othmanekt0/controle-qualite-visuel/releases/download/v1.0.0/rapport-final-credits.pdf)

## 2. Écarts, blocages et validation du jalon

La recette depuis un clone neuf sous Docker Desktop a réussi au commit cac7bd6, sans fichier .env ni environnement Python dans le clone. La commande docker compose up --build --wait a attendu le statut healthy. La recette HTTP a vérifié V2, le Web, l'analyse, la confirmation et le CSV. Le mode qualifié est binaire, avec un traitement distinct des fichiers invalides. L’approbation de cet écart de cadrage, le direct conteneurisé en soutenance et la remise à 48 h restent à confirmer.

## 3. Contribution par membre

| Membre | Trace disponible et éléments à valider |
|---|---|
| KABBAJ Othmane | Auteur des commits techniques cités. Pilotage et intégration documentés dans le rapport. |
| NAHHAL Abderahmane | Vérification du test final de V2 à partir des 193 prédictions publiées, documentée après le jalon. [Compte rendu](../verification-qualification-v2.md) et [PR #40](https://github.com/othmanekt0/controle-qualite-visuel/pull/40). |
| BARRA Mohammed | Recette Web et Streamlit réalisée. [Compte rendu](../verification-interfaces-barra.md) et [PR #38](https://github.com/othmanekt0/controle-qualite-visuel/pull/38). Recette de livraison complémentaire : [22 scénarios et preuves](../recette-barra.md), [PR #39](https://github.com/othmanekt0/controle-qualite-visuel/pull/39). |

La qualification automatisée constitue le composant supplémentaire proposé pour le trinôme. Elle relie les données et les mesures au choix du modèle et au test indépendant.
