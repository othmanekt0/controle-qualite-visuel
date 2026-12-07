# Étape 9 · Analyser un lot et confirmer son rapport

Le contrôleur dépose plusieurs photos en une requête. L’agent appelle le classifieur V2 pour chaque fichier, compte les verdicts et prépare un brouillon. Une ligne en erreur reste visible avec son numéro et son nom. Elle est exclue des compteurs de pièces conformes et défectueuses. Si le lot entier est inexploitable, le contrôleur reçoit le détail des erreurs et peut corriger son envoi.

## Essayer sur le Bureau

1. Depuis le dossier du projet, lancer FastAPI et s’authentifier dans Swagger comme à [l’étape 8](etape8-api.md). Pour la rédaction locale avec Qwen, démarrer aussi Ollama sur le PC (`ollama serve` si le service est arrêté). L’agent utilise par défaut le modèle installé `qwen3:1.7b` sur le port 11434.
2. Dans **POST /v1/lots**, cliquer sur **Try it out** et ajouter les photos via le champ **photos**. Prendre `data/sample/ok_front/cast_ok_0_1450.jpeg` et `data/sample/def_front/cast_def_0_238.jpeg`. Un troisième fichier texte permet de voir comment une erreur est signalée.
3. Cliquer sur **Execute**. Vérifier les lignes, les compteurs et la réserve éventuelle. La réponse contient `etat: "brouillon"`, un identifiant et la question de confirmation. On peut s’arrêter ici et reprendre ensuite avec **GET /v1/lots/{identifiant}**.
4. Pour valider, ouvrir **POST /v1/lots/{identifiant}/confirmation**, coller l’identifiant du brouillon, envoyer le corps ci-dessous et vérifier `etat: "confirme"` et `confirme_le`. Le rapport conserve les erreurs éventuelles et les propositions de V2.

```json
{"confirmer": true}
```

## Contrat et conservation

| Route | Rôles | Résultat |
| --- | --- | --- |
| `POST /v1/lots` | Contrôleur | 201, brouillon avec scores, erreurs par fichier, compteurs et résumé. |
| `GET /v1/lots/{identifiant}` | Lecteur et contrôleur | 200, dernière version du rapport. |
| `POST /v1/lots/{identifiant}/confirmation` | Contrôleur | 200, même rapport confirmé et horodaté en UTC. |

L’envoi accepte jusqu’à 20 fichiers et 40 Mio cumulés. Chaque image suit les limites de l’API photo (JPEG ou PNG, 10 Mio et 16 millions de pixels). Les requêtes trop volumineuses reçoivent 413. Un lot vide, entièrement illisible ou une confirmation invalide reçoit 422. Un identifiant inconnu reçoit 404.

SQLite conserve les brouillons et rapports dans `data/local/rapports.sqlite3`, hors Git. La variable `CQ_BASE_LOTS` permet de choisir un autre chemin. Une confirmation répétée conserve le premier horodatage. Les octets des images ne sont pas archivés. Les résultats décrivent les photos envoyées ; deux entrées qui portent le même nom restent deux lignes distinctes.

## Comment le résumé est vérifié

La fonction de classification est commune aux routes photo et lot. Le score qualifié de V2 donne le verdict binaire au seuil de 0,50. Les compteurs sont calculés à partir des lignes. Pour rédiger le bilan et sa réserve, Qwen reçoit uniquement des propositions de phrases construites avec ces compteurs. L’agent vérifie chaque phrase retournée avant de l’insérer. Le rôle de Qwen consiste à choisir la formulation. La qualification du modèle reste celle du [test final](etape8-test-final.md).

Le champ `redacteur` indique la provenance du résumé. Il vaut `ollama/qwen3:1.7b` lorsque le modèle local a répondu, ou `gabarit_secours` si le modèle est indisponible, dépasse le délai de 60 secondes ou propose du texte incompatible. Un autre modèle local peut être configuré avec `CQ_OLLAMA_MODELE`, et son port avec `CQ_OLLAMA_PORT`.

## Essai de vérification

Un essai avec les deux photos ci-dessus, un JPEG illisible et le modèle local Qwen a produit une pièce conforme, une pièce proposée défectueuse et une erreur. Le brouillon attendait une confirmation explicite. La confirmation de démonstration a été exercée dans une base temporaire. Les tests vérifient aussi la relecture après redémarrage, les rôles et la confirmation concurrente. [Scénarios attendus](scenarios-agent.md) · [Tests de l’agent](../tests/test_agent_lots.py)

```powershell
.\.venv\Scripts\python.exe -m coverage run --source=api.main,src.agent_lots -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m coverage report -m --fail-under=95
```
