# La revue de 6 h (DS Média)

Page : https://betqc.github.io/dsmedia-revue/

Chaque matin, le robot (`.github/workflows/revue.yml`) fait rouler Claude Code sur Opus avec les crédits API du forfait Ultra de Seb. Claude suit `CONSIGNES.md` et écrit l'édition du jour. `outils/valider.py` la vérifie, puis l'ajoute en tête de `revue.json` (7 éditions au plus), et la page est publiée sur GitHub Pages. Le coût de chaque passage est inscrit dans `couts.csv`.

Pour changer la revue : modifier `CONSIGNES.md` (un passage de test part tout seul au push). Pour l'arrêter : onglet Actions, « Revue de 6 h », « Disable workflow ».
