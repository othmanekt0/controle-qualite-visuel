# Étape 7 · Réentraîner et choisir le modèle de contrôle

Le contrôleur cherche en priorité à repérer les pièces défectueuses. Les 194 photos du lot d’enrichissement permettent de vérifier si des exemples supplémentaires réduisent les défauts manqués sans multiplier les fausses alertes.

## Protocole

V1 est le candidat de l’étape 5. Pour V2, les 194 photos rejoignent les 710 photos initiales, soit 904 photos d’apprentissage. L’extracteur MobileNetV3 Small reste figé. Le script réajuste la standardisation et la régression logistique avec les mêmes paramètres (C = 1, graine 22). Les deux versions évaluent les mêmes 193 photos de validation au seuil de 0,50. Les 193 photos du test final restent réservées à l’évaluation ultérieure.

Pour remplacer V1, V2 doit atteindre 90 % de rappel des défauts et 85 % de précision des alertes, manquer au plus autant de défauts que V1 et améliorer strictement le F1 macro. En cas d’égalité du F1, V1 garde sa place.

| Validation | V1 | V2 |
| --- | ---: | ---: |
| Défauts détectés sur 116 | 115 | 116 |
| Défauts manqués | 1 | 0 |
| Fausses alertes sur 77 pièces conformes | 3 | 3 |
| Précision des alertes | 97,46 % | 97,48 % |
| F1 macro | 0,9783 | 0,9837 |

**Décision.** V2 devient le champion de validation. Une pièce défectueuse supplémentaire est reconnue et aucune décision correcte de V1 ne devient incorrecte. Ce gain porte sur une seule photo. [Résultats complets](resultats/reentrainement.json) · [Scores des deux versions pour chaque photo](resultats/validation-reentrainement.csv)

## Reproduire depuis PowerShell

Depuis la racine du dépôt, utiliser Python 3.11 et les entrées Casting et ImageNet décrites à l’étape 6. [Installation des données et du stockage DVC](etape6-dvc.md)

```powershell
$env:Path = (Resolve-Path .\.venv\Scripts).Path + ';' + $env:Path
python -m pip install -r requirements-mlflow.txt -r requirements-dvc.txt
dvc repro reentrainement
python -m src.suivi_mlflow
python -m unittest discover -s tests -v
```

DVC recalcule les sorties dont les dépendances ont changé. Le script de suivi inscrit ensuite deux exécutions MLflow avec les paramètres, les mesures, les partitions, les prédictions et les poids correspondants. Il recharge les deux modèles depuis le registre et compare leurs 193 scores au fichier de validation avant d’attribuer l’alias `champion`. La base SQLite et les artefacts MLflow sont locaux à chaque clone.

## Consulter le résultat

```powershell
.\.venv\Scripts\mlflow.exe ui --backend-store-uri sqlite:///mlflow.db --host 127.0.0.1 --port 5000
```

Ouvrir [l’interface MLflow locale](http://127.0.0.1:5000) pendant que la commande tourne. Dans **Experiments**, sélectionner **Controle visuel - reentrainement**, puis comparer les exécutions `candidat-v1` et `candidat-v2`. Dans **Models**, ouvrir `controle-qualite-mobilenet` pour retrouver l’alias `champion`. L’application peut charger le modèle sélectionné avec l’URI `models:/controle-qualite-mobilenet@champion` depuis le même registre.
