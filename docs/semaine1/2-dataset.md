# Jeu de données et échantillon

**Trinôme** — KABBAJ Othmane, NAHHAL Abderahmane et BARRA Mohammed.

Préparation sous la responsabilité de KABBAJ Othmane. Relecteur proposé : BARRA Mohammed. Relecture en attente.

## Ce que contient une observation

Chaque observation est une photo de face d'une roue de pompe submersible. L'étiquette en anglais est portée par le dossier parent. Les dates individuelles de prise de vue sont inconnues. Les observations décrivent des pièces industrielles et la classification utilise uniquement leurs pixels.

Le corpus retenu compte 1 300 JPEG de 512 × 512 pixels, dont 519 conformes et 781 défectueux. L'archive complète se trouve localement dans `data/raw/casting.zip`. Le dépôt contient les instructions d'acquisition et l'empreinte de l'archive. [Inventaire et téléchargement](../inventaire-images.md)

## Échantillon de démonstration

Cinq photos ont été tirées dans chaque classe parmi les originaux, par ordre de nom trié, avec le générateur Python `random.Random(22)`, d'abord dans `ok_front` puis dans `def_front`. Les dix fichiers s'ouvrent, ont une étiquette et sont distincts. Leur répartition équilibrée permet de comparer les deux catégories à l'écran. La fréquence de défauts dans une usine reste inconnue.

L'échantillon est destiné aux démonstrations. Lors de la préparation des partitions, ces dix photos et leurs vues apparentées identifiées seront écartées du test final. Les transformations d'éclairage ou les rotations peuvent rendre deux vues d'une même pièce différentes au niveau des pixels. [Échantillon, crédits et licence](../../data/sample/)

## Utilité pour les fonctionnalités prévues

| Fonction | Utilisation des données |
| --- | --- |
| F1 — Classer une pièce | Apprendre les deux classes à partir des originaux étiquetés et régler sur validation le seuil de revue humaine. |
| F2 — Analyser un lot | Regrouper plusieurs photos pour tester le tableau, les compteurs et l'export. Les lots de démonstration sont assemblés pour l'exercice. |
| F3 — Rédiger un rapport | Comparer les chiffres cités par l'agent aux résultats de son outil et vérifier qu'il sollicite la confirmation humaine. |
| F4 — Qualifier un modèle | Comparer le modèle initial et le modèle réentraîné sur des partitions figées, en suivant notamment le rappel des défauts. |

## Évaluation prévue

Le projet prévoit 20 scénarios d'agent : 6 analyses individuelles, 4 lots mixtes, 4 entrées invalides, 3 cas de faible confiance et 3 parcours de confirmation. Les verdicts de référence viendront des étiquettes pour les photos réservées. Pour les synthèses, le résultat attendu sera calculé à partir des sorties de l'outil. Pour les entrées invalides et les décisions à confirmer, Othmane préparera les réponses attendues avant le réglage, puis les soumettra à relecture.

Si Casting devient indisponible, la catégorie « metal nut » de MVTec AD offre des photos d'écrous. Cette solution changerait le type de pièce et demanderait une référence de détection d'anomalies entraînée sur des pièces normales. [Source de repli](https://www.mvtec.com/research-teaching/datasets/mvtec-ad)
