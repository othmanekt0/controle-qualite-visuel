# Fiche de suivi L2 — MVP mesuré

**Projet 22 · Contrôle qualité visuel de pièces moulées**

**Trinôme** · KABBAJ Othmane, NAHHAL Abderahmane et BARRA Mohammed

**Encadrant** · A. Larhlimi

**Statut** · Brouillon rétrospectif pour validation du trinôme. Date de séance et de remise à confirmer.

## 1. Livrable et résultats

Le candidat V1 utilise MobileNetV3 Small comme extracteur figé et une tête logistique ajustée sur 710 photos. La comparaison porte sur les mêmes 193 photos de validation, au seuil de 0,50. La référence manque 10 défauts et génère 12 fausses alertes. V1 manque 1 défaut et génère 3 fausses alertes. Le F1 macro passe de 0,8806 à 0,9783. Le parcours d’analyse de lot crée un brouillon et conserve les erreurs par fichier.

- [Comparaison de la référence et de V1](https://github.com/othmanekt0/controle-qualite-visuel/blob/1de37ee/docs/resultats/comparaison-v1.json)
- [Prédictions appariées sur la validation](https://github.com/othmanekt0/controle-qualite-visuel/blob/1de37ee/docs/resultats/validation-appariee.csv)
- [Pipeline et verrou DVC](https://github.com/othmanekt0/controle-qualite-visuel/tree/3a6b2e3)
- [Analyse de lot et confirmation](https://github.com/othmanekt0/controle-qualite-visuel/commit/2eda0fb)

## 2. Écarts, blocages et validation du jalon

Les mesures citées servent à la sélection sur validation. Le passage en séance de trois cas tirés au hasard dans le jeu de test reste à confirmer. La date du premier parcours intégré en séance reste à confirmer.

## 3. Contribution par membre

| Membre | Trace disponible et éléments à valider |
|---|---|
| KABBAJ Othmane | Auteur des commits techniques cités. Pilotage et intégration documentés dans le rapport. |
| NAHHAL Abderahmane | Vérification du test final de V2 à partir des 193 prédictions publiées, documentée après le jalon. [Compte rendu](../verification-qualification-v2.md) et [PR #40](https://github.com/othmanekt0/controle-qualite-visuel/pull/40). |
| BARRA Mohammed | Recette Web et Streamlit réalisée. [Compte rendu](../verification-interfaces-barra.md) et [PR #38](https://github.com/othmanekt0/controle-qualite-visuel/pull/38). Complément postérieur au jalon : [22 scénarios et preuves](../recette-barra.md), [PR #39](https://github.com/othmanekt0/controle-qualite-visuel/pull/39). |

Pour présenter les résultats au professeur, conserver la distinction entre la validation utilisée pour choisir le candidat et le test final réservé à L3.
