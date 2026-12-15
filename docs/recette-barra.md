# Contrôle de lot — recette et démonstration

BARRA Mohammed · 15 décembre 2026 · [Parcours #20](https://github.com/othmanekt0/controle-qualite-visuel/issues/20) · [Scénarios #23](https://github.com/othmanekt0/controle-qualite-visuel/issues/23)

## Du brouillon au CSV

Répétition technique automatisée sur le Web local avec Chrome et Playwright. Le scénario de [soutenance](soutenance/README.md) conserve la troisième ligne en erreur. Le [premier essai Web et Streamlit](verification-interfaces-barra.md) portait sur deux images valides à l’export.

Lot `6b76eacb-e47b-487f-b3e7-5f7ec489d638` · confirmé le `2026-12-15T15:29:22.894706+00:00` · 1 conforme, 1 défectueuse, 1 erreur.

| Fichier | Décision | Score affiché |
|---|---|---:|
| cast_ok_0_1450.jpeg | conforme | 0,0016 |
| cast_def_0_238.jpeg | défectueuse | 0,9969 |
| illisible.jpeg | IMAGE_ILLISIBLE | aucun |

Le brouillon et le rapport confirmé indiquent « Fichiers à soumettre de nouveau : 1. » La confirmation conserve les décisions et la réserve. Le [CSV téléchargé](barra-export.csv) contient les trois lignes dans l’ordre, les scores sans arrondi et le même horodatage. Le texte de la réserve reste dans le rapport. Le CSV porte le code d’erreur sur la troisième ligne.

[Voir le brouillon](barra-brouillon.png) · [Voir la confirmation](barra-confirme.png) · [Consulter les réponses de l’API et les essais isolés](barra-traces.json)

## Résultats des 22 cas du dépôt

Les numéros suivent le [référentiel](scenarios-agent.md). Les cas 01 à 20 couvrent la demande initiale. Les deux derniers vérifient la validation du texte. Les cas 11, 21 et 22 utilisent des simulations ciblées.

| Cas | Entrée et résultat attendu | Résultat observé | Statut |
|---|---|---|---|
| 01 | JPEG conforme reconnu par V2 | candidat-v2, conforme, 0,0016 | Réussi |
| 02 | JPEG défectueux signalé | défectueuse, 0,9969 | Réussi |
| 03 | Lot de deux images dans l’ordre | 1450 conforme puis 238 défectueuse | Réussi |
| 04 | JPEG illisible ajouté, réserve attendue | Deux décisions, IMAGE_ILLISIBLE, un fichier à soumettre de nouveau | Réussi |
| 05 | Deux JPEG illisibles à refuser | 422, AUCUNE_PHOTO_CLASSABLE, deux erreurs détaillées | Réussi |
| 06 | Envoi vide à refuser | 422, champ photos manquant | Réussi |
| 07 | 21 images à refuser avant inférence | 413, LOT_TROP_GRAND, aucun appel au classement | Réussi |
| 08 | 40 Mio + 5 octets à refuser avant inférence | 413, LOT_TROP_GRAND, aucun appel au classement | Réussi |
| 09 | Deux noms identiques à distinguer | Deux lignes 1 et 2 pour cast_ok_0_1450.jpeg | Réussi |
| 10 | JPEG et texte, format refusé identifiable | JPEG conforme et invalide.txt en FORMAT_NON_PRIS_EN_CHARGE | Réussi |
| 11 | Score injecté au seuil de 0,50 | Verdict defectueuse dans la fonction de classement | Réussi |
| 12 | Analyse interdite au lecteur et sans clé | 403 puis 401 | Réussi |
| 13 | Attendre la décision du contrôleur | Brouillon avec question, sans date de confirmation | Réussi |
| 14 | Lecture autorisée | 200, brouillon et compteurs identiques | Réussi |
| 15 | Refuser champ absent, faux et texte « true » | Trois réponses 422, état brouillon conservé | Réussi |
| 16 | Interdire la confirmation au lecteur | 403, ROLE_INSUFFISANT | Réussi |
| 17 | Confirmer avec la réserve | État confirme, horodatage et résumé conservé après relecture | Réussi |
| 18 | Répéter sans changer la date | Quatre confirmations simultanées après la première, quatre réponses 200 identiques | Réussi |
| 19 | Relire après redémarrage | 200 sur un nouveau processus, rapport intégral identique | Réussi |
| 20 | Refuser un identifiant inconnu | 404, RAPPORT_INCONNU | Réussi |
| 21 | Accepter une proposition autorisée | Bilan 3/1/1 et réserve pour 1 erreur, origine ollama/simulation | Réussi |
| 22 | Préserver le bilan en cas de panne ou de contenu invalide | Même bilan et réserve dans les deux essais, origine gabarit_secours | Réussi |

## Rejouer et présenter

Windows, Python 3.11, roue v1.0.0, modèle candidat-v2, seuil 0,50, dépôt au commit dbc4196. Les tests et ce compte rendu ont été préparés avec Codex. Les appels HTTP utilisent une base SQLite temporaire et des clés de test générées à chaque exécution. Le test 19 redémarre le serveur avec la même base sur un autre port. Le lot utilise le gabarit. Les cas 21 et 22 simulent les réponses du rédacteur, sans évaluer Qwen.

Depuis un dossier vide, après [installation de la roue](etape11-livraison.md) et de Playwright pour Python, avec Chrome installé, adapter le chemin du clone et lancer le [script](barra-recette.py).

~~~powershell
$depot = "C:\chemin\controle-qualite-visuel"
python "$depot\docs\barra-recette.py" $depot
~~~

Le script produit les traces JSON, deux captures et le CSV. Comparer les résultats au tableau en tenant compte du nouvel identifiant et de la nouvelle date. Pour 07 et 08, un contrôle isolé supplémentaire a compté les appels à la fonction de classement.

À l’oral, montrer les deux scores, lire la réserve avant de confirmer, puis retrouver l’erreur ligne 3 du CSV. Rappeler que le lecteur peut consulter le lot et que seul le contrôleur peut confirmer. Une nouvelle confirmation conserve la première date. Cette répétition technique ne documente pas une répétition orale du trinôme.
