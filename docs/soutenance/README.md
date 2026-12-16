# Répétition du trinôme

**Durée du trinôme : 15 minutes de présentation et démonstration en direct, puis 10 minutes de questions** (Modalités Projet, p. 8). [Support à projeter](soutenance.pdf) · [Compte rendu](../rapport/compte-rendu.pdf) · [Release v1.0.1](https://github.com/othmanekt0/controle-qualite-visuel/releases/tag/v1.0.1)

| Temps | Intervenant | À montrer |
| --- | --- | --- |
| 0:00–2:00 | Othmane | Diapos 1–4. Besoin métier, données et architecture. |
| 2:00–6:30 | Abderahmane | Diapos 5–10. Référence, V1, DVC, V2 et MLflow. Comparatif et test final. |
| 6:30–8:00 | Othmane | Diapos 11–12. API, seuil et parcours de l’agent. |
| 8:00–13:00 | Mohammed | Diapos 13–15 puis direct sur Docker. Lot mixte, brouillon, confirmation et CSV. |
| 13:00–15:00 | Othmane et trinôme | Diapos 16–17. Livraison, preuve CI, limites et transition. |
| 15:00–25:00 | Trinôme | Questions du jury. Chaque membre répond seul à au moins une question. |

## Démonstration reproductible

1. Depuis un clone du dépôt, préparer les deux JPEG de démonstration et un fichier texte nommé `illisible.jpeg`. Démarrer Docker Desktop et lancer `docker compose up --build --wait` avant l’oral, puis garder le service disponible pour la démo en direct.
2. Ouvrir `http://127.0.0.1:8012/web/` et saisir la clé de démonstration ou la clé de contrôleur configurée. Docker Compose utilise le gabarit de synthèse. Garder la clé hors projection.
3. Choisir `cast_ok_0_1450.jpeg`, `cast_def_0_238.jpeg` et `illisible.jpeg`. Attendre **1 conforme, 1 défectueuse et 1 erreur**. Les scores des deux premières photos sont environ 0,0016 et 0,9969. Avant de confirmer, lire à voix haute la réserve concernant le troisième fichier.
4. Cliquer sur **Confirmer le rapport**, puis **Exporter le CSV**. Faire apparaître la colonne d’état et la dernière ligne en erreur. Un lecteur peut consulter ce lot, mais sa clé ne permet pas de confirmer.
5. Si le direct échoue, passer immédiatement aux captures réelles du [brouillon](../rapport/figures/lot-brouillon.png) et du [rapport confirmé](../rapport/figures/lot-confirme.png). Montrer les diapositives 14–15 et expliquer l’incident. Le PDF des diapositives se projette hors connexion.

## Dix minutes de questions

- **D’où vient 99,14 % ?** Le CSV du test final contient 116 photos étiquetées défectueuses, dont 115 détectées. Le rappel vaut 115/116. La précision est également de 115/116 car une photo conforme a déclenché une alerte.
- **Pourquoi parler de 193 photos deux fois ?** La validation et le test ont chacun 193 photos, mais leurs identifiants et groupes sont distincts. La sélection V1/V2 s’est faite sur la validation.
- **V2 est-il nettement supérieur à V1 ?** Sur validation, il corrige une seule erreur, conserve trois fausses alertes et dépasse les critères convenus. Cette différence ne permet pas de chiffrer un avantage sur une autre usine.
- **Que se passe-t-il si tout le lot est illisible ?** L’API renvoie 422 et détaille les erreurs. Un lot mixte conserve chaque ligne et crée un brouillon.
- **Qwen peut-il changer le nombre de défauts ?** Les compteurs viennent des verdicts V2. Le serveur accepte uniquement des formulations prévues pour ces compteurs et possède un texte de secours.
- **Pourquoi une confirmation humaine ?** Elle consigne l’examen du rapport et sa réserve. Elle ne certifie aucune propriété mécanique et ne modifie aucun score.
- **Que casse un volume multiplié par 100 ?** Les lots sont traités sur CPU et SQLite centralise les écritures locales. Aucun test de charge à cette échelle n’a été réalisé. Il faudrait mesurer le débit avant de dimensionner une file de travail et une base partagée.
- **Qui a réalisé quoi ?** S’appuyer sur le tableau de contributions du rapport et les traces individuelles vérifiables ; distinguer coordination, réalisations, relectures et présentation orale.

## Supports de soutenance

Le PDF publié comporte 17 diapositives. Le fichier LaTeX historique correspond à la première version du support.

## Preuve de la recette

Mohammed peut présenter son [compte rendu Web et Streamlit](../verification-interfaces-barra.md).

La [recette complémentaire de Mohammed](../recette-barra.md) fournit le CSV à trois lignes, les captures et les 22 cas. Ce parcours automatisé peut servir de preuve et de support pour la répétition en direct sur Docker.

Pour expliquer le test final, Abderahmane peut présenter son [recalcul des métriques et son analyse des deux erreurs](../verification-qualification-v2.md).
