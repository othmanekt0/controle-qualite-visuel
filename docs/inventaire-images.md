# Inspection du jeu Casting

**Trinôme** — KABBAJ Othmane, NAHHAL Abderahmane et BARRA Mohammed.

KABBAJ Othmane pilote cette préparation. Ce relevé technique sert de base à la fiche de données du dossier de lancement.

## Provenance et périmètre

Le jeu de Ravirajsinh Dabhi contient des vues de face de roues moulées de pompe. Nous retenons le dossier `casting_512x512/casting_512x512/`, décrit comme la série sans augmentation. L'archive contient aussi 7 348 images dans `casting_data/`, une version augmentée écartée pour éviter de mélanger une photo source et ses variantes. [Fiche Kaggle](https://www.kaggle.com/datasets/ravirajsinh45/real-life-industrial-dataset-of-casting-product)

## Résultats du 7 décembre 2026

| Contrôle | Observation |
| --- | --- |
| Photos décodées | 1 300 JPEG de 512 × 512 pixels, encodés en RGB |
| Étiquettes issues des dossiers | 781 défectueuses (`def_front`), 519 conformes (`ok_front`) |
| Doublons exacts | 0 copie supplémentaire après comparaison des pixels RGB décodés |
| Intégrité de l'archive | 104 965 698 octets, SHA-256 `a11236976a65d77edd41fa3f8a2803a583157bd7401efc5e7ef5532cf3a00437` |

L'étiquette porte sur la photo entière. Elle ne donne ni le type précis du défaut ni sa position. Le comptage porte sur les photos. Avant de constituer les lots d'apprentissage et de test, il restera à rechercher les quasi-doublons et à examiner la possibilité de regrouper les vues d'une même pièce.

## Reproduire dans PowerShell

Depuis la racine du dépôt, avec Python 3.11 installé (version testée 3.11.9), exécuter les commandes suivantes. La première crée l'environnement local et la troisième récupère l'archive publique. Comparer l'empreinte et les effectifs affichés à ceux du tableau.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
curl.exe -fL "https://www.kaggle.com/api/v1/datasets/download/ravirajsinh45/real-life-industrial-dataset-of-casting-product" -o data/raw/casting.zip
.\.venv\Scripts\python.exe scripts/inspecter_donnees.py
```

## Partage et solution de repli

La fiche indique CC BY-NC-ND 4.0. Pour le rendu pédagogique, l'échantillon pourra contenir des originaux inchangés, avec le titre, le crédit de l'auteur, la source, la licence et les mentions fournies. L'archive complète reste dans `data/raw/`. Les images transformées restent locales. [Licence Creative Commons](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.fr)

En cas d'indisponibilité durable de Casting, la catégorie « metal nut » de MVTec AD offre une autre pièce industrielle. Son entraînement officiel utilise des pièces normales. Ce changement demanderait de revoir la méthode d'apprentissage et de conserver le test officiel séparé. [Présentation et licence de MVTec AD](https://www.mvtec.com/research-teaching/datasets/mvtec-ad)
