r"""Aperçu de la collection QGIS pour Resource Sharing : les icônes avec fond, en grille, sur fond blanc.

Aucune donnée cartographique (ni OpenStreetMap ni autre) : seulement les SVG de svg/avec-fond/, mêmes icônes et mêmes
noms que la collection, mais en couleurs fixes (les SVG de la collection écrivent param(fill), que seul QGIS lit).
Usage : .venv\Scripts\python.exe scripts/apercu_collection.py   -> qgis/collections/icones_ao/preview/apercu.png
Lancer d'abord python scripts/gen.py (svg/). Rendu SVG -> PNG comme planche.py (cairosvg, sinon Inkscape).
"""
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from gen import RACINE
from planche import rendre_tout

COLLECTION = RACINE / "qgis" / "collections" / "icones_ao"
SORTIE = COLLECTION / "preview" / "apercu.png"
COLONNES, TAILLE, ECART = 9, 64, 16          # 81 icônes : grille de 9 x 9, icônes de 64 px

def main():
    svgs = sorted((RACINE / "svg" / "avec-fond").glob("*.svg"))
    assert [s.name for s in svgs] == sorted(p.name for p in (COLLECTION / "svg" / "avec-fond").glob("*.svg")), \
        "svg/avec-fond et la collection n'ont pas les mêmes icônes : relancer gen.py et gen.py --qgis"
    rendus = rendre_tout({(s, TAILLE) for s in svgs})
    lignes = (len(svgs) + COLONNES - 1) // COLONNES
    cote = lambda n: n * TAILLE + (n + 1) * ECART
    img = Image.new("RGB", (cote(COLONNES), cote(lignes)), "white")
    for k, s in enumerate(svgs):
        x, y = ECART + (k % COLONNES) * (TAILLE + ECART), ECART + (k // COLONNES) * (TAILLE + ECART)
        img.paste(rendus[(s, TAILLE)], (x, y), rendus[(s, TAILLE)])
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    img.save(SORTIE, optimize=True)
    print(f"{SORTIE.relative_to(RACINE).as_posix()} : {len(svgs)} icônes, {img.width} x {img.height} px")

if __name__ == "__main__":
    main()
