# Processus du cours et publications

Chaque étape sera expliquée, vérifiée puis soumise à la validation de l'utilisateur avant de passer à la suivante. Le journal conservera le travail réellement effectué et son état de publication.

| Étape | Travail | Preuves à publier |
| --- | --- | --- |
| 1 | Cadrage et organisation | Descriptif, processus et premier commit |
| 2 | Environnement et données | Versions, licence, acquisition, inventaire et inspection des images |
| 3 | Dossier de lancement | Dataset, échantillon autorisé, architecture, écrans, tâches et PR relues |
| 4 | Préparation et référence | Partitions figées, doublons, prétraitement et modèle simple |
| 5 | Entraînement et qualification | Candidats comparés, seuils, erreurs et modèle sauvegardé |
| 6 | DVC | Données référencées, pipeline, paramètres, lock, push et pull vérifiés |
| 7 | MLflow et réentraînement | Runs, lot supplémentaire, registre, promotion acceptée et refusée |
| 8 | Qualification finale du champion, puis API | [Test final du classifieur](etape8-test-final.md) et [API de prédiction](etape8-api.md) avec envoi de photo, clés, rôles, erreurs et CORS |
| 9 | Agent | [Agent de lot, synthèse et confirmation](etape9-agent.md) · [Scénarios de vérification](scenarios-agent.md) |
| 10 | Interfaces | [Web et Streamlit](etape10-interfaces.md), compteurs et graphiques, export CSV commun, client Java et essai de coupure de l’API |
| 11 | Livraison | [GitHub Actions, Docker, distributions Python et installation hors dépôt](etape11-livraison.md) |
| 12 | Rapport et soutenance | [Rapport au modèle du module](rapport/rapport-final.pdf), [diapositives](soutenance/soutenance.pdf) et [déroulé à trois](soutenance/README.md) |

DVC, MLflow et les tests seront introduits progressivement dès les premiers essais. Le calendrier sera fixé après confirmation de la date officielle de remise.

## Versionnement

Le premier commit contient le cadrage. Les suivants décriront chaque étape réellement effectuée et ses vérifications. Le dossier de lancement suivra le circuit de relecture du professeur. Les données complètes seront gérées selon leur licence avec DVC. Les fichiers de distribution seront joints aux releases. Les secrets seront fournis par l'environnement local.

Le dépôt local et la copie du Bureau suivent le même projet. [Dépôt GitHub](https://github.com/othmanekt0/controle-qualite-visuel)
