"""Icône de l'extension QGIS : qgis/plugin/icones_ao_installateur/icon.png, 64 x 64 px, fond transparent, rendue depuis
le logo de l'extension, qgis/plugin/icones_ao_installateur/logo.svg (variante B retenue le 2026-10-08 : les quatre
formes de statut de la charte, aux couleurs de domaine, sur une tuile arrondie sombre). Aucune image externe.
icon.png est l'icône déclarée dans metadata.txt (liste des extensions, menu) ; les fenêtres de l'extension chargent
logo.svg directement, pour rester nettes à 125, 150 et 200 %.

Écrit aussi une planche de contrôle, build/extension/icone_controle.png : l'icône à 64, 32, 24 et 16 px, sur fond
clair, gris et sombre (lisibilité à 24 x 24 à vérifier à l'œil).

Usage, avec le Python de QGIS (rendu SVG par Qt), depuis la racine du dépôt :
    "C:\\Program Files\\QGIS 3.44.12\\bin\\python-qgis-ltr.bat" scripts/icone_extension.py
À relancer si logo.svg change, avant python scripts/construire_extension.py.
"""
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))
import env_qgis  # noqa: E402
env_qgis.isoler_profil()

from qgis.core import QgsApplication  # noqa: E402
from qgis.PyQt.QtCore import QRectF, Qt  # noqa: E402
from qgis.PyQt.QtGui import QColor, QImage, QPainter  # noqa: E402
from qgis.PyQt.QtSvg import QSvgRenderer  # noqa: E402

SOURCE = RACINE / "qgis" / "plugin" / "icones_ao_installateur" / "logo.svg"
SORTIE = RACINE / "qgis" / "plugin" / "icones_ao_installateur" / "icon.png"
CONTROLE = RACINE / "build" / "extension" / "icone_controle.png"
TAILLE = 64
FORMAT = QImage.Format.Format_ARGB32


def rendre(taille):
    image = QImage(taille, taille, FORMAT)
    image.fill(Qt.GlobalColor.transparent)
    peintre = QPainter(image)
    peintre.setRenderHint(QPainter.RenderHint.Antialiasing)
    QSvgRenderer(str(SOURCE)).render(peintre, QRectF(0, 0, taille, taille))
    peintre.end()
    return image


def planche(icone):
    """L'icône PNG réduite à 64, 32, 24 et 16 px (comme le fait QGIS dans ses listes), sur trois fonds."""
    tailles, fonds, marge = (64, 32, 24, 16), ("#FFFFFF", "#9A9A9A", "#2B2B2B"), 12
    largeur = sum(tailles) + marge * (len(tailles) + 1)
    hauteur = (max(tailles) + marge) * len(fonds) + marge
    image = QImage(largeur, hauteur, FORMAT)
    image.fill(QColor("#FFFFFF"))
    peintre = QPainter(image)
    peintre.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    for ligne, fond in enumerate(fonds):
        y = marge + ligne * (max(tailles) + marge)
        peintre.fillRect(0, y - marge // 2, largeur, max(tailles) + marge, QColor(fond))
        x = marge
        for t in tailles:
            peintre.drawImage(QRectF(x, y + (max(tailles) - t) / 2, t, t), icone)
            x += t + marge
    peintre.end()
    return image


if __name__ == "__main__":
    app = QgsApplication([], True)
    app.initQgis()
    icone = rendre(TAILLE)
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    assert icone.save(str(SORTIE), "PNG"), SORTIE
    CONTROLE.parent.mkdir(parents=True, exist_ok=True)
    assert planche(QImage(str(SORTIE))).save(str(CONTROLE), "PNG"), CONTROLE
    lue = QImage(str(SORTIE))
    print(f"{SORTIE.relative_to(RACINE).as_posix()} : {lue.width()} x {lue.height()} px, canal alpha "
          f"{lue.hasAlphaChannel()}, coin transparent {lue.pixelColor(0, 0).alpha() == 0}", flush=True)
    print(f"planche de contrôle : {CONTROLE.relative_to(RACINE).as_posix()}", flush=True)
    app.exitQgis()
