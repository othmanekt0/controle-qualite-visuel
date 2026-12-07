# Scénarios du contrôle de lot

Ces cas définissent le comportement attendu du champion binaire et du rapport de lot. Les cas de revue distinguent une photo inexploitable, un score proche du seuil et la confirmation du document.

| Cas | Entrée ou action | Résultat attendu |
| --- | --- | --- |
| 01 | JPEG conforme de démonstration | Une prédiction conforme, score et version V2. |
| 02 | JPEG défectueux de démonstration | Une alerte et son score. |
| 03 | Une photo de chaque classe | Deux lignes dans l’ordre d’envoi, une de chaque classe. |
| 04 | JPEG illisible parmi deux photos valides | Deux décisions, une erreur identifiée et une réserve dans le résumé. |
| 05 | Tous les fichiers illisibles | Lot refusé avec les erreurs par fichier. |
| 06 | Aucun fichier | Requête refusée. |
| 07 | Plus de vingt photos | Lot refusé avant inférence. |
| 08 | Somme des tailles au-delà de 40 Mio | Lot refusé avant inférence. |
| 09 | Même nom de fichier deux fois | Deux lignes numérotées distinctes. |
| 10 | Un fichier non pris en charge et un JPEG valide | Le format refusé reste identifiable dans le lot. |
| 11 | Score égal au seuil de 0,50 | Verdict binaire défectueux selon le contrat V2, sans seuil de revue ajouté. |
| 12 | Lecteur ou clé absente lors de l’analyse | Action refusée. |
| 13 | Lot valide analysé | Brouillon et question de confirmation, aucune confirmation automatique. |
| 14 | Consultation par un lecteur | Brouillon consultable avec les mêmes compteurs. |
| 15 | Confirmation absente, fausse ou textuelle | Requête refusée, le brouillon reste disponible. |
| 16 | Confirmation par un lecteur | Action refusée. |
| 17 | Confirmation explicite par le contrôleur | Rapport confirmé et horodaté, réserves conservées. |
| 18 | Confirmation répétée, y compris en parallèle | Même identifiant et même horodatage. |
| 19 | Redémarrage puis consultation | Rapport et décisions du modèle retrouvés. |
| 20 | Identifiant de rapport inconnu | Réponse 404. |
| 21 | Rédaction locale avec des propositions conformes aux compteurs | Synthèse validée et origine du texte indiquée. |
| 22 | Rédacteur indisponible ou réponse incohérente | Synthèse de secours exacte et origine explicite. |
