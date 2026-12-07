# Étape 6 · Reproduire l’entraînement avec DVC

Le pipeline enchaîne trois commandes : préparer les partitions, entraîner la référence, puis entraîner et comparer le candidat. Les entrées versionnées par DVC sont l’archive Casting et les poids ImageNet d’origine. Le manifeste, les modèles entraînés, les rapports et les 193 prédictions restent accessibles directement dans GitHub. DVC inscrit leurs empreintes et celles de leurs dépendances dans `dvc.lock`. [Pipeline](../dvc.yaml) · [Verrou de reproduction](../dvc.lock)

## Depuis la copie du Bureau

Ouvrir PowerShell à la racine du projet. La première ligne place le Python de l’environnement en tête du chemin de recherche pour les processus lancés par DVC.

```powershell
$env:Path = (Resolve-Path .\.venv\Scripts).Path + ';' + $env:Path
dvc remote list
dvc pull
dvc repro
dvc status
python -m unittest discover -s tests -v
```

Pour demander un recalcul complet, exécuter `dvc repro --force --no-run-cache`. Pour afficher les résultats enregistrés, utiliser `dvc metrics show`.

## Depuis un nouveau clone

1. Se placer sur la branche contenant ce pipeline, installer Python 3.11 et créer l’environnement avec `py -3.11 -m venv .venv`.
2. Préfixer le chemin comme ci-dessus puis exécuter `python -m pip install -r requirements-candidat.txt -r requirements-dvc.txt`.
3. Configurer un stockage accessible. Sur le PC d’Othmane, le stockage DVC est un dossier persistant hors des deux clones. Son chemin est conservé dans la configuration locale de chaque clone. Sur une autre machine, utiliser un stockage de l’équipe accessible à cette machine ou récupérer les deux fichiers publics comme décrit ci-dessous.

```powershell
# Sur le PC d’Othmane
$stockage = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Codex\stockage-dvc-controle-qualite-visuel'
dvc remote add --local -d stockage $stockage
dvc pull
dvc repro --force --no-run-cache
dvc repro
```

**Autre machine, sans accès au stockage d’Othmane.** Télécharger l’archive Casting et les poids officiels aux emplacements attendus suivant les étapes 2 et 5. Exécuter ces commandes depuis la racine pour vérifier les téléchargements, alimenter le cache local puis recalculer le pipeline. [Acquisition de Casting](inventaire-images.md) · [Acquisition des poids](etape5-candidat.md)

```powershell
if ((Get-FileHash data/raw/casting.zip).Hash -ne 'a11236976a65d77edd41fa3f8a2803a583157bd7401efc5e7ef5532cf3a00437') { throw 'Archive Casting différente' }
if ((Get-FileHash models/mobilenet_v3_small-047dcff4.pth).Hash -ne '047dcff4addef86ea5bc2eff13c9614dc11f47ab1160d0a71a25e7db994f4e1f') { throw 'Poids ImageNet différents' }
dvc commit data/raw/casting.zip.dvc models/mobilenet_v3_small-047dcff4.pth.dvc
dvc repro --force --no-run-cache
```

## Modifier un paramètre

Les deux valeurs de `regularisation_inverse` dans `params.yaml` pilotent le paramètre C des régressions logistiques. La valeur validée est 1,0 pour chacune. Dans un clone de travail, changer seulement celle du candidat puis lancer `dvc repro --dry` pour voir le calcul prévu. Un véritable `dvc repro` exécute le calcul et actualise le verrou. Comparer les mesures avant d’adopter une modification. [Paramètres](../params.yaml) · [Commande de reproduction DVC](https://doc.dvc.org/command-reference/repro)

## Vérification effectuée le 7 décembre 2026

Sur Windows, avec Python 3.11.9 et DVC 3.67.1, un nouveau clone a démarré sans archive Casting, sans poids ImageNet et sans cache DVC du projet. Le test a réutilisé l’environnement Python de travail. Le stockage `stockage` et le clone sont dans des dossiers distincts du même ordinateur.

| Essai | Observation |
| --- | --- |
| `dvc push`, puis `dvc pull` dans le clone neuf | 2 fichiers transférés, puis 2 fichiers récupérés : 104 965 698 octets pour Casting et 10 306 551 pour les poids ImageNet. |
| Recalcul forcé sans cache d’exécution | Les six sorties ont retrouvé exactement le SHA-256 de l’étape 5 : manifeste, deux modèles, deux rapports et CSV des 193 prédictions. |
| Nouvelle exécution sans modification | Les trois étapes ont été ignorées. `dvc status` a confirmé que les données et le pipeline étaient à jour. Les cinq tests ont réussi. |
| Paramètre du candidat passé de 1,0 à 0,5 dans un clone d’essai | Seul le candidat a été recalculé. Ses poids et ses scores par photo ont changé. Les décisions au seuil 0,50 sont restées identiques sur la validation. |

Avec la configuration validée, le candidat retrouve 115 défauts sur 116 et produit 3 fausses alertes sur 77 pièces conformes. Le partitionnement réserve toujours 194 photos à l’enrichissement et 193 au test final. La sélection du modèle utilise les 193 photos de validation.
