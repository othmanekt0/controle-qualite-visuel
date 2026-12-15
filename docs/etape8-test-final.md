# Étape 8 · Test final du champion V2

Sur les 193 photos réservées au test, V2 classe correctement **191 pièces**. Une pièce défectueuse est acceptée et une pièce conforme déclenche une alerte. Le rappel des défauts et la précision des alertes atteignent chacun **99,14 %**, au-dessus des cibles respectives de 90 % et 85 %. [Critères définis au cadrage](semaine1/1-descriptif.md)

## Protocole

L’étape 7 a sélectionné V2 sur 193 photos de validation après entraînement sur 904 autres photos. Le test utilise exclusivement la partition `test` du manifeste figé et conserve le seuil de 0,50. Le script résout l’alias MLflow `champion`, charge la version correspondante et vérifie le SHA-256 des poids par rapport au rapport de sélection. Il contrôle aussi l’archive, le manifeste et chaque photo. Les groupes visuels du test sont disjoints de ceux des autres partitions. [Décision de sélection](etape7-mlflow.md) · [Script d’évaluation](../src/evaluer_test_final.py)

| Classe réelle | Prédite défectueuse | Prédite conforme | Total |
| --- | ---: | ---: | ---: |
| Défectueuse | 115 | 1 | 116 |
| Conforme | 1 | 76 | 77 |

| Indicateur | Résultat |
| --- | ---: |
| Rappel des défauts | 115 / 116 · 99,14 % |
| Précision des alertes | 115 / 116 · 99,14 % |
| Exactitude | 191 / 193 · 98,96 % |
| F1 macro | 0,9892 |
| Couverture des décisions automatiques | 193 / 193 · 100 % |

## Les deux erreurs

| Photo | Classe réelle | Score de défaut | Conséquence |
| --- | --- | ---: | --- |
| `cast_def_0_1112.jpeg` | Défectueuse | 0,0020 | La pièce passe le contrôle. |
| `cast_ok_0_8723.jpeg` | Conforme | 0,9576 | La pièce est signalée pour vérification. |

Les deux scores sont éloignés du seuil. Une revue limitée aux scores proches de 0,50 aurait donc laissé passer ces deux erreurs. La couverture de 100 % correspond au mode binaire évalué, sans abstention. Les résultats concernent les images Casting et leurs conditions de prise de vue. Toute évolution réglée après consultation de ces erreurs demandera un nouveau lot indépendant pour mesurer sa performance finale. [193 prédictions individuelles](resultats/predictions-test-final-v2.csv) · [Métriques et empreintes](resultats/test-final-v2.json)

## Vérifier les résultats

Depuis la racine du dépôt, utiliser l’environnement Python, l’archive Casting et le registre local préparés à l’étape 7. Sur un nouveau clone, suivre d’abord les instructions des [étapes 6](etape6-dvc.md) et [7](etape7-mlflow.md) pour reconstituer les entrées et l’alias.

```powershell
.\.venv\Scripts\python.exe -m src.evaluer_test_final
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

La première commande reproduit les scores avec les poids figés et consigne les métriques préfixées par `test_final_` dans l’exécution MLflow du champion. Le dossier d’artefacts `test-final` contient le JSON et le CSV. La seconde commande vérifie notamment que les 193 lignes publiées correspondent au manifeste et que leurs prédictions redonnent la matrice et les indicateurs annoncés.

## Vérification individuelle

NAHHAL Abderahmane a recalculé les métriques à partir du CSV final et vérifié les deux cibles métier. Le [compte rendu et son script](verification-qualification-v2.md) documentent les calculs et les deux erreurs.
