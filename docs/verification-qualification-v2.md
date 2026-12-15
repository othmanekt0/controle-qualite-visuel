# Vérification individuelle de la qualification de MobileNetV3 V2

## Identification

- **Étudiant** — Abderrahmane NAHHAL (`AbderrahmaneNahhal`)
- **Branche** — `verification/nahhal-qualification`
- **Commit de départ** — `852170f`
- **Suivi** — Refs #22
- **Objectif** — Recalculer les mesures du test final du champion à partir des prédictions publiées et vérifier les deux critères métier.

## Sources et reproductibilité

- [CSV des prédictions du test final](resultats/predictions-test-final-v2.csv) et [manifeste des partitions](../data/partitions/reference-v1.csv).
- [README](../README.md), [inventaire des images](inventaire-images.md), [référence](etape4-reference.md) et [candidat V1](etape5-candidat.md).
- [DVC](etape6-dvc.md), [sélection et registre MLflow](etape7-mlflow.md), [critères métier](semaine1/1-descriptif.md), [protocole du test final](etape8-test-final.md) et [préparation de la soutenance](soutenance/README.md).
- [Résultats publiés du test](resultats/test-final-v2.json) et [résultats de validation](resultats/reentrainement.json), utilisés pour comparer les mesures.

Exécuter ce bloc depuis la racine du dépôt dans PowerShell avec un interpréteur Python accessible via `python`. La vérification a été exécutée avec Python 3.12.14 et sa bibliothèque standard. Le script valide le CSV, reconstruit chaque verdict à partir du score et calcule les mesures à partir des effectifs observés.

```powershell
@'
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

csv_path = Path("docs/resultats/predictions-test-final-v2.csv")
columns = ["photo", "classe", "score_defaut", "prediction"]
positive, negative = "defectueuse", "conforme"
threshold = Decimal("0.50")

with csv_path.open(encoding="utf-8-sig", newline="") as source:
    reader = csv.DictReader(source)
    if reader.fieldnames != columns:
        raise SystemExit(f"Colonnes inattendues : {reader.fieldnames}")
    rows = list(reader)

names = Counter(row["photo"] for row in rows)
duplicates = {name: count for name, count in names.items() if count > 1}
print(f"Colonnes : {', '.join(columns)}")
print(f"Lignes : {len(rows)}, photos distinctes : {len(names)}, doublons : {duplicates}")
if not rows or duplicates:
    raise SystemExit("CSV vide ou noms de photos dupliqués")

confusion = Counter()
errors = []
for line, row in enumerate(rows, start=2):
    if None in row or any(not row[column] for column in columns):
        raise SystemExit(f"Ligne {line} : structure ou champ invalide")
    actual, predicted = row["classe"], row["prediction"]
    if actual not in (positive, negative) or predicted not in (positive, negative):
        raise SystemExit(f"Ligne {line} : classe inconnue")
    score = Decimal(row["score_defaut"])
    if not score.is_finite() or not 0 <= score <= 1:
        raise SystemExit(f"Ligne {line} : score hors domaine")
    if predicted != (positive if score >= threshold else negative):
        raise SystemExit(f"Ligne {line} : prediction incoherente")
    confusion[actual, predicted] += 1
    if actual != predicted:
        kind = "FN" if actual == positive else "FP"
        errors.append((line, row["photo"], row["score_defaut"], actual, predicted, kind))

tp, fn = confusion[positive, positive], confusion[positive, negative]
fp, tn = confusion[negative, positive], confusion[negative, negative]
recall, precision = tp / (tp + fn), tp / (tp + fp)
accuracy = (tp + tn) / len(rows)
f1_defect = 2 * tp / (2 * tp + fp + fn)
f1_normal = 2 * tn / (2 * tn + fp + fn)

print("Classes, scores et predictions valides pour toutes les lignes")
print(f"VP={tp}, FN={fn}, FP={fp}, VN={tn}")
print(f"Rappel={recall:.12%}, precision={precision:.12%}, exactitude={accuracy:.12%}")
print(f"F1 defaut={f1_defect:.12f}, F1 macro={(f1_defect + f1_normal) / 2:.12f}")
for label, value, target in (("Rappel", recall, 0.90), ("Precision", precision, 0.85)):
    print(f"{label} >= {target:.0%} : {value >= target}, marge={(value - target) * 100:+.6f} points")
for error in errors:
    print(*error, sep=" | ")
'@ | python -
```

## Contrôles du CSV

| Contrôle | Résultat |
| --- | --- |
| Colonnes | `photo`, `classe`, `score_defaut`, `prediction` |
| Lignes de données et noms distincts | 193 lignes pour 193 noms de photos distincts, aucun doublon de nom |
| Classes réelles et prédites | 193 lignes avec des valeurs prises dans `conforme` et `defectueuse` |
| Scores de défaut | 193 valeurs numériques finies dans l’intervalle [0, 1] |
| Verdict au seuil de 0,50 | 193 verdicts cohérents. Un score ≥ 0,50 donne « défectueuse ». Un score < 0,50 donne « conforme ». |

Le rapprochement par nom de photo et par classe retrouve exactement les 193 entrées de la partition `test` dans le manifeste.

## Matrice de confusion

La classe « défectueuse » est la classe positive.

| Classe réelle | Prédite défectueuse | Prédite conforme | Total |
| --- | ---: | ---: | ---: |
| Défectueuse | 115 VP | 1 FN | 116 |
| Conforme | 1 FP | 76 VN | 77 |
| **Total** | **116** | **77** | **193** |

## Métriques calculées

| Indicateur | Calcul | Résultat | Objectif métier | Marge |
| --- | --- | ---: | ---: | ---: |
| Rappel des défauts | 115 / 116 | 99,14 % | ≥ 90 % · atteint | +9,14 points |
| Précision des alertes | 115 / 116 | 99,14 % | ≥ 85 % · atteint | +14,14 points |
| Exactitude | 191 / 193 | 98,96 % | — | — |
| F1 de la classe défectueuse | 230 / 232 | 0,991379 | — | — |
| F1 macro | (230 / 232 + 152 / 154) / 2 | 0,989196 | — | — |

Le rappel mesure la part des défauts détectés. Un rappel élevé réduit le risque qu’une pièce défectueuse soit libérée et poursuive son parcours en production ou arrive chez le client. La précision mesure la part des alertes qui correspondent à un défaut. L’exactitude mesure la part des verdicts corrects. Le F1 combine rappel et précision par moyenne harmonique. Le F1 macro donne le même poids au F1 de chaque classe.

## Analyse des erreurs

| Fichier (chemin exact dans le CSV) | Score exact | Classe réelle | Classe prédite | Type | Conséquence métier |
| --- | ---: | --- | --- | --- | --- |
| `def_front/cast_def_0_1112.jpeg` | `0.0020422233271910335` | Défectueuse | Conforme | Faux négatif | Sans autre contrôle, la pièce peut être acceptée malgré son défaut. |
| `ok_front/cast_ok_0_8723.jpeg` | `0.9576415703040397` | Conforme | Défectueuse | Faux positif | L’alerte entraîne une inspection supplémentaire et peut retarder la libération de la pièce. |

Les deux scores sont éloignés de 0,50. Une revue réservée aux scores proches du seuil aurait manqué ces erreurs. La validation humaine reste nécessaire pour examiner les alertes, traiter les réserves et confirmer le rapport de lot. Les deux originaux étaient absents de la copie locale. Les observations portent sur les étiquettes, les scores et les décisions du CSV. La cause visuelle de chaque erreur reste inconnue.

## Protocole et limites

| Partition | Conformes | Défectueuses | Total | Usage |
| --- | ---: | ---: | ---: | --- |
| Apprentissage initial | 283 | 427 | 710 | Entraîner la référence et MobileNetV3 V1 |
| Enrichissement | 77 | 117 | 194 | Compléter l’apprentissage de V2 |
| Validation | 77 | 116 | 193 | Comparer les modèles et sélectionner le champion |
| Test final | 77 | 116 | 193 | Évaluer le champion une fois la version et le seuil fixés |
| Démonstration | 5 | 5 | 10 | Illustrer le parcours de contrôle |
| **Total** | **519** | **781** | **1 300** | |

V2 utilise les 710 photos initiales et les 194 photos d’enrichissement, soit **904 photos d’apprentissage**. Les deux versions de MobileNetV3 Small utilisent un extracteur préentraîné sur ImageNet dont les poids sont figés. Pour V2, la standardisation et la régression logistique sont réajustées. Le manifeste contient 1 300 chemins distincts et chaque groupe visuel est cantonné à une seule partition. Les fichiers de validation et de test correspondent à leurs partitions respectives. Si le test servait à régler le seuil, à choisir des hyperparamètres ou à sélectionner une version, le score final profiterait de ces choix et perdrait son indépendance. Toute adaptation fondée sur les erreurs du test appelle une nouvelle évaluation sur un lot indépendant.

La promotion de V2 exigeait, sur validation au seuil de 0,50, d’atteindre les deux cibles métier, de manquer au plus autant de défauts que V1 et d’améliorer strictement le F1 macro. V2 a détecté un défaut supplémentaire (0 FN contre 1), conservé 3 FP et porté le F1 macro de 0,9783 à 0,9837.

| V2 à 0,50 | Rappel | Précision | Exactitude | F1 macro | FN | FP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Validation | 100,00 % | 97,48 % | 98,45 % | 0,9837 | 0 | 3 |
| Test final | 99,14 % | 99,14 % | 98,96 % | 0,9892 | 1 | 1 |

Le test final présente un défaut manqué de plus et deux fausses alertes de moins que la validation. Cela explique la baisse du rappel et la hausse de la précision et de l’exactitude sur ce lot distinct.

Cette contribution consiste exclusivement à vérifier et à recalculer les résultats à partir des prédictions enregistrées dans le CSV. Ni l’inférence ni l’entraînement de MobileNetV3 V2 n’ont été relancés. Le test couvre 193 décisions binaires, sans abstention. Casting contient des vues frontales de roues de pompe moulées, prises dans les conditions d’une seule collection. Les étiquettes sont globales et l’identité des pièces physiques reste incertaine. Un changement d’angle, d’éclairage, de série de fabrication ou de fréquence des défauts peut modifier les performances. L’analyse visuelle ne permet pas de certifier les propriétés mécaniques ni de détecter à elle seule les défauts internes.

## Conclusion

Le recalcul confirme les résultats publiés et la qualification de V2 selon les deux cibles métier sur le test final Casting. La qualification sur une ligne industrielle reste à établir sur des données représentatives de cette ligne.

## Assistance IA

Codex a assisté l’analyse du dépôt et des documents, la rédaction et l’exécution du script, la vérification des calculs et la rédaction du compte rendu.
