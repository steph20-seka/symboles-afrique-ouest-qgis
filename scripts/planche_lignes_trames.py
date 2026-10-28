r"""Planche de contrôle des lignes et trames, rendue par QGIS (les motifs et marqueurs sont dessinés par QGIS).

Pour chaque objet de la couche d'essai (qgis/essai_lignes_trames.gpkg) : rendu sur fond blanc, en couleur et en
monochrome, à 1:25 000 et à 1:100 000, avec la grande et la petite entité de l'objet. Projection UTM 30N (EPSG:32630),
96 dpi, pour que l'échelle affichée soit exacte.

Usage (Python de QGIS, pas le venv) :
  "C:\Program Files\QGIS 3.44.12\bin\python-qgis-ltr.bat" scripts/planche_lignes_trames.py [--codes TRA-05 AGR-07]
      [--echelles 40000 60000] [--suffixe bascule]
  -> build/lignes_trames/planche_lignes_trames.png (ou build/lignes_trames/planche_lignes_trames_<suffixe>.png)
Lancer d'abord python scripts/lignes_trames.py (motifs, styles, couche d'essai).
Profil QGIS : build/profils_qgis/<version>/, posé par env_qgis.isoler_profil() (QGIS_CUSTOM_CONFIG_PATH).
Ne pas poser QT_QPA_PLATFORM=offscreen : sous Windows, le texte sortirait en carrés noirs (env_qgis.py l'interdit).
"""
import env_qgis; env_qgis.isoler_profil()   # profil QGIS sous build/, avant tout import de qgis (voir env_qgis.py)
import argparse, os, sys
from pathlib import Path
from qgis.core import (QgsApplication, QgsVectorLayer, QgsMapSettings, QgsMapRendererSequentialJob, QgsRectangle,
                       QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsProject, QgsSettings, Qgis,
                       QgsExpressionContext, QgsExpressionContextUtils)
from qgis.PyQt.QtCore import QSize, Qt, QRect
from qgis.PyQt.QtGui import QColor, QImage, QPainter, QFont

RACINE = Path(__file__).resolve().parents[1]
COLLECTION = RACINE / "qgis" / "collections" / "icones_ao"
ESSAI = RACINE / "qgis" / "essai_lignes_trames.gpkg"
L, H, DPI = 360, 240, 96                      # vignette en pixels
ECHELLES = (25000, 100000)   # échelles par défaut
TABLES = {"essai_lignes": "lignes", "essai_surfaces": "surfaces"}
UTM = QgsCoordinateReferenceSystem("EPSG:32630")

def drapeaux(*constantes):
    """Combine des constantes Qt en un entier, sous Qt 5 (QGIS 3) comme sous Qt 6 (QGIS 4), où des constantes de types
    différents ne se combinent pas directement."""
    total = 0
    for c in constantes:
        total |= int(c.value) if hasattr(c, "value") else int(c)
    return total

def rendu(couche, centre, echelle, dpi=DPI):
    """Image de la couche autour de centre (coordonnées UTM), à l'échelle demandée ; même emprise quel que soit le dpi."""
    largeur_m = echelle * L / DPI * 0.0254
    hauteur_m = echelle * H / DPI * 0.0254
    ms = QgsMapSettings()
    ms.setLayers([couche]); ms.setDestinationCrs(UTM); ms.setOutputDpi(dpi)
    ms.setOutputSize(QSize(round(L * dpi / DPI), round(H * dpi / DPI)))
    ms.setBackgroundColor(QColor("white"))
    ms.setExtent(QgsRectangle(centre[0] - largeur_m / 2, centre[1] - hauteur_m / 2,
                              centre[0] + largeur_m / 2, centre[1] + hauteur_m / 2))
    # Variables de carte (@map_scale...) : fournies par le canevas et les mises en page de QGIS, à ajouter ici pour
    # que la règle selon l'échelle des styles s'applique au rendu hors interface
    contexte = QgsExpressionContext()
    contexte.appendScopes(QgsExpressionContextUtils.globalProjectLayerScopes(couche))
    contexte.appendScope(QgsExpressionContextUtils.mapSettingsScope(ms))
    ms.setExpressionContext(contexte)
    job = QgsMapRendererSequentialJob(ms); job.start(); job.waitForFinished()
    return job.renderedImage()

def main(codes=None, echelles=ECHELLES, suffixe=None):
    QgsSettings().setValue("svg/searchPathsForSVG", [str(COLLECTION / "svg")])
    lignes = []   # (code, objet, couche couleur, couche monochrome, centre UTM)
    for table, fichier in TABLES.items():
        styles = {v: str(COLLECTION / "style" / f"icones_ao_{fichier}_{v}.qml") for v in ("couleur", "monochrome")}
        couches = {}
        for v, qml in styles.items():
            c = QgsVectorLayer(f"{ESSAI}|layername={table}", f"{table}_{v}", "ogr")
            if not c.isValid():
                sys.exit(f"Couche {table} illisible dans {ESSAI}")
            message, ok = c.loadNamedStyle(qml)
            if not ok:
                sys.exit(f"Style {qml} non chargé : {message}")
            couches[v] = c
        vers_utm = QgsCoordinateTransform(couches["couleur"].crs(), UTM, QgsProject.instance())
        vus = []
        for f in couches["couleur"].getFeatures():
            code = f["code_icone"]
            if f["cas"] != "nomenclature, grande entité" or (codes and code not in codes) or code in vus:
                continue
            vus.append(code)
            # Centre : entre la grande entité et la petite (700 m plus au sud)
            p = vers_utm.transform(f.geometry().centroid().asPoint())
            lignes.append((code, f["objet"], couches["couleur"], couches["monochrome"], (p.x(), p.y() - 180)))
    marge_g, marge_h, ecart = 230, 50, 12
    img = QImage(marge_g + 2 * len(echelles) * (L + ecart), marge_h + len(lignes) * (H + ecart + 8), QImage.Format.Format_ARGB32)
    img.fill(QColor("white"))
    pt = QPainter(img); pt.setRenderHint(QPainter.RenderHint.Antialiasing)
    gras, normal = QFont("Arial", 10, QFont.Weight.Bold), QFont("Arial", 9)
    titres = [f"{v}, 1:{e:,}".replace(",", " ") for v in ("Couleur", "Monochrome") for e in echelles]
    pt.setFont(gras)
    for j, t in enumerate(titres):
        pt.drawText(QRect(marge_g + j * (L + ecart), 10, L, 30), Qt.AlignmentFlag.AlignCenter, t)
    for i, (code, objet, coul, mono, centre) in enumerate(lignes):
        y = marge_h + i * (H + ecart + 8)
        pt.setFont(gras); pt.drawText(QRect(10, y + H // 2 - 30, marge_g - 20, 30), drapeaux(Qt.AlignmentFlag.AlignLeft, Qt.AlignmentFlag.AlignVCenter), code)
        pt.setFont(normal); pt.drawText(QRect(10, y + H // 2, marge_g - 20, 40), drapeaux(Qt.AlignmentFlag.AlignLeft, Qt.TextFlag.TextWordWrap), objet)
        for j, (couche, echelle) in enumerate([(coul, e) for e in echelles] + [(mono, e) for e in echelles]):
            x = marge_g + j * (L + ecart)
            pt.drawImage(x, y, rendu(couche, centre, echelle))
            pt.setPen(QColor("#BBBBBB")); pt.drawRect(x, y, L - 1, H - 1); pt.setPen(QColor("black"))
    pt.end()
    sortie = RACINE / "build" / "lignes_trames"; sortie.mkdir(parents=True, exist_ok=True)
    nom = "planche_lignes_trames" + (f"_{suffixe}" if suffixe else "") + ".png"
    img.save(str(sortie / nom))
    print(f"build/lignes_trames/{nom} : {len(lignes)} objet(s), QGIS {Qgis.version()}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Planche des lignes et trames rendue par QGIS")
    ap.add_argument("--codes", nargs="*", help="identifiants à montrer (ex. TRA-05 AGR-07) ; défaut : tous")
    ap.add_argument("--echelles", nargs="*", type=int, help="dénominateurs d'échelle (défaut : 25000 100000)")
    ap.add_argument("--suffixe", help="suffixe du nom de la planche")
    a = ap.parse_args()
    app = QgsApplication([], False)
    app.initQgis()
    main(a.codes, tuple(a.echelles or ECHELLES), a.suffixe)
    app.exitQgis()
