"""Nombre de lignes des noms de symboles dans le sélecteur de symboles de QGIS, et ordre de la liste.

Le sélecteur (QgsSymbolsListWidget, vue « viewSymbols ») affiche chaque nom sous l'icône, dans une cellule de taille
fixe : au-delà de 3 lignes, le nom est coupé (« … »). La mesure lit la vraie vue : rectangle de texte que le style de
Qt donne à chaque nom (SE_ItemViewItemText), puis retour à la ligne par mots (QTextLayout, WordWrap) comme
QCommonStyle::viewItemDrawText, et nombre de lignes entières qui tiennent en hauteur.
Calibrage (CALIBRAGE) sur des captures du sélecteur de QGIS 3.44 (2026-10-10) : 4 noms coupés, 3 noms entiers. Sous
QGIS 4.0, la cellule est plus large (147 px au lieu de 125) et le calibrage ne se vérifie pas : les chiffres de 4.0
sont indicatifs. Référence : QGIS 3.44.
Ordre : noms dans l'ordre de la liste « All Symbols » du sélecteur, pour une couche de points, de lignes et de
surfaces (tri par défaut de QGIS).

Usage, avec le Python de QGIS (python-qgis-ltr.bat pour 3.44) :
    scripts/mesurer_noms.py [--xml <bibliothèque .xml>] [--noms <liste .json>]
--xml : bibliothèque chargée dans le sélecteur (défaut : qgis/collections/icones_ao/symbol/icones_ao.xml) ; --noms :
noms à mesurer (défaut : ceux du XML). Écrit une ligne « RESULTAT {json} » : cellule, calibrage, lignes par nom,
ordre de la liste. Profil QGIS isolé (build/profils_qgis/mesurer_noms/<version>/). Utilisé par les contrôles
statiques de scripts/tester_extension.py.
"""
import json, sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import env_qgis                                                       # noqa: E402

RACINE = Path(__file__).resolve().parents[1]
XML = RACINE / "qgis" / "collections" / "icones_ao" / "symbol" / "icones_ao.xml"
LIGNES_MAX = 3
# Captures du sélecteur de QGIS 3.44 : nom -> coupé à l'écran ?
CALIBRAGE = {"Atelier artisanal (version formelle, COM-09-F) monochrome": True,
             "Case de santé communautaire (SAN-07) monochrome": True,
             "Vente informelle de médicaments (SAN-05) monochrome": True,
             "Moulin / décortiqueuse (version informelle, COM-07-I)": True,
             "Agent de mobile money (COM-04) monochrome": False,
             "Vente informelle de médicaments (SAN-05)": False,
             "Arbre à palabres (ADM-02) monochrome": False}


def noms_du_xml(chemin):
    return [s.get("name") for s in ET.parse(chemin).getroot().find("symbols")]


def mesurer(xml, noms):
    env_qgis.isoler_profil("mesurer_noms")
    from qgis.core import Qgis, QgsApplication, QgsFillSymbol, QgsLineSymbol, QgsMarkerSymbol, QgsStyle
    from qgis.gui import QgsSymbolsListWidget
    from qgis.PyQt.QtCore import Qt
    from qgis.PyQt.QtGui import QTextLayout, QTextOption
    from qgis.PyQt.QtWidgets import QComboBox, QListView, QStyle, QStyleOptionViewItem, QWidget
    app = QgsApplication([], True)
    app.initQgis()
    style = QgsStyle()
    style.createMemoryDatabase()
    if not style.importXml(str(xml)):
        raise SystemExit(f"bibliothèque illisible : {xml}")

    def attendre():
        for _ in range(20):
            app.processEvents()

    def vue_de(symbole):
        """Sélecteur de symbole d'une couche du type du symbole, liste « All Symbols » (« Favorites » à l'ouverture)."""
        w = QgsSymbolsListWidget(symbole, style, None, None)
        w.resize(900, 700)
        w.show()
        attendre()
        liste = w.findChild(QWidget, "mStyleItemsListWidget")
        combo = liste.findChild(QComboBox, "groupsCombo")
        combo.setCurrentIndex(combo.findText("All Symbols"))
        attendre()
        return w, liste.findChild(QListView, "viewSymbols")

    w, vue = vue_de(QgsMarkerSymbol())
    modele = vue.model()
    index = modele.index(0, 0)
    # Options de dessin de la cellule, comme la vue les prépare (Qt5 : viewOptions ; Qt6 : initViewItemOption)
    if hasattr(vue, "initViewItemOption"):
        opt = QStyleOptionViewItem()
        vue.initViewItemOption(opt)
    else:
        opt = vue.viewOptions()
    opt.rect = vue.visualRect(index)
    opt.features |= QStyleOptionViewItem.ViewItemFeature.HasDisplay | QStyleOptionViewItem.ViewItemFeature.HasDecoration
    if vue.wordWrap():
        opt.features |= QStyleOptionViewItem.ViewItemFeature.WrapText
    style_qt = vue.style()
    marge = style_qt.pixelMetric(QStyle.PixelMetric.PM_FocusFrameHMargin, None, vue) + 1

    def lignes(texte):
        """Nombre de lignes du texte dans la cellule, et nombre de lignes visibles (entières) : le rectangle de texte
        est celui que le style donne à ce texte (Qt5 sous Windows : ajusté au texte, borné par la place sous l'icône)."""
        opt.text = texte
        r = style_qt.subElementRect(QStyle.SubElement.SE_ItemViewItemText, opt, vue)
        disposition = QTextLayout(texte, opt.font)
        option = QTextOption()
        option.setWrapMode(QTextOption.WrapMode.WordWrap)
        disposition.setTextOption(option)
        disposition.beginLayout()
        hauteurs = []
        while True:
            ligne = disposition.createLine()
            if not ligne.isValid():
                break
            ligne.setLineWidth(r.width() - 2 * marge)
            hauteurs.append(ligne.height())
        disposition.endLayout()
        cumul, visibles = 0.0, 0
        for h in hauteurs:
            if cumul + h > r.height():
                break
            cumul += h
            visibles += 1
        return len(hauteurs), max(visibles, 1)

    calibrage = {}
    for nom, coupe in CALIBRAGE.items():
        n, v = lignes(nom)
        calibrage[nom] = {"attendu_coupe": coupe, "lignes": n, "visibles": v, "conforme": (n > v) == coupe}
    mesures = {}
    for nom in noms:
        n, v = lignes(nom)
        mesures[nom] = {"lignes": n, "visibles": v}
    ordre = {}
    for type_, symbole in (("marker", None), ("line", QgsLineSymbol()), ("fill", QgsFillSymbol())):
        if symbole is not None:
            w.close()
            w, vue = vue_de(symbole)
        m = vue.model()
        ordre[type_] = [m.data(m.index(r, 0), Qt.ItemDataRole.DisplayRole) for r in range(m.rowCount())]
    w.close()
    resultat = {"qgis": Qgis.version(), "style_qt": app.style().objectName(),
                "cellule": [opt.rect.width(), opt.rect.height()], "icone": [vue.iconSize().width(), vue.iconSize().height()],
                "police": [opt.font.family(), opt.font.pointSizeF()], "lignes_max": LIGNES_MAX,
                "calibrage": calibrage, "calibrage_conforme": all(c["conforme"] for c in calibrage.values()),
                "noms": mesures, "ordre": ordre}
    app.exitQgis()
    return resultat


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    xml = Path(sys.argv[sys.argv.index("--xml") + 1]) if "--xml" in sys.argv else XML
    noms = (json.loads(Path(sys.argv[sys.argv.index("--noms") + 1]).read_text(encoding="utf-8")) if "--noms" in sys.argv
            else noms_du_xml(xml))
    print("RESULTAT " + json.dumps(mesurer(xml, noms), ensure_ascii=False), flush=True)
