# Rapport final du projet 22

[Compte rendu de remise (6 pages)](compte-rendu.pdf) · [Rapport technique détaillé](rapport-final.pdf) · [Préparer l’oral](../soutenance/README.md) · [Version logicielle évaluée](https://github.com/othmanekt0/controle-qualite-visuel/releases/tag/v1.0.1)

La source reprend le modèle LaTeX distribué dans le module. Le point d’entrée est `main.tex`. Les dix sections, le résumé et les annexes sont dans `sections/`. Le schéma provient du dossier de lancement. Les deux captures proviennent d’un parcours réel sur une base temporaire. Les deux JPEG originaux sont crédités dans le rapport et dans la [notice de l’échantillon](../../data/sample/README.md).

Pour reconstruire le PDF depuis ce dossier avec une distribution TeX incluant le français, exécuter les commandes suivantes. La compilation produit `rapport-final.pdf`.

```shell
pdflatex -interaction=nonstopmode -halt-on-error -jobname=rapport-final main.tex
bibtex rapport-final
pdflatex -interaction=nonstopmode -halt-on-error -jobname=rapport-final main.tex
pdflatex -interaction=nonstopmode -halt-on-error -jobname=rapport-final main.tex
```

Les scores sources et le manifeste sont versionnés dans le dépôt. La section sur les contributions indique la situation attestée au tag logiciel. Chaque membre doit relire et valider sa ligne avant la remise individuelle.

Pour reconstruire le compte rendu court, lancer deux fois `pdflatex -interaction=nonstopmode -halt-on-error compte-rendu.tex`.
