"""Module de lignes et trames : objets linéaires et surfaciques de la nomenclature (plan : docs/plan_lignes_trames.md).

Écrit, à partir de la nomenclature et des définitions MOTIFS, LIGNES et TRAMES ci-dessous :
  qgis/collections/icones_ao/svg/motifs/*.svg                        motifs SVG paramétrables (param(fill)), aussi
                                                                     intégrés aux QML (base64), sans chemin
  qgis/collections/icones_ao/style/icones_ao_lignes_couleur.qml       lignes, en couleur
  qgis/collections/icones_ao/style/icones_ao_lignes_monochrome.qml    lignes, en noir
  qgis/collections/icones_ao/style/icones_ao_surfaces_couleur.qml     surfaces, en couleur
  qgis/collections/icones_ao/style/icones_ao_surfaces_monochrome.qml  surfaces, en noir (sans aplat)
  qgis/essai_lignes_trames.gpkg                                      couche d'essai (lignes et surfaces autour de Bouaké)
Styles catégorisés sur code_icone (identifiant de la nomenclature, ex. TRA-05) : un objet par catégorie, qui se coche
ou se décoche comme une icône, plus une catégorie de repli NULL. Tailles en millimètres. Les marqueurs et les motifs
ne s'affichent qu'à 1:SEUIL_DETAIL et plus grand (couche de symbole activée selon @map_scale, avec la tolérance de 1 %
de qml.py : seuil effectif 1:SEUIL_EFFECTIF) ; au-delà, teinte et contour seuls. La couleur suit la colonne
« Domaine (couleur) » de la nomenclature. Format calqué sur un QML exporté par QGIS 3.44.
Dents du barrage et de l'érosion côtière : à droite du sens de saisie. Champ optionnel cote_inverse (entier) : 1 les
place à gauche ; absent ou vide, elles restent à droite.

Usage : python scripts/lignes_trames.py
Dépendance : openpyxl >= 3.1 (Python >= 3.9), via gen.py.
"""
import math, sqlite3, struct
import xml.etree.ElementTree as ET
from pathlib import Path
from gen import RACINE, NOMENCLATURE, NOIR, QGIS_SVG, DOMAINES, svg, param, couleur, verifier_cles_uniques
from qml import COLLECTION, VERSION_QGIS, SEUIL_EFFECTIF, rgba, integre

# Mangrove : largeur de l'entité sur la carte (largeur_papier, mm) qui décide du motif : aplat et contour seuls en dessous
# de LARGEUR_MIN_MANGROVE ; petits palétuviers jusqu'à SEUIL_MANGROVE ; palétuviers de 3,1 mm au-delà (banc E2)
LARGEUR_MIN_MANGROVE = 5
SEUIL_MANGROVE = 10
# Au-delà de 1:SEUIL_DETAIL (banc E3, 2026-10-05), motif gardé pour la plantation à partir de cette largeur sur la carte :
# deux rangées d'arbres entiers dans toutes les orientations (bandes tournées de 0 à 90° ; 8 mm suffisent seulement pour
# une bande alignée sur la grille, 1,3 rangée à 45° jusqu'à 10 mm)
LARGEUR_PLANTATION = 11
INTERVALLE_DENTS_EROSION = 6.0     # dents de l'érosion côtière au-delà de 1:SEUIL_DETAIL (3,2 mm en deçà)
MOTIFS_DOSSIER = QGIS_SVG / "motifs"
SORTIE_ESSAI = RACINE / "qgis" / "essai_lignes_trames.gpkg"
OPACITE_TEINTE = 0.18                # aplats légers des surfaces
TYPES = {"ligne": "Symbole linéaire", "surface": "Trame surfacique"}
CHAMP_COTE = "cote_inverse"          # champ optionnel : 1 = dents à gauche du sens de saisie
# Exception de charte pour les surfaces liées à l'eau (docs/charte.md) : mare et zone inondable dans le bleu de l'hydrologie,
# quel que soit leur domaine dans la nomenclature
BLEU_HYDRO = DOMAINES["Eau potable"]

def _arceau(depart, controle, arrivee, epaisseur):
    """Tracé SVG d'une bande d'épaisseur constante le long d'une courbe de Bézier quadratique (racine en arceau)."""
    pts = []
    for i in range(13):
        t = i / 12
        x = (1 - t) ** 2 * depart[0] + 2 * (1 - t) * t * controle[0] + t * t * arrivee[0]
        y = (1 - t) ** 2 * depart[1] + 2 * (1 - t) * t * controle[1] + t * t * arrivee[1]
        dx = 2 * (1 - t) * (controle[0] - depart[0]) + 2 * t * (arrivee[0] - controle[0])
        dy = 2 * (1 - t) * (controle[1] - depart[1]) + 2 * t * (arrivee[1] - controle[1])
        n = math.hypot(dx, dy) or 1
        pts.append((x, y, -dy / n * epaisseur / 2, dx / n * epaisseur / 2))
    return "M" + " L".join([f"{x + a:.2f} {y + b:.2f}" for x, y, a, b in pts]
                           + [f"{x - a:.2f} {y - b:.2f}" for x, y, a, b in reversed(pts)]) + " Z"

def _vague(x0, x1, y, amplitude=0.7, periode=4.5, epaisseur=1.3):
    """Tracé SVG d'un trait d'eau ondulé (bande d'épaisseur constante le long d'une sinusoïde)."""
    xs = [x0 + (x1 - x0) * i / 40 for i in range(41)]
    ys = [y + amplitude * math.sin(2 * math.pi * (x - x0) / periode) for x in xs]
    return ("M" + " L".join([f"{x:.2f} {v - epaisseur / 2:.2f}" for x, v in zip(xs, ys)]
                            + [f"{x:.2f} {v + epaisseur / 2:.2f}" for x, v in reversed(list(zip(xs, ys)))]) + " Z")

# Motifs : corps SVG 24 x 24, {k} pour la couleur (param(fill) dans QGIS)
MOTIFS = {
    # Bac : coque et cabine vues de côté, liseré blanc fixe (comme les icônes) pour se détacher des tirets ; le
    # marqueur suit le sens de la ligne
    "bac": ('<path d="M2.5 13 H21.5 L18 18.5 H6 Z M8 7.5 H15.5 V13 H8 Z" fill="#FFFFFF" stroke="#FFFFFF" '
            'stroke-width="3" stroke-linejoin="round"/>'
            '<path d="M2.5 13 H21.5 L18 18.5 H6 Z" fill="{k}"/><rect x="8" y="7.5" width="7.5" height="5" fill="{k}"/>'),
    # Arbre de plantation : couronne en trois lobes sur un tronc court et large ; une couronne ronde sur un tronc fin
    # se lisait comme une sucette ou une épingle. À distinguer du palétuvier (ENV-06, racines en arceaux). Dessiné à
    # 70 % de son cadre : avec la règle « motif entièrement dans le polygone », le vide autour de l'arbre sert de marge
    # intérieure le long du contour
    "arbre": ('<g transform="translate(12 12) scale(0.7) translate(-12 -12)">'
              '<circle cx="7.6" cy="11.2" r="5" fill="{k}"/><circle cx="16.4" cy="11.2" r="5" fill="{k}"/>'
              '<circle cx="12" cy="7" r="5.4" fill="{k}"/><rect x="9.8" y="13" width="4.4" height="9" rx="0.6" fill="{k}"/></g>'),
    # Palétuvier de la mangrove : couronne irrégulière large et basse, tronc court, quatre racines-échasses courtes et
    # écartées partant du tronc à mi-hauteur jusqu'au sol, trait d'eau ondulé au pied ; distinct de l'arbre de la
    # plantation (couronne en trois lobes, tronc jusqu'au sol). Écartés : couronne ovale sur deux arceaux (tabouret,
    # petit bonhomme), petite tête sur longues racines (trépied, araignée, méduse). Dessiné à 70 % de son cadre
    "paletuvier": ('<g transform="translate(12 12) scale(0.7) translate(-12 -12)"><path d="'
                   "M2.5 8.5 Q1.5 5 5 4.5 Q6.5 1.5 10 2.5 Q12.5 0.8 15 2.6 Q19 1.8 19.6 5 Q23 6.4 21.2 9.2 "
                   "Q19.5 11.6 15.5 10.6 Q12 12.2 8.5 10.8 Q4 11.8 2.5 8.5 Z M11 10.5 H13 V14.8 H11 Z "
                   + " ".join(_arceau(*r_, 1.7) for r_ in (((11.4, 13.8), (6.2, 13.8), (4, 19.6)),
                                                          ((11.8, 14.2), (9.4, 15.4), (8.6, 19.6)),
                                                          ((12.2, 14.2), (14.6, 15.4), (15.4, 19.6)),
                                                          ((12.6, 13.8), (17.8, 13.8), (20, 19.6))))
                   + " " + _vague(2.5, 21.5, 21.8) + '" fill="{k}"/></g>'),
    # Stèle du cimetière : pierre dressée à sommet arrondi sur un socle, sans croix (neutre entre les religions) et sans
    # point de repère (distincte de la borne de face de FON-05, à sommet plat marqué d'un point), à 70 % de son cadre
    "stele": ('<g transform="translate(12 12) scale(0.7) translate(-12 -12)">'
              '<path d="M7.5 19.5 V9 Q7.5 3.5 12 3.5 Q16.5 3.5 16.5 9 V19.5 Z M4.5 19.5 H19.5 V22.5 H4.5 Z" fill="{k}"/></g>'),
    # Débris de la décharge : trois fragments irréguliers, à 70 % de leur cadre
    "debris": ('<g transform="translate(12 12) scale(0.7) translate(-12 -12)">'
               '<path d="M2.5 19 L8 10.5 L11.5 20 Z M12.5 8.5 L19.5 6 L21 12 L14 13.5 Z M13.5 17.5 L21.5 15.5 L19.5 21.5 Z" '
               'fill="{k}"/></g>'),
    # Losange évidé du quartier précaire : forme de l'informel dans la charte, sans rouge ni hachures d'alerte
    "losange": '<path d="M12 3 L21 12 L12 21 L3 12 Z M12 7.6 L16.4 12 L12 16.4 L7.6 12 Z" fill-rule="evenodd" fill="{k}"/>',
    # Touffe de riz du bas-fond : cinq brins en éventail ouvert (trois brins en V se lisaient comme une flèche vers le
    # bas). Diguettes en hachures continues à part : des cases accolées faisaient apparaître une couture (trait plus
    # épais à intervalles réguliers, arrondi au pixel près des cases)
    "touffe_riz": ('<g transform="translate(12 12) scale(0.85) translate(-12 -12)">'
                   '<path d="M10.8 22 Q4 17 1.5 9 L3.7 8.2 Q6.6 15.4 12 20 Z M13.2 22 Q20 17 22.5 9 L20.3 8.2 Q17.4 15.4 12 20 Z '
                   'M11 22 Q8 13 7 4 L9.4 3.8 Q10.4 12.4 12.4 21.2 Z M13 22 Q16 13 17 4 L14.6 3.8 Q13.6 12.4 11.6 21.2 Z '
                   'M10.9 22 L11 2 L13 2 L13.1 22 Z" fill="{k}"/></g>'),
    # Motifs de ligne : la ligne suit l'axe horizontal du motif (le marqueur tourne avec elle)
    # Flèche d'écoulement du caniveau : pointe ouverte et fine, dans le sens de saisie (plus légère que le chevron)
    "fleche_ouverte": '<path d="M7 3.5 L19 12 L7 20.5 L7 17.2 L14.6 12 L7 6.8 Z" fill="{k}"/>',
    # Dent rectangulaire du barrage, posée contre la ligne (décalée d'un côté par le symbole)
    "dent_rect": '<rect x="5" y="0" width="14" height="24" fill="{k}"/>',
    # Dent triangulaire de l'érosion côtière, base contre la ligne (haut du motif), pointe vers l'extérieur
    "dent_tri": '<path d="M1 0 L23 0 L12 24 Z" fill="{k}"/>',
    # Chevron du couloir de transhumance, pointé dans le sens de saisie de la ligne
    "chevron": '<path d="M5 3 L13 3 L21 12 L13 21 L5 21 L13 12 Z" fill="{k}"/>',
}

# --- Couches de symbole (éléments <layer> au format des QML de QGIS 3.44) ---

def _options(parent, valeurs):
    carte = ET.SubElement(parent, "Option", type="Map")
    for nom, valeur in valeurs.items():
        if isinstance(valeur, bool):
            ET.SubElement(carte, "Option", value="true" if valeur else "false", name=nom, type="bool")
        else:
            ET.SubElement(carte, "Option", value=str(valeur), name=nom, type="QString")
    return carte

DETAIL = f"@map_scale <= {SEUIL_EFFECTIF}"     # marqueurs et motifs jusqu'à 1:SEUIL_DETAIL, tolérance de 1 % comprise

def longueur_papier():
    """Expression QGIS : longueur de l'entité sur la carte, en mm, quel que soit le système de la couche. Longueur en
    Web Mercator corrigée du facteur d'échelle à la latitude de l'entité (écart négligeable sur une ligne courte)."""
    return ("with_variable('g', transform($geometry, @layer_crs, 'EPSG:4326'), "
            "length(transform(@g, 'EPSG:4326', 'EPSG:3857')) * cos(radians(y(centroid(@g))))) * 1000 / @map_scale")

def largeur_papier():
    """Expression QGIS : largeur de l'entité sur la carte, en mm. Largeur du rectangle de même aire A et de même
    périmètre P, (P - racine(P² - 16 A)) / 4, contours des trous compris ; pour une forme plus ramassée qu'un carré
    (P² < 16 A), racine(A), égale à P / 4 à la limite (continuité). Calcul en Web Mercator corrigé du facteur d'échelle
    à la latitude de l'entité, comme longueur_papier ; 0 pour une géométrie vide ou absente, jamais NULL. Limites : une
    rive dentelée (environ 15 % sur la frange de Grand-Bassam) et les mares font paraître la surface plus étroite ; pour
    une entité à plusieurs parties, la largeur vaut pour l'ensemble des parties."""
    return ("coalesce(with_variable('g', transform($geometry, @layer_crs, 'EPSG:4326'), "
            "with_variable('m', transform(@g, 'EPSG:4326', 'EPSG:3857'), "
            "with_variable('a', area(@m), with_variable('p', perimeter(@m), "
            "if(@p ^ 2 >= 16 * @a, (@p - sqrt(@p ^ 2 - 16 * @a)) / 4, sqrt(@a)) "
            "* cos(radians(y(centroid(@g)))))))) * 1000 / @map_scale, 0)")

def _couche(classe, valeurs, detail=False, expressions=None):
    """Couche de symbole ; detail=True : affichée seulement à 1:SEUIL_DETAIL et plus grand ; detail peut aussi être
    une expression QGIS complète qui décide de l'affichage. expressions : autres propriétés définies par une expression
    (ex. {"offset": "..."})."""
    couche = ET.Element("layer", {"class": classe, "enabled": "1", "pass": "0", "locked": "0"})
    _options(couche, valeurs)
    proprietes_expr = dict(expressions or {})
    if detail:
        proprietes_expr["enabled"] = DETAIL if detail is True else detail
    if proprietes_expr:
        ddp = ET.SubElement(couche, "data_defined_properties")
        carte = ET.SubElement(ddp, "Option", type="Map")
        ET.SubElement(carte, "Option", value="", name="name", type="QString")
        proprietes = ET.SubElement(carte, "Option", name="properties", type="Map")
        for nom, expression in proprietes_expr.items():
            p = ET.SubElement(proprietes, "Option", name=nom, type="Map")
            ET.SubElement(p, "Option", value="true", name="active", type="bool")
            ET.SubElement(p, "Option", value=expression, name="expression", type="QString")
            ET.SubElement(p, "Option", value="3", name="type", type="int")
        ET.SubElement(carte, "Option", value="collection", name="type", type="QString")
    return couche

def _symbole(type_, nom, couches):
    """Symbole ; pour les surfaces, règle de la main droite (force_rhr) : l'anneau extérieur est parcouru dans le sens
    horaire, donc un marqueur décalé à droite du contour tombe à l'intérieur, quel que soit le sens de saisie."""
    s = ET.Element("symbol", alpha="1", name=nom, type=type_, clip_to_extent="1",
                   force_rhr="1" if type_ == "fill" else "0", is_animated="0", frame_rate="10")
    for c in couches:
        s.append(c)
    return s

def _svg_marqueur(chemin, coul, taille, angle=0, expressions=None):
    return _couche("SvgMarker", {"angle": angle, "color": rgba(coul), "fixedAspectRatio": "0",
                                 "horizontal_anchor_point": "1", "name": chemin, "offset": "0,0", "offset_unit": "MM",
                                 "outline_color": rgba(coul), "outline_width": "0", "outline_width_unit": "MM",
                                 "scale_method": "diameter", "size": taille, "size_unit": "MM",
                                 "vertical_anchor_point": "1"}, expressions=expressions)

def ligne(coul, largeur, tirets=None, decalage=0, extremites=None, decalage_tirets=0):
    """Ligne simple (tirets « 2;1 » en mm si donnés). extremites : « flat » ou « round » (par défaut : coupées net pour
    des tirets, arrondies sinon ; arrondies pour un tireté-pointillé, où le point est un tiret de longueur nulle)."""
    cap = extremites or ("flat" if tirets else "round")
    return lambda chemin, nom: _couche("SimpleLine", {
        "capstyle": cap, "customdash": tirets or "5;2", "customdash_unit": "MM",
        "dash_pattern_offset": decalage_tirets, "dash_pattern_offset_unit": "MM",
        "joinstyle": "round", "line_color": rgba(coul), "line_style": "solid", "line_width": largeur,
        "line_width_unit": "MM", "offset": decalage, "offset_unit": "MM", "use_custom_dash": "1" if tirets else "0"})

def marqueur_ligne(motif, coul, taille, placement="CentralPoint", intervalle=10, fois_min=None, decalage=0, angle=0,
                   inversable=False, dimension_min=None, seuil_echelle=True, au_dela=False):
    """Motif SVG le long de la ligne (au point central par défaut), affiché seulement à grande échelle. fois_min : le
    motif est aussi retiré quand la ligne, sur la carte, mesure moins de fois_min fois la taille du motif.
    inversable : le champ optionnel CHAMP_COTE (1) fait passer le motif décalé de l'autre côté, retourné.
    dimension_min : pour un contour de surface, motif retiré quand la largeur de l'entité sur la carte (largeur_papier,
    indépendante de l'orientation) est inférieure à cette valeur (mm). seuil_echelle=False : avec dimension_min, motif
    gardé à toute échelle si l'entité est assez large (sans la règle d'échelle). au_dela=True : motif affiché seulement
    au-delà de 1:SEUIL_DETAIL (variante à petite échelle d'un autre motif)."""
    detail = DETAIL if fois_min is None else f"{DETAIL} AND {longueur_papier()} >= {fois_min * taille}"
    if au_dela:
        detail = f"@map_scale > {SEUIL_EFFECTIF}"
    if dimension_min is not None:
        detail = (f"{detail} AND " if seuil_echelle else "") + f"{largeur_papier()} >= {dimension_min}"
    inverse = f"attribute(@feature, '{CHAMP_COTE}') = 1"
    expr_ligne = {"offset": f"if({inverse}, {-decalage}, {decalage})"} if inversable else None
    expr_motif = {"angle": f"if({inverse}, {angle + 180}, {angle})"} if inversable else None
    def couche(chemin, nom):
        c = _couche("MarkerLine", {"interval": intervalle, "interval_unit": "MM", "offset": decalage, "offset_unit": "MM",
                                   "offset_along_line": "0", "offset_along_line_unit": "MM",
                                   "place_on_every_part": True, "placements": placement, "rotate": "1"}, detail=detail,
                    expressions=expr_ligne)
        c.append(_symbole("marker", f"{nom}@1", [_svg_marqueur(chemin(motif), coul, taille, angle, expr_motif)]))
        return c
    return couche

def teinte(coul, opacite=OPACITE_TEINTE, contour=None, largeur=0.4, style_contour="solid"):
    """Aplat léger (opacite=0 : pas d'aplat) et contour."""
    def couche(chemin, nom):
        r, g, b = (int(coul.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
        return _couche("SimpleFill", {
            "color": f"{r},{g},{b},{round(255 * opacite)}", "joinstyle": "round", "offset": "0,0", "offset_unit": "MM",
            "outline_color": rgba(contour or coul), "outline_style": style_contour, "outline_width": largeur,
            "outline_width_unit": "MM", "style": "solid" if opacite else "no"})
    return couche

def hachures(coul, angle, pas, largeur=0.25, detail=False, tirets=None, reference="feature", decalage=0, decalage_tirets=0):
    """Hachures parallèles (angle en degrés, pas et largeur en mm, tirets « 1;0.8 » si donnés) ; detail=True :
    seulement à grande échelle."""
    def couche(chemin, nom):
        c = _couche("LinePatternFill", {"angle": angle, "clip_mode": "during_render", "coordinate_reference": reference,
                                        "distance": pas, "distance_unit": "MM", "offset": decalage, "offset_unit": "MM"},
                    detail=detail)
        c.append(_symbole("line", f"{nom}@1", [ligne(coul, largeur, tirets, decalage_tirets=decalage_tirets)(chemin, nom)]))
        return c
    return couche

def bande_interieure(coul, largeur, opacite):
    """Bande semi-transparente le long du contour, à l'intérieur du polygone seulement (trait centré sur le contour,
    de largeur double, dessiné à l'intérieur)."""
    r, g, b = (int(coul.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    return lambda chemin, nom: _couche("SimpleLine", {
        "capstyle": "flat", "draw_inside_polygon": "1", "joinstyle": "miter",
        "line_color": f"{r},{g},{b},{round(255 * opacite)}", "line_style": "solid", "line_width": 2 * largeur,
        "line_width_unit": "MM", "offset": "0", "offset_unit": "MM", "use_custom_dash": "0"})

def motif_ponctuel(motif, coul, taille, pas_x, pas_y, decalage_x=0, origine=(0, 0), ecart_aleatoire=0, reference="feature",
                   actif=None, seuil_echelle=True, largeur_au_dela=None):
    """Motif SVG répété en grille (decalage_x : quinconce ; origine : décalage de toute la grille, en mm), entier dans le
    polygone, seulement à grande échelle. ecart_aleatoire : déplacement aléatoire de chaque motif (mm), pour une
    répartition irrégulière. actif : condition d'affichage supplémentaire (expression QGIS), ajoutée à la règle
    d'échelle. seuil_echelle=False : pas de règle d'échelle, actif décide seul (il porte alors une largeur minimale sur
    la carte, valable à toute échelle). largeur_au_dela : au-delà de 1:SEUIL_DETAIL, motif gardé si l'entité mesure au
    moins cette largeur sur la carte (mm) ; en deçà, règle d'échelle inchangée."""
    if largeur_au_dela is not None:
        echelle = f"CASE WHEN {DETAIL} THEN true ELSE {largeur_papier()} >= {largeur_au_dela} END"
    else:
        echelle = DETAIL if seuil_echelle else None
    detail = " AND ".join(x for x in (echelle, actif) if x) or True
    def couche(chemin, nom):
        c = _couche("PointPatternFill", {
            "angle": "0", "clip_mode": "completely_within", "coordinate_reference": reference,
            "displacement_x": decalage_x, "displacement_x_unit": "MM", "displacement_y": "0", "displacement_y_unit": "MM",
            "distance_x": pas_x, "distance_x_unit": "MM", "distance_y": pas_y, "distance_y_unit": "MM",
            "offset_x": origine[0], "offset_x_unit": "MM", "offset_y": origine[1], "offset_y_unit": "MM",
            "random_deviation_x": ecart_aleatoire, "random_deviation_x_unit": "MM",
            "random_deviation_y": ecart_aleatoire, "random_deviation_y_unit": "MM", "seed": "7"}, detail=detail)
        c.append(_symbole("marker", f"{nom}@1", [_svg_marqueur(chemin(motif), coul, taille)]))
        return c
    return couche

# --- Symboles par objet (nom exact de la colonne « Objet (FR) ») : fonction (couleur, monochrome) -> couches ---

# Lignes à motifs décalés de l'axe : constantes reprises par les symboles ci-dessous et par la demi-emprise du symbole
# (mm, du côté le plus large), que scripts/etiquettes.py lit pour écarter les étiquettes de lignes (demi-emprise + 1 mm ;
# 1 mm pour une ligne absente de la table). Emprises mesurées sur rendu, QGIS 3.44 et 4.0 (correction M1, 2026-10-05)
ECART_COULOIR, TRAIT_COULOIR = 1.4, 0.3     # couloir de transhumance : axes des deux traits à 1,4 mm de l'axe
DECALAGE_DENTS = 1.1                         # centre des dents du barrage et de l'érosion, depuis l'axe
DENT_BARRAGE, DENT_EROSION = 1.5, 1.8        # taille des dents (motif carré, la dent en occupe toute la hauteur)
DEMI_EMPRISE = {"AGR-01": ECART_COULOIR + TRAIT_COULOIR / 2,    # 1,55 mm (mesuré : 1,52 à 1,57)
                "ENE-05": DECALAGE_DENTS + DENT_BARRAGE / 2,    # 1,85 mm (mesuré : 1,82)
                "ENV-04": DECALAGE_DENTS + DENT_EROSION / 2,    # 2,0 mm (mesuré : 1,95)
                "TRA-05": 1.35}                                  # petit bac au point central, mesuré (dessin irrégulier)

LIGNES = {
    # Bac / traversée : tirets, petit bac au point central, retiré si la ligne mesure sur la carte moins de trois fois
    # sa longueur (tirets seuls)
    "Bac / traversée": lambda c, mono: [ligne(c, 0.5, "2;1.2"), marqueur_ligne("bac", c, 5, fois_min=3)],
    # Caniveau de drainage (domaine assainissement, marron) : trait plein fin et petites flèches d'écoulement ouvertes,
    # dans le sens de saisie. Écartés : barbules perpendiculaires (voie ferrée), barbules obliques (illisibles à
    # 96 dpi), tireté-pointillé (limite administrative), double trait (route, AGR-01 en monochrome)
    "Caniveau de drainage": lambda c, mono: [ligne(c, 0.4), marqueur_ligne("fleche_ouverte", c, 1.6, "Interval", 5)],
    # Barrage : trait épais, dents rectangulaires de 1,5 mm tous les 3 mm, à droite du sens de saisie (côté aval) ou à
    # gauche si cote_inverse = 1
    "Barrage": lambda c, mono: [ligne(c, 1.0), marqueur_ligne("dent_rect", c, DENT_BARRAGE, "Interval", 3.0,
                                                              decalage=DECALAGE_DENTS, inversable=True)],
    # Couloir de transhumance : double trait (axes à 2,8 mm l'un de l'autre) et chevrons de 2,2 mm tous les 9 mm,
    # dans le sens de saisie ; à 2,5 mm, les bords lissés des chevrons touchaient les traits à 96 dpi
    "Couloir de transhumance": lambda c, mono: [ligne(c, TRAIT_COULOIR, decalage=ECART_COULOIR),
                                                ligne(c, TRAIT_COULOIR, decalage=-ECART_COULOIR),
                                                marqueur_ligne("chevron", c, 2.2, "Interval", 9)],
    # Érosion côtière : trait et dents triangulaires de 1,8 mm tous les 3,2 mm, à droite du sens de saisie (côté
    # terre) ou à gauche si cote_inverse = 1
    # Au-delà de 1:SEUIL_DETAIL, dents gardées mais espacées tous les 6 mm, pour que le trait ne se lise pas comme le
    # trait de côte (banc E3)
    "Érosion côtière": lambda c, mono: [ligne(c, 0.6), marqueur_ligne("dent_tri", c, DENT_EROSION, "Interval", 3.2,
                                                                     decalage=DECALAGE_DENTS, inversable=True),
                                        marqueur_ligne("dent_tri", c, DENT_EROSION, "Interval", INTERVALLE_DENTS_EROSION,
                                                       decalage=DECALAGE_DENTS, inversable=True, au_dela=True)],
}
TRAMES = {
    # Plantation : aplat léger, contour, petits arbres alignés en grille régulière ; motif de 3,1 mm dont l'arbre
    # occupe 70 % (environ 2,2 mm), soit une marge d'au moins 0,45 mm entre les arbres et le contour
    # Au-delà de 1:SEUIL_DETAIL, arbres gardés si la plantation mesure au moins LARGEUR_PLANTATION sur la carte (banc E3)
    "Plantation": lambda c, mono: [teinte(c, 0 if mono else OPACITE_TEINTE, largeur=0.35),
                                   motif_ponctuel("arbre", c, 3.1, 3.2, 3.2, largeur_au_dela=LARGEUR_PLANTATION)],
    # Mare / retenue d'eau : aplat bleu de l'hydrologie et contour plein (exception de charte pour l'eau) ; en
    # monochrome, aplat gris léger, pour ne pas réduire la mare à un contour vide
    "Mare / retenue d'eau": lambda c, mono: [teinte(NOIR if mono else BLEU_HYDRO, 0.15 if mono else 0.35, largeur=0.35)],
    # Zone inondable : hachures horizontales bleues sur fond transparent, contour en tirets (exception de charte pour
    # l'eau) ; hachures conservées à toutes les échelles, car elles portent le sens comme un aplat
    "Zone inondable": lambda c, mono: [teinte(NOIR if mono else BLEU_HYDRO, 0, largeur=0.35, style_contour="dash"),
                                       hachures(NOIR if mono else BLEU_HYDRO, 0, 1.2, 0.25)],
    # Bas-fond aménagé (riziculture) : aplat léger, diguettes en grille continue de 3,2 mm et touffe de riz au centre de
    # chaque case, seulement à grande échelle. Grille et touffes alignées sur la fenêtre de la carte (seule façon de
    # caler l'une sur l'autre) : la trame peut sembler glisser quand on déplace la carte, sans effet sur une carte exportée
    "Bas-fond aménagé": lambda c, mono: [teinte(c, 0 if mono else OPACITE_TEINTE, largeur=0.35),
                                         hachures(c, 0, 3.2, 0.18, detail=True, reference="viewport"),
                                         hachures(c, 90, 3.2, 0.18, detail=True, reference="viewport"),
                                         motif_ponctuel("touffe_riz", c, 2.0, 3.2, 3.2, origine=(1.6, 1.6), reference="viewport")],
    # Mangrove : aplat léger et palétuviers sur racines en arceaux, en quinconce, entiers dans la surface. Taille selon la
    # largeur de l'entité sur la carte (largeur_papier) : palétuvier de 3,1 mm à partir de SEUIL_MANGROVE (10 mm) ;
    # palétuvier de 2,0 mm, plus serré, de LARGEUR_MIN_MANGROVE (5 mm) à 10 mm, où celui de 3,1 mm laissait des trous de
    # plus de 8 mm dans les bandes sinueuses ; en dessous de 5 mm, aplat et contour seuls (banc E2, docs/decisions.md).
    # Règle de largeur valable à toute échelle, sans le seuil de 1:SEUIL_DETAIL (banc E3)
    "Mangrove": lambda c, mono: [teinte(c, 0 if mono else OPACITE_TEINTE, largeur=0.35),
                                 motif_ponctuel("paletuvier", c, 3.1, 3.6, 3.2, decalage_x=1.8, seuil_echelle=False,
                                                actif=f"{largeur_papier()} >= {SEUIL_MANGROVE}"),
                                 motif_ponctuel("paletuvier", c, 2.0, 2.4, 2.0, decalage_x=1.2, seuil_echelle=False,
                                                actif=f"{largeur_papier()} >= {LARGEUR_MIN_MANGROVE} AND "
                                                      f"{largeur_papier()} < {SEUIL_MANGROVE}")],
    # Cimetière : aplat léger, contour, petites stèles à sommet arrondi en quinconce, sans croix
    "Cimetière": lambda c, mono: [teinte(c, 0 if mono else 0.15, largeur=0.35),
                                  motif_ponctuel("stele", c, 2.6, 3.4, 3.2, decalage_x=1.7)],
    # Décharge : aplat, contour, débris de 3,6 mm dispersés irrégulièrement (un tous les 5 mm environ) ; en monochrome,
    # aplat gris léger, comme pour la mare (sans lui, le polygone se lisait presque comme un contour vide)
    "Décharge": lambda c, mono: [teinte(c, 0.15 if mono else OPACITE_TEINTE, largeur=0.35),
                                 motif_ponctuel("debris", c, 3.6, 5.0, 4.6, decalage_x=2.5, ecart_aleatoire=1.0)],
    # Carrière : aplat léger, contour et dents triangulaires à l'intérieur, pointe vers l'intérieur (convention
    # topographique des excavations ; motif retourné, car le long d'un contour sa pointe regardait le bord), dents
    # seulement sur une entité d'au moins 6 mm de large sur la carte, à toute échelle (banc E3) : une dent remplissait le
    # petit polygone ; largeur du rectangle équivalent, qui ne dépend pas de l'orientation, contrairement au cadre de
    # l'entité
    "Carrière": lambda c, mono: [teinte(c, 0 if mono else 0.12, largeur=0.4),
                                 marqueur_ligne("dent_tri", c, 1.4, "Interval", 2.6, decalage=0.85, angle=180,
                                                dimension_min=6, seuil_echelle=False)],
    # Quartier précaire : teinte grise légère, contour plein, petits losanges évidés en quinconce (forme de l'informel),
    # sans rouge ni hachures d'alerte
    "Quartier précaire": lambda c, mono: [teinte(c, 0.12, largeur=0.35),
                                          motif_ponctuel("losange", c, 1.8, 3.2, 3.0, decalage_x=1.6)],
    # Lotissement non viabilisé : sans aplat, contour en tirets, grille de parcelles carrées de 4 mm en tirets de
    # 0,3 mm (1,4 ; 0,6), calés pour que chaque croisement tombe au milieu d'un tiret (seulement à grande échelle) ; ni
    # teinte ni losanges (FON-03), ni touffes ni vert (AGR-06). Écartés : tirets de 0,2 mm (trop pâles à 96 dpi),
    # tirets non calés (coins en « L »), parcelles rectangulaires de 3 x 6 mm (lignes lues comme un tireté-pointillé)
    "Lotissement non viabilisé": lambda c, mono: [teinte(c, 0, largeur=0.35, style_contour="dash"),
                                                  hachures(c, 0, 4.0, 0.3, detail=True, tirets="1.4;0.6", decalage_tirets=0.7),
                                                  hachures(c, 90, 4.0, 0.3, detail=True, tirets="1.4;0.6", decalage_tirets=0.7)],
    # Forêt classée / aire protégée : contour, bande intérieure semi-transparente de 1,2 mm, teinte très légère
    "Forêt classée / aire protégée": lambda c, mono: [teinte(c, 0 if mono else 0.08, largeur=0.4),
                                                      bande_interieure(c, 1.2, 0.35 if not mono else 0.25)],
}

verifier_cles_uniques(Path(__file__), ("MOTIFS", "LIGNES", "TRAMES"))

# --- Nomenclature ---

def objets(geometrie, chemin=NOMENCLATURE):
    """[(identifiant, objet, code sans tiret)] des objets de la géométrie demandée (« ligne » ou « surface ») qui ont
    un symbole défini, dans l'ordre de la nomenclature."""
    from openpyxl import load_workbook
    ws = load_workbook(chemin, read_only=True)["Nomenclature"]
    tete = [c.value for c in next(ws.iter_rows(max_row=1))]
    i = {n: tete.index(n) for n in ("ID", "Objet (FR)", "Type de symbole")}
    definis = LIGNES if geometrie == "ligne" else TRAMES
    return [(r[i["ID"]], r[i["Objet (FR)"]], r[i["ID"]].replace("-", ""))
            for r in ws.iter_rows(min_row=2, values_only=True)
            if r[i["ID"]] and r[i["Type de symbole"]] == TYPES[geometrie] and r[i["Objet (FR)"]] in definis]

def non_definis(chemin=NOMENCLATURE):
    """Objets linéaires ou surfaciques de la nomenclature sans symbole défini."""
    from openpyxl import load_workbook
    ws = load_workbook(chemin, read_only=True)["Nomenclature"]
    tete = [c.value for c in next(ws.iter_rows(max_row=1))]
    i = {n: tete.index(n) for n in ("Objet (FR)", "Type de symbole")}
    return [r[i["Objet (FR)"]] for r in ws.iter_rows(min_row=2, values_only=True)
            if r[i["Type de symbole"]] in TYPES.values() and r[i["Objet (FR)"]] not in {**LIGNES, **TRAMES}]

def symbole_objet(geometrie, objet, code, mono, chemin, nom):
    """Élément <symbol> complet d'un objet (ligne ou remplissage), pour un style ou pour la bibliothèque."""
    return _symbole("line" if geometrie == "ligne" else "fill", nom,
                    couches_objet(geometrie, objet, code, mono, chemin, nom))

def couches_objet(geometrie, objet, code, mono, chemin, nom):
    """Couches de symbole d'un objet, en couleur (couleur du domaine) ou en monochrome (noir)."""
    definis = LIGNES if geometrie == "ligne" else TRAMES
    return [f(chemin, nom) for f in definis[objet](NOIR if mono else couleur(code), mono)]

# --- Sorties ---

def motif_svg(nom):
    """Texte SVG d'un motif, couleur réglable dans QGIS (param(fill))."""
    return svg(MOTIFS[nom].replace("{k}", param(NOIR)), f"motif {nom}")

def generer_motifs(dossier=MOTIFS_DOSSIER):
    dossier.mkdir(parents=True, exist_ok=True)
    for nom in MOTIFS:
        (dossier / f"{nom}.svg").write_text(motif_svg(nom), encoding="utf-8", newline="\n")

REPLI = {"ligne": lambda: _couche("SimpleLine", {"line_color": rgba("#9E9E9E"), "line_width": "0.3",
                                                 "line_width_unit": "MM", "line_style": "dash"}),
         "surface": lambda: _couche("SimpleFill", {"color": "0,0,0,0", "style": "no", "outline_color": rgba("#9E9E9E"),
                                                   "outline_style": "dash", "outline_width": "0.3",
                                                   "outline_width_unit": "MM"})}

def qml(geometrie, mono):
    type_ = "line" if geometrie == "ligne" else "fill"
    racine = ET.Element("qgis", version=VERSION_QGIS, styleCategories="Symbology")
    rendu = ET.SubElement(racine, "renderer-v2", type="categorizedSymbol", attr="code_icone", symbollevels="0",
                          enableorderby="0", forceraster="0", referencescale="-1")
    categories, symboles = ET.SubElement(rendu, "categories"), ET.SubElement(rendu, "symbols")
    liste = objets(geometrie)
    for n, (ident, objet, code) in enumerate(liste):
        ET.SubElement(categories, "category", render="true", symbol=str(n), value=ident, label=objet, type="string")
        # Motifs intégrés (base64), comme dans la bibliothèque : le QML ne dépend d'aucun chemin de recherche SVG
        couches = couches_objet(geometrie, objet, code, mono, lambda m: integre(motif_svg(m)), f"@{n}")
        symboles.append(_symbole(type_, str(n), couches))
    n = len(liste)
    ET.SubElement(categories, "category", render="true", symbol=str(n), value="NULL", label="Code inconnu ou vide",
                  type="NULL")
    symboles.append(_symbole(type_, str(n), [REPLI[geometrie]()]))
    ET.SubElement(rendu, "rotation"); ET.SubElement(rendu, "sizescale")
    ET.SubElement(racine, "layerGeometryType").text = "1" if geometrie == "ligne" else "2"
    ET.indent(racine, space="  ")
    return racine

def generer_styles(dossier=COLLECTION / "style"):
    dossier.mkdir(parents=True, exist_ok=True)
    for geometrie, fichier in (("ligne", "lignes"), ("surface", "surfaces")):
        for mono, version in ((False, "couleur"), (True, "monochrome")):
            corps = ET.tostring(qml(geometrie, mono), encoding="unicode")
            with open(dossier / f"icones_ao_{fichier}_{version}.qml", "w", encoding="utf-8", newline="\n") as f:
                f.write("<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>\n" + corps + "\n")

# --- Couche d'essai (GeoPackage écrit avec sqlite3, comme couche_essai.py) ---

CENTRE = (-5.03, 7.69)   # Bouaké
PAS = 0.12               # degrés entre deux objets (environ 13 km : une vue à 1:100 000 n'en montre qu'un)
WGS84 = ('GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563]],PRIMEM["Greenwich",0],'
         'UNIT["degree",0.0174532925199433],AUTHORITY["EPSG","4326"]]')
M = 1 / 110500           # un mètre en degrés (approximation suffisante à cette latitude)

def _gp(wkb, srs=4326):
    return b"GP" + struct.pack("<BBi", 0, 1, srs) + wkb

def _ligne_wkb(points):
    return _gp(struct.pack("<BII", 1, 2, len(points)) + b"".join(struct.pack("<dd", *p) for p in points))

def _polygone_wkb(points, trous=()):
    anneaux = [points] + list(trous)
    corps = b"".join(struct.pack("<I", len(a) + 1) + b"".join(struct.pack("<dd", *p) for p in a + [a[0]]) for a in anneaux)
    return _gp(struct.pack("<BII", 1, 3, len(anneaux)) + corps)

def cas_mangrove(cx, cy):
    """Cas pièges de la mangrove, au-dessus de ses deux entités (largeurs sur la carte à 1:25 000) : un cas par régime
    du motif, une surface à deux mares (les mares font paraître la surface plus étroite) et une couronne."""
    def rect(x0, y0, l, h):
        return [(cx + x0 * M, cy + y0 * M), (cx + (x0 + l) * M, cy + y0 * M), (cx + (x0 + l) * M, cy + (y0 + h) * M),
                (cx + x0 * M, cy + (y0 + h) * M)]
    def cercle(x, y, d, n=72):
        return [(cx + (x + d / 2 * math.cos(2 * math.pi * i / n)) * M, cy + (y + d / 2 * math.sin(2 * math.pi * i / n)) * M)
                for i in range(n)]
    return [(_polygone_wkb(rect(-750, 1200, 1500, 100)), "frange de 100 m (4 mm à 1:25 000) : aplat et contour"),
            (_polygone_wkb(rect(-750, 1600, 1500, 175)), "bande de 175 m (7 mm) : petits palétuviers"),
            (_polygone_wkb(rect(-750, 2100, 1500, 300)), "bande de 300 m (12 mm) : palétuviers de 3,1 mm"),
            (_polygone_wkb(rect(-250, 2800, 500, 350), [cercle(-100, 2975, 100)[::-1], cercle(100, 2975, 100)[::-1]]),
             "surface de 500 x 350 m à deux mares de 100 m : petits palétuviers (mares comptées)"),
            (_polygone_wkb(cercle(0, 4200, 1400), [cercle(0, 4200, 1000)[::-1]]),
             "couronne de 200 m autour d'un îlot de 1 km : petits palétuviers")]

def geometries(geometrie, cx, cy):
    """Une grande entité et une petite (environ 60 m), pour juger les petits objets à petite échelle."""
    if geometrie == "ligne":
        grande = [(cx - 800 * M, cy - 300 * M), (cx - 200 * M, cy + 100 * M), (cx + 800 * M, cy + 350 * M)]
        petite = [(cx - 300 * M, cy - 700 * M), (cx - 50 * M, cy - 620 * M)]
        return [_ligne_wkb(grande), _ligne_wkb(petite)]
    grande = [(cx - 650 * M, cy - 380 * M), (cx + 600 * M, cy - 450 * M), (cx + 680 * M, cy + 350 * M),
              (cx - 100 * M, cy + 470 * M), (cx - 620 * M, cy + 300 * M)]
    petite = [(cx - 30 * M, cy - 720 * M), (cx + 30 * M, cy - 720 * M), (cx + 30 * M, cy - 660 * M),
              (cx - 30 * M, cy - 660 * M)]
    return [_polygone_wkb(grande), _polygone_wkb(petite)]

INVERSES = ("ENE-05", "ENV-04")   # petite entité saisie avec cote_inverse = 1 (dents à gauche)
SENS_SAISIE = ("Barrage (ENE-05) et érosion côtière (ENV-04) : dents à droite du sens de saisie ; saisir le barrage avec l'aval à droite et le trait de côte avec la terre à droite. Champ optionnel cote_inverse (entier) : 1 place les dents à gauche ; 0, vide ou champ absent : à droite.")

def entites(geometrie):
    """[(géométrie WKB, code_icone, objet, cas, cote_inverse)] : grande et petite entité par objet, puis les cas
    pièges (codes inconnu et vide ; cinq cas de la mangrove, voir cas_mangrove). La petite entité des objets INVERSES a
    cote_inverse = 1."""
    y = CENTRE[1] + (PAS / 2 if geometrie == "ligne" else -PAS / 2)
    out = []
    liste = objets(geometrie) + [("XXX-99", "Code absent de la nomenclature", None), (None, "Code non renseigné", None)]
    for k, (ident, objet, code) in enumerate(liste):
        cas = "nomenclature" if code else ("code inconnu" if ident else "code vide")
        grande, petite = geometries(geometrie, CENTRE[0] + PAS * k, y)
        inv = 1 if ident in INVERSES else None
        out += [(grande, ident, objet, cas + ", grande entité", None),
                (petite, ident, objet, cas + ", petite entité" + (", côté inversé" if inv else ""), inv)]
        if ident == "ENV-06":
            out += [(g, ident, objet, "cas piège, " + c, None) for g, c in cas_mangrove(CENTRE[0] + PAS * k, y)]
    return out

def ecrire_essai(chemin=SORTIE_ESSAI):
    chemin.unlink(missing_ok=True)
    tables = {"essai_lignes": ("ligne", "LINESTRING"), "essai_surfaces": ("surface", "POLYGON")}
    with sqlite3.connect(chemin) as db:
        db.execute("PRAGMA application_id = 1196444487")  # « GPKG »
        db.execute("PRAGMA user_version = 10200")         # GeoPackage 1.2
        db.executescript("""
            CREATE TABLE gpkg_spatial_ref_sys (srs_name TEXT NOT NULL, srs_id INTEGER PRIMARY KEY,
              organization TEXT NOT NULL, organization_coordsys_id INTEGER NOT NULL, definition TEXT NOT NULL,
              description TEXT);
            CREATE TABLE gpkg_contents (table_name TEXT NOT NULL PRIMARY KEY, data_type TEXT NOT NULL,
              identifier TEXT UNIQUE, description TEXT DEFAULT '',
              last_change DATETIME NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
              min_x DOUBLE, min_y DOUBLE, max_x DOUBLE, max_y DOUBLE,
              srs_id INTEGER, CONSTRAINT fk_gc_r_srs_id FOREIGN KEY (srs_id) REFERENCES gpkg_spatial_ref_sys(srs_id));
            CREATE TABLE gpkg_geometry_columns (table_name TEXT NOT NULL, column_name TEXT NOT NULL,
              geometry_type_name TEXT NOT NULL, srs_id INTEGER NOT NULL, z TINYINT NOT NULL, m TINYINT NOT NULL,
              CONSTRAINT pk_geom_cols PRIMARY KEY (table_name, column_name));
        """)
        db.executemany("INSERT INTO gpkg_spatial_ref_sys VALUES (?,?,?,?,?,?)", [
            ("Undefined cartesian SRS", -1, "NONE", -1, "undefined", "undefined cartesian coordinate reference system"),
            ("Undefined geographic SRS", 0, "NONE", 0, "undefined", "undefined geographic coordinate reference system"),
            ("WGS 84 geodetic", 4326, "EPSG", 4326, WGS84, "longitude/latitude coordinates in decimal degrees on the WGS 84 spheroid")])
        comptes = {}
        for table, (geometrie, type_wkb) in tables.items():
            lignes = entites(geometrie)
            db.execute(f"CREATE TABLE {table} (fid INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, geom {type_wkb}, "
                       f"code_icone TEXT, objet TEXT, cas TEXT, {CHAMP_COTE} INTEGER)")
            db.execute("INSERT INTO gpkg_contents (table_name, data_type, identifier, description, min_x, min_y, max_x, "
                       "max_y, srs_id) VALUES (?, 'features', ?, ?, ?, ?, ?, ?, 4326)",
                       (table, table, f"Essai des styles QGIS ({geometrie}s). " + (SENS_SAISIE if geometrie == "ligne" else ""),
                        CENTRE[0] - 0.02, CENTRE[1] - PAS,
                        CENTRE[0] + PAS * (len(lignes) // 2) + 0.02, CENTRE[1] + PAS))
            db.execute("INSERT INTO gpkg_geometry_columns VALUES (?, 'geom', ?, 4326, 0, 0)", (table, type_wkb))
            db.executemany(f"INSERT INTO {table} (geom, code_icone, objet, cas, {CHAMP_COTE}) VALUES (?,?,?,?,?)", lignes)
            comptes[table] = len(lignes)
    return comptes

if __name__ == "__main__":
    generer_motifs()
    generer_styles()
    comptes = ecrire_essai()
    n_l, n_s = len(objets("ligne")), len(objets("surface"))
    print(f"{len(MOTIFS)} motifs dans {MOTIFS_DOSSIER.relative_to(RACINE).as_posix()}/ ; styles de {n_l} ligne(s) et "
          f"{n_s} surface(s) (+ repli), couleur et monochrome, dans {(COLLECTION / 'style').relative_to(RACINE).as_posix()}/")
    print(f"Couche d'essai {SORTIE_ESSAI.relative_to(RACINE).as_posix()} : "
          + ", ".join(f"{t} {n} entités" for t, n in comptes.items()))
    reste = non_definis()
    if reste:
        print(f"{len(reste)} objets linéaires ou surfaciques sans symbole : " + ", ".join(reste))
