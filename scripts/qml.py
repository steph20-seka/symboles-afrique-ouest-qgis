"""Styles QGIS catégorisés (QML) générés depuis la nomenclature.

Écrit deux styles, une catégorie par objet dessiné, sur le champ code_icone (identifiant de la nomenclature,
ex. SAN-01) :
  qgis/collections/icones_ao/style/icones_ao_avec-fond.qml    SVG paramétrables avec fond
  qgis/collections/icones_ao/style/icones_ao_monochrome.qml   SVG monochromes
Les SVG sont ceux de « python scripts/gen.py --qgis », intégrés au QML (base64) : le style ne dépend d'aucun
chemin de recherche SVG de QGIS. Une catégorie « autres valeurs » signale les codes inconnus ou vides. Format calqué sur un QML exporté par QGIS 3.44 (balises <Option>), limité à la symbologie.

Usage : python scripts/qml.py [--priorite N]
Par défaut, toutes les icônes dessinées sont incluses, quelle que soit leur priorité.
Dépendance : openpyxl >= 3.1 (Python >= 3.9), via gen.py. Décisions QGIS dans docs/decisions.md.
"""
import argparse, base64, os
import xml.etree.ElementTree as ET
from gen import RACINE, NOMENCLATURE, NOIR, lire_nomenclature, code_nomenclature, libelle, couleur, fichier_svg
import lecture_xlsx

COLLECTION = RACINE / "qgis" / "collections" / "icones_ao"
VERSION_QGIS = "3.44.0"
TAILLE, TAILLE_RISQUE = 6, 7      # mm ; le triangle de risque est plus grand pour garder le pictogramme lisible
# Monochrome : sans fond, le pictogramme (zone 5,5 à 18,5 sur 24) ne mesure que 3,25 mm dans un marqueur de 6 mm, contre
# 4,75 mm pour le fond coloré (2,5 à 21,5 sur 24). Marqueur agrandi de 4,75 / 3,25 (x1,46) : même emprise visible
TAILLE_MONO = round(TAILLE * 4.75 / 3.25, 2)   # 8,77 mm
JAUNE_RISQUE = "#F9A800"
# Seuil des règles d'échelle (motifs des trames ; icônes et étiquettes secondaires) : 1:50 000, avec une tolérance de
# 1 % (seuil effectif 1:50 500). L'échelle d'un rendu n'est presque jamais exactement ronde : l'arrondi de la taille de
# l'image en pixels donnait 1:50 037 ou 1:49 978 pour un « 1:50 000 » (banc E3/E4), et la règle basculait d'un cas à
# l'autre
SEUIL_DETAIL = 50000
TOLERANCE_ECHELLE = 0.01
SEUIL_EFFECTIF = round(SEUIL_DETAIL * (1 + TOLERANCE_ECHELLE))    # 50 500
# Au-delà du seuil (E4, banc E3/E4) : icônes de niveau 1 (colonne « Niveau d'échelle » de la nomenclature) réduites à
# 4,25 mm, soit 16 px à 96 dpi (4,96 mm pour les risques, 6,21 mm en monochrome) ; niveaux 2 et 3 masqués ensemble (le
# niveau 3 est une réserve). Champ facultatif « niveau » d'une entité : remplace le niveau de son code
REDUCTION = 4.25 / TAILLE
# Icônes de niveau 1 gardées à leur taille au-delà du seuil : illisibles à 16 px (poste frontière ; péage lu comme un
# pion ; débarcadère lu comme un peigne, banc E3/E4)
TAILLE_GARDEE = ("ADM-06", "TRA-04", "TRA-10")
# Fichier SVG d'une icône, relatif au dossier svg/ de la collection ; son contenu est intégré au QML (base64), comme
# dans la bibliothèque de symboles. Un chemin demanderait d'ajouter ce dossier aux chemins SVG de QGIS : Resource
# Sharing ne le fait pas (il ajoute la racine des collections installées) et ne réécrit pas les balises <Option> des
# QML récents ; un chemin « ../svg/… » relatif au QML n'est pas résolu par QGIS 3.44
CHEMIN_SVG = "{version}/{fichier}"

def integre(contenu):
    """SVG intégré au symbole (base64), sous la forme acceptée par QGIS pour le nom d'un SvgMarker ou d'un motif."""
    return "base64:" + base64.b64encode(contenu.encode("utf-8")).decode("ascii")

def rgba(hexa):
    """#RRGGBB -> « r,g,b,255 », format de couleur lu par QGIS 3 et 4."""
    h = hexa.lstrip("#")
    return ",".join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4)) + ",255"

def options(parent, valeurs):
    """Ajoute un bloc <Option type="Map"> avec une option QString par entrée."""
    carte = ET.SubElement(parent, "Option", type="Map")
    for nom, valeur in valeurs.items():
        ET.SubElement(carte, "Option", value=str(valeur), name=nom, type="QString")
    return carte

def proprietes(couche, expressions):
    """Propriétés définies par des expressions sur une couche de symbole (ex. {"size": "...", "enabled": "..."})."""
    carte = ET.SubElement(ET.SubElement(couche, "data_defined_properties"), "Option", type="Map")
    ET.SubElement(carte, "Option", value="", name="name", type="QString")
    props = ET.SubElement(carte, "Option", name="properties", type="Map")
    for nom, expression in expressions.items():
        p = ET.SubElement(props, "Option", name=nom, type="Map")
        ET.SubElement(p, "Option", value="true", name="active", type="bool")
        ET.SubElement(p, "Option", value=expression, name="expression", type="QString")
        ET.SubElement(p, "Option", value="3", name="type", type="int")
    ET.SubElement(carte, "Option", value="collection", name="type", type="QString")

def regles_echelle(taille, niveau, garder_taille=False):
    """Expressions de la couche SVG d'une catégorie : taille réduite et masquage au-delà de 1:SEUIL_DETAIL (tolérance
    comprise), selon le niveau du code ou le champ facultatif « niveau » de l'entité."""
    regles = {"enabled": f"@map_scale <= {SEUIL_EFFECTIF} OR coalesce(attribute(@feature, 'niveau'), {niveau}) <= 1"}
    if not garder_taille:
        regles["size"] = f"CASE WHEN @map_scale > {SEUIL_EFFECTIF} THEN {round(taille * REDUCTION, 2)} ELSE {taille} END"
    return regles

def niveaux_nomenclature(chemin=NOMENCLATURE):
    """Niveaux d'échelle par identifiant, lus par lecture_xlsx (le lecteur que scripts/etiquettes.py utilise avec le
    Python de QGIS) et comparés, code par code, à la lecture par openpyxl : la génération s'arrête au moindre écart."""
    from openpyxl import load_workbook
    ws = load_workbook(chemin, read_only=True, data_only=True)["Nomenclature"]
    rangees = list(ws.iter_rows(values_only=True)); i, j = rangees[0].index("ID"), rangees[0].index("Niveau d'échelle")
    par_openpyxl = {r[i]: int(r[j]) for r in rangees[1:] if r[i] and r[j] is not None}
    lus = lecture_xlsx.niveaux(chemin)
    ecarts = sorted(k for k in set(lus) | set(par_openpyxl) if lus.get(k) != par_openpyxl.get(k))
    if ecarts:
        raise SystemExit(f"Niveaux d'échelle : lecture_xlsx et openpyxl diffèrent pour {ecarts}")
    return lus

def symbole(symboles, nom, classe, valeurs):
    """Symbole ponctuel à une seule couche (classe SvgMarker ou SimpleMarker), renvoyé pour compléments."""
    s = ET.SubElement(symboles, "symbol", alpha="1", name=nom, type="marker", clip_to_extent="1",
                      force_rhr="0", is_animated="0", frame_rate="10")
    couche = ET.SubElement(s, "layer", {"enabled": "1", "pass": "0", "locked": "0", "class": classe})
    options(couche, valeurs)
    return s

def svg_marker(chemin, couleur, taille):
    return {"angle": "0", "color": rgba(couleur), "fixedAspectRatio": "0", "horizontal_anchor_point": "1",
            "name": chemin, "offset": "0,0", "offset_unit": "MM", "outline_color": rgba("#FFFFFF"),
            "outline_width": "0", "outline_width_unit": "MM", "scale_method": "diameter",
            "size": taille, "size_unit": "MM", "vertical_anchor_point": "1"}

# Symbole de repli : petit rond gris, pour repérer les codes absents de la nomenclature
REPLI = {"angle": "0", "color": rgba("#9E9E9E"), "horizontal_anchor_point": "1", "joinstyle": "round",
         "name": "circle", "offset": "0,0", "offset_unit": "MM", "outline_color": rgba("#FFFFFF"),
         "outline_style": "solid", "outline_width": "0.3", "outline_width_unit": "MM", "scale_method": "diameter",
         "size": "3", "size_unit": "MM", "vertical_anchor_point": "1"}

def identifiants(chemin=NOMENCLATURE):
    """Code sans tiret (noms de fichiers) -> identifiant de la nomenclature (ex. SAN01 -> SAN-01)."""
    from openpyxl import load_workbook
    ws = load_workbook(chemin, read_only=True)["Nomenclature"]
    tete = [c.value for c in next(ws.iter_rows(max_row=1))]
    i = tete.index("ID")
    return {r[i].replace("-", ""): r[i] for r in ws.iter_rows(min_row=2, values_only=True) if r[i]}

def identifiant(code, ids):
    """Valeur de code_icone : identifiant de la nomenclature (SAN-01), suffixé pour les statuts variables (EDU-03-F)."""
    base, v = code_nomenclature(code)
    return ids[base] + (f"-{v}" if v else "")

def qml(icones, version, ids):
    """Construit l'arbre XML du style catégorisé pour la version « avec-fond » ou « monochrome »."""
    racine = ET.Element("qgis", version=VERSION_QGIS, styleCategories="Symbology")
    rendu = ET.SubElement(racine, "renderer-v2", type="categorizedSymbol", attr="code_icone", symbollevels="0",
                          enableorderby="0", forceraster="0", referencescale="-1")
    categories = ET.SubElement(rendu, "categories")
    symboles = ET.SubElement(rendu, "symbols")
    niveaux = niveaux_nomenclature()
    for n, (code, objet, nom, statut, bloc) in enumerate(icones):
        ET.SubElement(categories, "category", render="true", symbol=str(n), value=identifiant(code, ids), label=libelle(objet, code),
                      type="string")
        if version == "avec-fond":
            couleur_fond = JAUNE_RISQUE if statut == "risque" else couleur(code)
            taille = TAILLE_RISQUE if statut == "risque" else TAILLE
        else:
            # Monochrome : le pictogramme de risque n'est pas réduit dans un triangle, même taille pour tous
            couleur_fond, taille = NOIR, TAILLE_MONO
        fichier = COLLECTION / "svg" / CHEMIN_SVG.format(version=version, fichier=fichier_svg(code))
        s = symbole(symboles, str(n), "SvgMarker", svg_marker(integre(fichier.read_text(encoding="utf-8")), couleur_fond, taille))
        ident = ids[code_nomenclature(code)[0]]
        assert ident in niveaux, f"{ident} : pas de niveau d'échelle dans la nomenclature"
        proprietes(s.find("layer"), regles_echelle(taille, niveaux[ident], ident in TAILLE_GARDEE))
    n = len(icones)
    # « Toutes les autres valeurs » : valeur NULL, comme la catégorie créée par l'interface de QGIS
    # (une valeur vide suffit au rendu mais n'est pas reconnue par la légende ni le comptage des entités)
    ET.SubElement(categories, "category", render="true", symbol=str(n), value="NULL",
                  label="Code inconnu ou vide", type="NULL")
    s = symbole(symboles, str(n), "SimpleMarker", REPLI)
    proprietes(s.find("layer"), regles_echelle(float(REPLI["size"]), 1))   # erreur de données : visible, comme le niveau 1
    ET.SubElement(rendu, "rotation"); ET.SubElement(rendu, "sizescale")
    ET.SubElement(racine, "layerGeometryType").text = "0"
    ET.indent(racine, space="  ")
    return racine

def generer(icones, dossier=COLLECTION / "style"):
    os.makedirs(dossier, exist_ok=True)
    ids = identifiants()
    for version in ("avec-fond", "monochrome"):
        corps = ET.tostring(qml(icones, version, ids), encoding="unicode")
        with open(dossier / f"icones_ao_{version}.qml", "w", encoding="utf-8", newline="\n") as f:
            f.write("<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>\n" + corps + "\n")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Génère les styles QML catégorisés depuis la nomenclature")
    ap.add_argument("--priorite", type=int, help="défaut : toutes les icônes dessinées")
    a = ap.parse_args()
    ic = lire_nomenclature(NOMENCLATURE, a.priorite)
    generer(ic)
    print(f"2 styles de {len(ic)} catégories (+ repli) écrits dans "
          f"{(COLLECTION / 'style').relative_to(RACINE).as_posix()}/")
