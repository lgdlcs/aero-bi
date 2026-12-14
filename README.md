# 🪂 Aero-Bi — Parapente & Speed Riding à Morzine-Avoriaz

Site vitrine pour [Aero-Bi](https://www.aero-bi.com/), école de parapente, speed riding et mini-voile à Morzine-Avoriaz (Portes du Soleil).

### 🔗 [Voir le site live →](https://www.aero-bi.com/)

## Features

- **Hero immersif** avec parapentes SVG colorés qui suivent le curseur + montagnes flat vector style travel poster
- **Section avis Google** — carousel infini avec les meilleurs avis (5/5, 627+ avis)
- **Vols biplace** — grille tarifaire complète (Classique, Performance, Sport, Must…)
- **Stages** — onglets Parapente / Speed Riding / Mini-voile
- **Responsive** — mobile-first, navigation hamburger

## Stack

```
HTML · CSS · JavaScript — zéro dépendance
```

## Structure

```
index.html    → Page unique (sections: hero, activités, avis, vols biplace, stages, à propos, vidéos, contact)
style.css     → Styles complets, palette sky/clouds
script.js     → Nav, tabs, parallax curseur parapentes
```

## Régénérer les PDF

```bash
python -m pip install playwright pymupdf
python -m playwright install chromium
python pdfs/build_pdfs.py
```

Produit 6 PDF (versions française et anglaise) :
- `bon-cadeau.pdf` / `bon-cadeau-en.pdf`
- `inscription-stage.pdf` / `inscription-stage-en.pdf`
- `inscription-speedriding.pdf` / `inscription-speedriding-en.pdf`

## Aperçu

- 🪂 Vols biplace de 100€ à 145€
- ⛷️ Stages speed riding dès 115€
- 🌬️ Formation mini-voile S.A.V.
- ⭐ 5/5 Google (627+ avis)

---

<sub>Built with ☕ by [Lucas](https://github.com/lgdlcs)</sub>
