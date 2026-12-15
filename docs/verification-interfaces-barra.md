# Vérification des interfaces Web et Streamlit

BARRA Mohammed · 15 décembre 2026 · Refs #20

## Conditions de test

- Point de départ sur `main` — `099fac7`. Branche locale `verification/barra-interfaces`.
- [Version v1.0.0](https://github.com/othmanekt0/controle-qualite-visuel/releases/tag/v1.0.0) — `controle_qualite_visuel-1.0.0-py3-none-any.whl`.
- SHA-256 vérifié dans `SHA256SUMS.txt` — `901f83be62fadfec042783738b9e97e3a2d777892e53361c34bdf03f1aa3243c`.
- Windows, Python 3.11, Chrome 158 automatisé par Playwright. API locale sur le port 8012 et Streamlit sur le port 8502.

## Parcours reproductible

1. Charger dans cet ordre [la pièce de référence conforme](../data/sample/ok_front/cast_ok_0_1450.jpeg) et [la pièce de référence défectueuse](../data/sample/def_front/cast_def_0_238.jpeg). Analyser le lot et relever les deux lignes.
2. Confirmer le brouillon, exporter le CSV puis rouvrir le rapport par son identifiant dans une page rechargée.
3. Refaire l’import en ajoutant `invalide.txt` contenant « Pas une image ». Playwright fournit les fichiers directement au champ de sélection. Ce test ne couvre pas le filtre de la boîte de dialogue Windows.

## Interface Web

Lot `da8ddf6d-20a3-46d5-9dbe-75f54ddf6e3c` · candidat-v2 · seuil 0,5

| Essai | Attendu | Observation | Statut |
|---|---|---|---|
| A · Lot mixte | Deux lignes et compteurs cohérents | 1450 conforme (0,0016), 238 défectueuse (0,9969). 1 conforme, 1 défectueuse, 0 erreur. | Réussi |
| B · Texte | Refus ou erreur sans classement | Lot `a54560bc-91fe-4a6d-adc9-19492c1676ee`. Ligne 3 « Non classée », `FORMAT_NON_PRIS_EN_CHARGE`. Compteurs 1, 1, 1. | Réussi |
| C · Confirmation | Conserver le même identifiant | Passage de « Brouillon » à « Confirmé » à 15 h 05 min 55 s UTC. | Réussi |
| C · Export | Retrouver les deux lignes | Noms, ordre, verdicts et scores identiques après arrondi à quatre décimales. État CSV `confirme`. | Réussi |
| D · Réouverture | Retrouver le rapport confirmé | Même identifiant, mêmes résultats et même horodatage. | Réussi |

## Streamlit

Lot `76a22d0e-fd5c-4d1b-8b6f-8a1daf403760` · candidat-v2 · seuil 0,5

| Essai | Attendu | Observation | Statut |
|---|---|---|---|
| A · Lot mixte | Deux lignes et compteurs cohérents | 1450 conforme (0,0016), 238 défectueuse (0,9969). 1 conforme, 1 défectueuse, 0 erreur. | Réussi |
| B · Texte | Refus ou erreur sans classement | Refus à l’import. « Error: text/plain files are not allowed. » Les deux JPEG restent sélectionnés. | Réussi |
| C · Confirmation | Conserver le même identifiant | Passage de « Brouillon » à « Confirmé le 2026-12-15T15:07:44.204572+00:00 ». | Réussi |
| C · Export | Retrouver les deux lignes | Noms, ordre, verdicts et scores identiques après arrondi à quatre décimales. État CSV `confirme`. | Réussi |
| D · Réouverture | Retrouver le rapport confirmé | Même identifiant, mêmes compteurs et même horodatage. | Réussi |

Au premier essai automatisé, « Analyser le lot » est resté désactivé après remplissage immédiat de la clé et tabulation. Aucun message explicatif. La reprise après chargement, avec saisie progressive et validation par Entrée, a permis de terminer le parcours. La cause exacte reste indéterminée.

## Comparaison des exports

| Fichier | Verdict CSV | Score exact dans les deux CSV |
|---|---|---|
| `cast_ok_0_1450.jpeg` | `conforme` | 0.0016348728984621366 |
| `cast_def_0_238.jpeg` | `defectueuse` | 0.9969347838365922 |

Seuls les identifiants et les dates de confirmation diffèrent entre les deux exports. Les deux interfaces écartent le fichier texte des verdicts, à des étapes différentes. Ces deux exemples ne permettent pas d’estimer la précision globale du modèle.
