# Introduction à l’Intelligence Artificielle

Support du cours d’introduction à l’IA, FISE A1, UE INFO, IMT Atlantique.

Diapositives en ligne : https://brain-bzh.github.io/fise-S5-introAI/

## Contenu du dépôt

- `project/` : les diapositives (`slides/*.html`), la feuille de style commune (`deck.css`) et l’ordre des diapos (`deck.json`).
- `media/` : les images ; `media/assets.tsv` fait le lien entre les identifiants d’images utilisés dans les diapos et les fichiers.
- `tools/build_site.py` : construit le site [reveal.js](https://revealjs.com) dans `site/`.
- `SOURCES-2026.md` : les sources des chiffres mis à jour fin 2026.
- `local/build_local.py` : construit une version à faire défiler (`local/diapos.html`), pour relire le cours hors présentation.

## Construire et consulter le site en local

```
python3 tools/build_site.py
python3 -m http.server -d site 8000
```

Puis ouvrir http://localhost:8000. Pendant la présentation : flèches pour naviguer, `S` pour la vue présentateur (notes), `F` pour le plein écran, `?print-pdf` à la fin de l’adresse pour imprimer en PDF.

## Publication

Chaque `git push` sur `main` reconstruit et publie le site via GitHub Actions (`.github/workflows/pages.yml`).
