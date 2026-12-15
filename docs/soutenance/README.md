# Répétition du trinôme

**Durée de travail : 12 minutes d’exposé, puis 8 minutes de questions**, selon le support du module (A. Larhlimi, p. 128). Cette répartition de parole est proposée pour la répétition. [Support à projeter](soutenance.pdf) · [Rapport final](../rapport/rapport-final.pdf) · [Release à installer](https://github.com/othmanekt0/controle-qualite-visuel/releases/tag/v1.0.0)

| Temps | Intervenant proposé | À montrer et à dire |
| --- | --- | --- |
| 0:00–1:10 | Othmane | Diapositives 1–2. Montrer la roue de pompe. Expliquer les deux coûts possibles, laisser passer un défaut et déclencher un contrôle inutile. Annoncer le test du lot. |
| 1:10–4:10 | Mohammed | Direct, puis diapositive 3. Envoyer les trois fichiers ci-dessous. Lire les deux scores et la ligne en erreur. Montrer le brouillon avant de confirmer, relever l’heure, télécharger le CSV et retrouver ses trois lignes. Transition : « Ces deux images montrent le parcours. Pour mesurer sa précision, nous avons réservé un autre ensemble. » |
| 4:10–8:10 | Abderahmane | Diapositives 4–6. Expliquer les cinq partitions et le regroupement des vues proches. Montrer le gain d’une seule décision entre V1 et V2. Lire la matrice du test ligne par ligne ; expliquer pourquoi les deux taux de 99,14 % ont ici la même valeur. |
| 8:10–9:10 | Mohammed | Diapositive 7, volet agent. Décrire les droits lecteur/contrôleur, le rôle limité de Qwen et le brouillon persistant. Une confirmation double conserve la première date. |
| 9:10–11:30 | Othmane | Fin de la diapositive 7 puis 8. Distinguer le rôle de DVC de celui de MLflow. Montrer la release et la CI ; conclure par les deux erreurs éloignées du seuil et le besoin de données d’une autre ligne. |
| 11:30–12:00 | Trinôme | Marge de changement d’écran et de transition vers les questions. |

## Démonstration reproductible

1. Avant l’oral, télécharger la roue et ses dépendances. Installer avec Python 3.11 selon le [guide de livraison](../etape11-livraison.md). Préparer les deux JPEG originaux dans `data/sample` et créer un fichier texte enregistré sous `illisible.jpeg`.
2. Démarrer l’API avec la clé de contrôleur et ouvrir `http://127.0.0.1:8012/web/`. Garder la clé hors projection. Si Ollama est indisponible, la synthèse déterministe permet de poursuivre. Ne pas annoncer une génération par Qwen lorsque le champ `redacteur` indique un gabarit.
3. Choisir `cast_ok_0_1450.jpeg`, `cast_def_0_238.jpeg` et `illisible.jpeg`. Attendre **1 conforme, 1 défectueuse et 1 erreur**. Les scores des deux premières photos sont environ 0,0016 et 0,9969. Avant de confirmer, lire à voix haute la réserve concernant le troisième fichier.
4. Cliquer sur **Confirmer le rapport**, puis **Exporter le CSV**. Faire apparaître la colonne d’état et la dernière ligne en erreur. Un lecteur peut consulter ce lot, mais sa clé ne permet pas de confirmer.
5. Si le direct échoue, passer immédiatement aux captures réelles du [brouillon](../rapport/figures/lot-brouillon.png) et du [rapport confirmé](../rapport/figures/lot-confirme.png). Montrer la diapositive 3 et expliquer l’incident. Le PDF des diapositives se projette hors connexion.

## Huit minutes de questions

- **D’où vient 99,14 % ?** Le CSV du test final contient 116 photos étiquetées défectueuses, dont 115 détectées. Le rappel vaut 115/116. La précision est également de 115/116 car une photo conforme a déclenché une alerte.
- **Pourquoi parler de 193 photos deux fois ?** La validation et le test ont chacun 193 photos, mais leurs identifiants et groupes sont distincts. La sélection V1/V2 s’est faite sur la validation.
- **V2 est-il nettement supérieur à V1 ?** Sur validation, il corrige une seule erreur, conserve trois fausses alertes et dépasse les critères convenus. Cette différence ne permet pas de chiffrer un avantage sur une autre usine.
- **Que se passe-t-il si tout le lot est illisible ?** L’API renvoie 422 et détaille les erreurs. Un lot mixte conserve chaque ligne et crée un brouillon.
- **Qwen peut-il changer le nombre de défauts ?** Les compteurs viennent des verdicts V2. Le serveur accepte uniquement des formulations prévues pour ces compteurs et possède un texte de secours.
- **Pourquoi une confirmation humaine ?** Elle consigne l’examen du rapport et sa réserve. Elle ne certifie aucune propriété mécanique et ne modifie aucun score.
- **Que casse un volume multiplié par 100 ?** Les lots sont traités sur CPU et SQLite centralise les écritures locales. Aucun test de charge à cette échelle n’a été réalisé. Il faudrait mesurer le débit avant de dimensionner une file de travail et une base partagée.
- **Qui a réalisé quoi ?** S’appuyer sur le tableau de contributions du rapport et les traces individuelles vérifiables ; distinguer coordination, réalisations, relectures et présentation orale.

## Recompiler le support

Depuis ce dossier, exécuter `pdflatex soutenance.tex` deux fois. Conserver `../rapport/figures` à son emplacement relatif.

## Preuve de la recette

Mohammed peut présenter son [compte rendu Web et Streamlit](../verification-interfaces-barra.md).
