# Salles libres Perrault

Page web qui montre les salles de cours libres du bâtiment Perrault (ESIEE Paris), à partir des emplois du temps ADE de l'Université Gustave Eiffel.

- `index.html` : la page.
- `data.json` : les créneaux de l'année, régénéré automatiquement.
- `scripts/build_data.py` : télécharge l'export ADE anonyme de Perrault et reconstruit `data.json`.
- `.github/workflows/update.yml` : lance le script toutes les 30 min (6h–21h, lundi–samedi) et enregistre le nouveau `data.json` s'il a changé.

## Règles appliquées

- Seules les salles `PER - xxxx` sont gardées ; l'épi 7 est exclu (inaccessible).
- Numérotation : 1er chiffre = épi, 2e chiffre = étage (2201 = épi 2, 2e étage).
- Le 4e étage est masqué par défaut (labos, à vérifier).

## À changer à la rentrée 2027

Dans `scripts/build_data.py`, vérifier `PROJECT_ID` et `RESOURCE_PERRAULT` (lien « Générer URL » de l'export iCal dans ADE, dossier Salles > ESIEE Paris > Perrault).
