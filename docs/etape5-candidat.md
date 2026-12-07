# Étape 5 · Comparaison du candidat et de la référence

**Candidat retenu sur validation : MobileNetV3 Small avec tête logistique.** À seuil égal, il manque une seule pièce défectueuse sur 116 et déclenche trois fausses alertes sur 77 pièces conformes.

| Validation (193 photos) | Référence | Candidat |
| --- | ---: | ---: |
| Défauts détectés / 116 | 106 | 115 |
| Défauts manqués | 10 | 1 |
| Fausses alertes | 12 | 3 |
| Rappel des défauts | 91,38 % | 99,14 % |
| Précision des alertes | 89,83 % | 97,46 % |
| F1 macro | 0,881 | 0,978 |
| Exactitude | 88,60 % | 97,93 % |

Le candidat corrige 19 erreurs de la référence et introduit une nouvelle erreur. Trois photos restent mal classées par les deux modèles. Cette mesure porte sur la validation Casting. Le lot d’enrichissement et le test final restent réservés. [Rapport chiffré](resultats/comparaison-v1.json) · [Prédictions image par image](resultats/validation-appariee.csv)

## Protocole

Les deux modèles utilisent le même [manifeste figé](../data/partitions/reference-v1.csv). Le candidat apprend sur les mêmes 710 photos de Casting que la référence. Le script recharge la référence enregistrée à l’étape 4 et évalue les deux modèles sur les mêmes 193 photos, dans le même ordre. Les 194 photos d’enrichissement, les 193 photos du test final et les 10 exemples publics sont exclus du calcul des métriques.

La référence décrit la luminosité et les contours dans une grille. Le candidat extrait 576 caractéristiques par photo à l’aide de MobileNetV3 Small préentraîné sur ImageNet. Les poids convolutifs restent fixes. Seules la standardisation et la régression logistique sont ajustées sur Casting (C = 1, solveur liblinear, graine 22). Les images RGB sont redimensionnées à 256 pixels sur le petit côté, recadrées au centre à 224 × 224 puis normalisées avec les paramètres ImageNet. Le recadrage peut écarter des indices en périphérie. [Extracteur et prétraitement officiels](https://docs.pytorch.org/vision/0.23/models/generated/torchvision.models.mobilenet_v3_small.html)

Les deux décisions sont binaires au même seuil de 0,50, sans abstention. Le rappel et la précision portent sur la classe défectueuse. La règle choisie pour cette comparaison est de retenir le candidat s’il atteint les deux cibles (rappel ≥ 90 %, précision ≥ 85 %), manque au plus autant de défauts que la référence et améliore le F1 macro. Cette sélection sur validation précède la qualification sur le test final.

## Essai et reproduction sur Windows, Python 3.11

Depuis la racine, installer les dépendances CPU et essayer le [candidat sauvegardé](../models/candidat-v1.pt). Il contient l’extracteur et la tête entraînée.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-candidat.txt
.\.venv\Scripts\python.exe -m src.candidat data/sample/def_front/cast_def_0_238.jpeg
```

Pour reproduire l’apprentissage, utiliser l’archive Casting de l’étape 2 et télécharger les poids d’origine de torchvision. Le script vérifie les empreintes du ZIP, du manifeste et des poids, puis compare les prédictions du candidat rechargé à celles de la tête scikit-learn sur les 193 images.

```powershell
curl.exe -fL https://download.pytorch.org/models/mobilenet_v3_small-047dcff4.pth -o models/mobilenet_v3_small-047dcff4.pth
.\.venv\Scripts\python.exe -m src.comparer_candidat
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
