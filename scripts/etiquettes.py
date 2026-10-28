"""Styles d'étiquettes livrés avec la bibliothèque, pour QGIS (QML limités à la catégorie « Étiquettes », qui se chargent
sans toucher à la symbologie de la couche).

Écrit, avec le Python de QGIS :
  qgis/collections/icones_ao/style/icones_ao_etiquettes_points.qml    icônes : 8 pt, halo blanc de 0,8 mm, positions
                                                                      autour du symbole à 1 mm de son bord, césure vers
                                                                      18 caractères
  qgis/collections/icones_ao/style/icones_ao_etiquettes_lignes.qml    lignes : 7,5 pt, halo de 0,8 mm, étiquette courbe
                                                                      au-dessus de la ligne, sur la ligne faute de place,
                                                                      répétée tous les 100 mm ; distance à l'axe : demi-
                                                                      emprise du symbole + 1 mm (DEMI_EMPRISE de
                                                                      lignes_trames.py), 1 mm pour les autres lignes
  qgis/collections/icones_ao/style/icones_ao_etiquettes_surfaces.qml  surfaces : 8 pt en italique, halo de 1,0 mm,
                                                                      horizontale dans la surface, ou à 1 mm hors de la
                                                                      surface si elle n'y tient pas, reliée alors à la
                                                                      surface par un trait de rappel de 0,2 mm ; césure
                                                                      vers 18 caractères
  qgis/collections/icones_ao/style/icones_ao_etiquettes_obstacle.qml  couche d'icônes sans étiquettes, mais obstacle pour
                                                                      les étiquettes des autres couches
  qgis/collections/icones_ao/symbol/icones_ao_etiquettes.xml          réglages d'étiquettes pour le gestionnaire de styles
Texte : champ « nom », lu par attribute(@feature, 'nom') : une entité sans nom, ou une couche sans champ « nom », n'a
pas d'étiquette, sans erreur. Couleur #1A1A1A (le noir des icônes). Police Arial, modifiable dans Étiquettes > Texte :
un attribut fontFamily vide laissait Qt prendre une police installée quelconque (sous QGIS 3.44, une police AutoCAD du
poste d'essai, aux lettres fausses). Banc d'essai et choix : docs/decisions.md (M1 et sa correction, 2026-10-05).

Usage : "C:\\Program Files\\QGIS 3.44.12\\bin\\python-qgis-ltr.bat" scripts/etiquettes.py
Profil QGIS : build/profils_qgis/<version>/, posé par env_qgis.isoler_profil() (QGIS_CUSTOM_CONFIG_PATH).
Ne pas poser QT_QPA_PLATFORM=offscreen : sous Windows, le texte sortirait en carrés noirs (env_qgis.py l'interdit).
"""
import env_qgis; env_qgis.isoler_profil()   # profil QGIS sous build/, avant tout import de qgis (voir env_qgis.py)
import ast, os, re, tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from qgis.core import (QgsApplication, QgsVectorLayer, QgsPalLayerSettings, QgsVectorLayerSimpleLabeling, QgsTextFormat,
                       QgsTextBufferSettings, QgsStyle, QgsMapLayer, QgsSimpleLineCallout, QgsCallout, QgsLineSymbol,
                       QgsProperty, Qgis)
from qgis.PyQt.QtGui import QColor
import lecture_xlsx          # lecteur .xlsx commun avec qml.py, sans openpyxl (absent du Python de QGIS)

RACINE = Path(__file__).resolve().parents[1]
COLLECTION = RACINE / "qgis" / "collections" / "icones_ao"
NOMENCLATURE = Path(os.environ.get("NOMENCLATURE", RACINE / "data" / "nomenclature_icones_afrique_ouest.xlsx"))  # comme gen.py
CHAMP = "attribute(@feature, 'nom')"
NOIR = "#1A1A1A"             # comme NOIR de gen.py (non importé : gen.py demande openpyxl, absent du Python de QGIS)
CESURE = 18                  # caractères par ligne au plus, avant césure automatique
POLICE = "Arial"
ECART = 1.0                  # mm entre le symbole de ligne et son étiquette
MM, PT = Qgis.RenderUnit.Millimeters, Qgis.RenderUnit.Points
DISTANCE = QgsPalLayerSettings.Property.LabelDistance
AFFICHER = QgsPalLayerSettings.Property.Show

def _texte(taille, halo, italique=False):
    f = QgsTextFormat(); f.setSizeUnit(PT); f.setSize(taille); f.setColor(QColor(NOIR))
    police = f.font(); police.setFamily(POLICE); police.setItalic(italique); f.setFont(police)
    b = QgsTextBufferSettings(); b.setEnabled(True); b.setColor(QColor("white")); b.setSizeUnit(MM); b.setSize(halo)
    f.setBuffer(b); return f

def constantes(chemin):
    """Constantes d'un script (lignes_trames.py, qml.py), lues sans l'importer : ces scripts importent gen.py, qui
    demande openpyxl, absent du Python de QGIS. Seules les affectations de constantes (nombres, noms, opérations,
    dictionnaires, round()) sont évaluées, dans l'ordre du fichier."""
    permis = (ast.Constant, ast.Name, ast.Load, ast.BinOp, ast.UnaryOp, ast.operator, ast.unaryop, ast.Dict, ast.Tuple,
              ast.Call)
    noms = {}
    for n in ast.parse(chemin.read_text(encoding="utf-8")).body:
        if isinstance(n, ast.Assign) and all(isinstance(x, permis) for x in ast.walk(n.value)) and                 all(isinstance(x.func, ast.Name) and x.func.id == "round" for x in ast.walk(n.value) if isinstance(x, ast.Call)):
            try:
                exec(compile(ast.Module([n], type_ignores=[]), str(chemin), "exec"), {"__builtins__": {"round": round}}, noms)
            except NameError:
                pass
    return noms

def demi_emprises():
    """Table DEMI_EMPRISE de lignes_trames.py : code -> demi-emprise du symbole de ligne (mm)."""
    return constantes(RACINE / "scripts" / "lignes_trames.py")["DEMI_EMPRISE"]

def affichage_icones():
    """Expression d'affichage des étiquettes d'icônes : toutes jusqu'à 1:SEUIL_DETAIL (seuil effectif de qml.py,
    tolérance comprise), niveau 1 seulement au-delà, comme les icônes elles-mêmes (qml.py). Niveau : champ facultatif
    « niveau » de l'entité, sinon niveau du code, lu dans la nomenclature ; code inconnu ou vide : niveau 1."""
    seuil = constantes(RACINE / "scripts" / "qml.py")["SEUIL_EFFECTIF"]
    niveaux = lecture_xlsx.niveaux(NOMENCLATURE)
    code = "left(attribute(@feature, 'code_icone'), 6)"
    cas = " ".join(f"WHEN {code} IN ({', '.join(repr(k) for k in sorted(c for c, v in niveaux.items() if v == n))}) THEN {n}"
                   for n in (2, 3))
    return f"@map_scale <= {seuil} OR coalesce(attribute(@feature, 'niveau'), CASE {cas} ELSE 1 END) <= 1"

def distance_lignes():
    """Expression de la distance entre l'axe d'une ligne et son étiquette : demi-emprise du symbole + ECART."""
    cas = " ".join(f"WHEN attribute(@feature, 'code_icone') = '{code}' THEN {round(d + ECART, 2)}"
                   for code, d in demi_emprises().items())
    return f"CASE {cas} ELSE {ECART} END"

def _base(taille, halo, italique=False):
    s = QgsPalLayerSettings(); s.enabled = True; s.isExpression = True; s.fieldName = CHAMP
    s.setFormat(_texte(taille, halo, italique)); return s

def points():
    s = _base(8, 0.8)
    s.placement = Qgis.LabelPlacement.OrderedPositionsAroundPoint
    s.offsetType = Qgis.LabelOffsetType.FromSymbolBounds      # distance comptée depuis le bord du symbole
    s.dist, s.distUnits = 1.0, MM
    s.autoWrapLength, s.useMaxLineLengthForAutoWrap = CESURE, True
    p = s.dataDefinedProperties(); p.setProperty(AFFICHER, QgsProperty.fromExpression(affichage_icones()))
    s.setDataDefinedProperties(p)                              # au-delà du seuil, étiquettes des icônes de niveau 1 seules
    return s

def lignes():
    s = _base(7.5, 0.8)
    s.placement = Qgis.LabelPlacement.Curved                   # pas de césure : QGIS ne coupe pas les étiquettes courbes
    drapeaux = (Qgis.LabelLinePlacementFlag.AboveLine | Qgis.LabelLinePlacementFlag.OnLine
                | Qgis.LabelLinePlacementFlag.MapOrientation)  # au-dessus au sens de la carte ; sur la ligne faute de place
    if isinstance(drapeaux, int):
        drapeaux = Qgis.LabelLinePlacementFlags(drapeaux)
    s.lineSettings().setPlacementFlags(drapeaux)
    s.dist, s.distUnits = ECART, MM
    p = s.dataDefinedProperties(); p.setProperty(DISTANCE, QgsProperty.fromExpression(distance_lignes()))
    s.setDataDefinedProperties(p)                              # écart compté depuis le bord du symbole, pas depuis l'axe
    s.repeatDistance, s.repeatDistanceUnit = 100, MM
    return s

def surfaces():
    s = _base(8, 1.0, italique=True)
    s.placement = Qgis.LabelPlacement.Horizontal
    drapeaux = Qgis.LabelPolygonPlacementFlag.AllowPlacementInsideOfPolygon | Qgis.LabelPolygonPlacementFlag.AllowPlacementOutsideOfPolygon
    if isinstance(drapeaux, int):                              # PyQt5 (QGIS 3) : l'union des drapeaux donne un entier
        drapeaux = Qgis.LabelPolygonPlacementFlags(drapeaux)
    s.setPolygonPlacementFlags(drapeaux)                       # hors de la surface seulement si elle n'y tient pas
    s.dist, s.distUnits = 1.0, MM
    s.autoWrapLength, s.useMaxLineLengthForAutoWrap = CESURE, True
    r = QgsSimpleLineCallout(); r.setEnabled(True)            # trait de rappel : relie à sa surface une étiquette placée
    r.setLineSymbol(QgsLineSymbol.createSimple({"color": "26,26,26,255", "width": "0.2", "width_unit": "MM"}))
    r.setMinimumLength(3); r.setMinimumLengthUnit(MM)          # dehors ; aucun trait sous 3 mm, donc pas pour une étiquette
    r.setAnchorPoint(QgsCallout.AnchorPoint.PointOnSurface)    # placée dans la surface
    s.setCallout(r)
    return s

def obstacle():
    s = points(); s.drawLabels = False; s.obstacleSettings().setIsObstacle(True)
    return s

def _reproductible(texte):
    """Attributs de chaque élément triés : Qt les écrit dans un ordre qui change d'une exécution à l'autre, ce qui
    rendrait les fichiers non reproductibles."""
    doctype = texte.split("\n", 1)[0] if texte.startswith("<!DOCTYPE") else None
    racine = ET.fromstring(texte.split("\n", 1)[1] if doctype else texte)
    _normaliser(racine)
    corps = ET.tostring(racine, encoding="unicode")
    return (doctype + "\n" if doctype else "") + corps + "\n"

def _normaliser(racine):
    """Attributs triés ; les fragments XML rangés comme texte dans une valeur (symbole de la ligne de rappel) sont
    normalisés de même, sans l'identifiant aléatoire de leurs couches de symbole (QGIS en crée un au chargement)."""
    for el in racine.iter():
        if el.tag == "layer" and re.fullmatch(r"\{[0-9a-f-]{36}\}", el.attrib.get("id", "")):
            del el.attrib["id"]
        for cle, valeur in el.attrib.items():
            if valeur.startswith("<") and valeur.endswith(">"):
                fragment = ET.fromstring(valeur); _normaliser(fragment)
                el.attrib[cle] = ET.tostring(fragment, encoding="unicode")
        attributs = sorted(el.attrib.items()); el.attrib.clear(); el.attrib.update(attributs)

def ecrire_qml(nom, geometrie, reglages, dossier=COLLECTION / "style"):
    c = QgsVectorLayer(f"{geometrie}?crs=EPSG:4326&field=nom:string", nom, "memory")
    c.setLabeling(QgsVectorLayerSimpleLabeling(reglages)); c.setLabelsEnabled(True)
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t) / "s.qml"
        msg, ok = c.saveNamedStyle(str(tmp), categories=QgsMapLayer.StyleCategory.Labeling)
        assert ok, msg
        texte = _reproductible(tmp.read_text(encoding="utf-8"))
    with open(dossier / f"{nom}.qml", "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)

NOMS_BIBLIOTHEQUE = {"points": "Icônes AO, étiquettes des icônes", "lignes": "Icônes AO, étiquettes des lignes",
                     "surfaces": "Icônes AO, étiquettes des surfaces"}

def ecrire_bibliotheque(chemin=COLLECTION / "symbol" / "icones_ao_etiquettes.xml"):
    st = QgsStyle(); st.createMemoryDatabase()
    for cle, fonction in (("points", points), ("lignes", lignes), ("surfaces", surfaces)):
        assert st.addLabelSettings(NOMS_BIBLIOTHEQUE[cle], fonction(), True)
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t) / "b.xml"
        assert st.exportXml(str(tmp))
        texte = _reproductible(tmp.read_text(encoding="utf-8"))
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)
    return len(st.labelSettingsNames())

if __name__ == "__main__":
    app = QgsApplication([], False); app.initQgis()
    for nom, geometrie, fonction in (("icones_ao_etiquettes_points", "Point", points),
                                     ("icones_ao_etiquettes_lignes", "LineString", lignes),
                                     ("icones_ao_etiquettes_surfaces", "Polygon", surfaces),
                                     ("icones_ao_etiquettes_obstacle", "Point", obstacle)):
        ecrire_qml(nom, geometrie, fonction())
    n = ecrire_bibliotheque()
    print(f"4 styles d'étiquettes dans {(COLLECTION / 'style').relative_to(RACINE).as_posix()}/ ; {n} réglages d'étiquettes "
          f"dans {(COLLECTION / 'symbol' / 'icones_ao_etiquettes.xml').relative_to(RACINE).as_posix()} (QGIS {Qgis.version()})", flush=True)
    app.exitQgis()
