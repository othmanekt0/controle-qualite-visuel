# Étape 4 · Premier modèle de contrôle visuel

La référence est une régression logistique entraînée sur CPU. À seuil fixe de 0,50, elle retrouve **106 des 116 photos défectueuses** de validation. Ce modèle servira de point de comparaison pour le prochain candidat.

## Essayer depuis la racine du projet

Dans PowerShell avec l’environnement Python 3.11 de l’étape 2 :

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.reference data/sample/def_front/cast_def_0_238.jpeg
```

Cette commande utilise le [modèle sauvegardé](../models/reference-v1.json). Le champ `id` identifie le contenu de l’image. La sortie observée pour cet exemple public est :

```json
{
  "id": "63eddf293a6cdfc75c759a8bce59c4f6c62686f3737db0d8e5b0a2dd14457926",
  "version": "reference-v1",
  "score_defaut": 0.98517340246295,
  "verdict": "defectueuse"
}
```

Un fichier illisible produit un code de sortie 2 et une erreur structurée. Par exemple, passer `README.md` en entrée renvoie `{"erreur":"IMAGE_ILLISIBLE","fichier":"README.md"}`. Le score indique de quel côté le modèle classe la pièce. La calibration du score et la zone de revue humaine restent à évaluer.

## Répartition des originaux

| Usage | Conformes | Défectueuses | Total |
| --- | ---: | ---: | ---: |
| Apprentissage initial | 283 | 427 | 710 |
| Enrichissement réservé au réentraînement | 77 | 117 | 194 |
| Validation | 77 | 116 | 193 |
| Test final réservé | 77 | 116 | 193 |
| Démonstration publique | 5 | 5 | 10 |

Avant la séparation, chaque photo est réduite à 32 × 32 niveaux de gris. Le contrôle compare les vues par rotations de 90° et réflexions. Une paire est reliée si l’écart des luminosités moyennes est au plus 12 niveaux sur 255 et si l’écart quadratique moyen après centrage, exprimé par sa racine, est au plus 4. Les groupes sont les composantes connexes de ces paires. Sur 1 300 photos, 29 figurent dans 14 groupes de plusieurs vues. Chaque groupe reste entier dans une seule partition. Le jeu ne fournit pas d’identifiant fiable de la pièce physique ; un autre angle ou une rotation intermédiaire peut échapper à ce contrôle.

Les exemples publics et leur groupe sont réservés à la démonstration. Un groupe aux étiquettes contradictoires serait mis de côté pour revue ; aucun ici. Les autres groupes sont répartis par classe avec la graine 22 et les proportions cibles 55 %, 15 %, 15 % et 15 %. Le manifeste associe à chaque photo son étiquette, son empreinte, son groupe et son usage. [Manifeste figé](../data/partitions/reference-v1.csv)

## Apprentissage et validation

Le prétraitement redimensionne la photo en niveaux de gris à 128 × 128 pixels et la découpe en 64 cellules. Trois mesures par cellule décrivent la luminosité moyenne, son écart-type et l’intensité moyenne des contours. La standardisation des 192 valeurs et la régression sont ajustées sur les 710 photos d’apprentissage. Paramètres fixés avant mesure : C = 1, solveur liblinear, graine 22, seuil binaire 0,50, aucune augmentation.

| Vérité terrain en validation | Prédit conforme | Prédit défectueux |
| --- | ---: | ---: |
| Conforme | 65 | 12 |
| Défectueuse | 10 | 106 |

Le rappel des défauts atteint **91,38 %**, la précision des alertes **89,83 %**, le F1 macro **0,881** et l’exactitude **88,60 %**. Les deux cibles proposées (90 % de rappel et 85 % de précision) sont atteintes sur cette validation. Les 10 défauts manqués et les 12 fausses alertes serviront à orienter l’analyse du prochain modèle. Le test final reste réservé ; aucune promotion ni qualification industrielle à ce stade. [Rapport chiffré](resultats/reference-v1.json)

## Reproduire depuis l’archive locale

Le projet utilise exclusivement la série originale de l’archive décrite dans [l’inventaire](inventaire-images.md). Depuis la racine :

```powershell
.\.venv\Scripts\python.exe -m src.donnees
.\.venv\Scripts\python.exe -m src.entrainer_reference
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

La préparation vérifie les empreintes de l’archive et du manifeste. L’entraînement utilise les partitions apprentissage et validation, exporte les paramètres numériques au format JSON puis recharge le fichier et compare les 193 scores obtenus à ceux de scikit-learn, avec une tolérance absolue de 10⁻¹².
