"""Générateur de la bibliothèque d'icônes cartographiques Afrique de l'Ouest.

Lit la nomenclature (data/nomenclature_icones_afrique_ouest.xlsx), sélectionne les objets de la
priorité demandée qui ont un pictogramme dessiné, et écrit deux versions de chaque icône :
  svg/avec-fond/<CODE>.svg   fond coloré (forme = statut, couleur = domaine), liseré blanc
  svg/monochrome/<CODE>.svg  pictogramme noir et halo blanc de 1,5 unité (HALO), pour le monochrome
(<CODE> sans tiret, suivi de F ou I pour les objets en deux versions : SAN01.svg, AGR03I.svg ; voir fichier_svg)

Avec --qgis, écrit en version paramétrable (param(fill), et param(outline) pour le halo du monochrome) dans
qgis/collections/icones_ao/svg/, sans toucher à svg/, toutes les icônes dessinées quelle que soit leur priorité
(sauf --priorite ou --famille explicite).

Avec --famille SAN, traite tous les objets dessinés de la famille, quelle que soit leur priorité (lots de dessin).
Sans option, svg/ est régénéré pour la priorité 1.

Usage : python scripts/gen.py [--priorite 1 | --famille SAN] [--qgis]
Dépendance : openpyxl >= 3.1 (Python >= 3.9). Les règles de la charte sont dans docs/charte.md.
"""
import os, re, argparse, functools, math
from pathlib import Path
RACINE = Path(__file__).resolve().parents[1]

BLANC, NOIR = "#FFFFFF", "#1A1A1A"
TRAIT = 'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" fill="none"'
LISERE = 'stroke="#FFFFFF" stroke-width="1" stroke-linejoin="round"'
# Liseré extérieur (M2) : forme blanche sous le fond, trait de TRAIT_DESSOUS centré sur le bord, soit 2 unités de blanc
# visibles autour de la couleur (liseré de 1 du fond compris)
TRAIT_DESSOUS = 3
DESSOUS = f'stroke="#FFFFFF" stroke-width="{TRAIT_DESSOUS}" stroke-linejoin="round"'
# Losange (pointes à POINTE_LOSANGE du cadre) : la même bande dépasserait le cadre de 24 aux quatre pointes, rognée ou
# non selon le moteur de rendu (QGIS rogne en raster, pas en vectoriel ni à l'export PDF) ; elle est donc dessinée en
# polygone explicite : losange décalé de TRAIT_DESSOUS / 2, coupé au cadre. Bord haut gauche du losange décalé :
# x + y = 12 + POINTE_LOSANGE - TRAIT_DESSOUS / 2 x racine(2), soit 10,48 ; les autres bords par symétrie
POINTE_LOSANGE = 0.6
_coupe = round(12 + POINTE_LOSANGE - TRAIT_DESSOUS / 2 * math.sqrt(2), 2)
SOMMETS_BANDE = [(_coupe, 0), (24 - _coupe, 0), (24, _coupe), (24, 24 - _coupe),
                 (24 - _coupe, 24), (_coupe, 24), (0, 24 - _coupe), (0, _coupe)]
SOMMETS_BANDE = [(round(x, 2), round(y, 2)) for x, y in SOMMETS_BANDE]
assert SOMMETS_BANDE == [(10.48, 0), (13.52, 0), (24, 10.48), (24, 13.52), (13.52, 24), (10.48, 24), (0, 13.52), (0, 10.48)]
# L'arrondi du trait autour de chaque pointe tombe entièrement hors du cadre : le polygone coupé ne le remplace pas
assert POINTE_LOSANGE - TRAIT_DESSOUS / 2 / math.sqrt(2) < 0
BANDE_LOSANGE = '<polygon points="' + " ".join(f"{x:g},{y:g}" for x, y in SOMMETS_BANDE) + '" fill="#FFFFFF"/>'

# Couleur = domaine (7 domaines + jaune de risque, palette testée en vision daltonienne simulée). Clés : libellés
# exacts de la colonne « Domaine (couleur) » de la nomenclature, qui décide de la couleur de chaque icône
# (et non plus le préfixe du code : un objet peut relever d'un autre domaine que sa famille, ex. EAU-06 latrine).
DOMAINES = {
    "Santé": "#C22000",                                   # rouge
    "Éducation, culte et culture": "#8B4A8C",             # violet
    "Eau potable": "#0072B2",                             # bleu (topographie, NF P 98-332)
    "Assainissement et déchets": "#7B4B2A",               # marron (NF P 98-332)
    "Environnement, agriculture, élevage, pêche": "#2E7D4F",  # vert (végétation)
    "Commerce et services marchands": "#B5306E",          # magenta
    "Constructions humaines (transport, énergie, gouvernance, foncier)": "#4A4A48",  # anthracite
}
# Le statut « risque » remplace la couleur du domaine par le jaune ISO 3864 (#F9A800), pictogramme noir.
DOMAINE_RISQUE, JAUNE_RISQUE = "Risque (jaune ISO)", "#F9A800"

# Forme = statut. Tailles ajustées pour compenser l'effet optique (losange et triangle agrandis).
FONDS = {
    "formel":    lambda c: (f'<rect x="2.5" y="2.5" width="19" height="19" rx="3.5" fill="#FFFFFF" {DESSOUS}/>'
                            f'<rect x="2.5" y="2.5" width="19" height="19" rx="3.5" fill="{c}" {LISERE}/>'),
    "coutumier": lambda c: (f'<circle cx="12" cy="12" r="10" fill="#FFFFFF" {DESSOUS}/>'
                            f'<circle cx="12" cy="12" r="10" fill="{c}" {LISERE}/>'),
    "informel":  lambda c: (BANDE_LOSANGE + f'<polygon points="12,{POINTE_LOSANGE:g} {24 - POINTE_LOSANGE:g},12 '
                            f'12,{24 - POINTE_LOSANGE:g} {POINTE_LOSANGE:g},12" fill="{c}" {LISERE}/>'),
    # Risque : triangle d'avertissement ISO 3864 (jaune, bordure noire, pictogramme noir), quel que soit le domaine
    "risque":    lambda c: ('<polygon points="12,1 23.3,22 0.7,22" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="1" stroke-linejoin="round"/>'
                            '<polygon points="12,2.9 21.6,21 2.4,21" fill="#F9A800" stroke="#1A1A1A" stroke-width="1.2" stroke-linejoin="round"/>'),
}
# Le triangle a moins de place utile : pictogramme réduit et abaissé
AJUSTE = {"risque": "translate(12 15.2) scale(0.66) translate(-12 -15)"}

# Zébu de profil, signe commun du bétail (puits pastoral EAU-07, parc AGR-03, marché AGR-04) : tourné vers la gauche,
# grande tête basse, corne relevée, bosse marquée sur le garrot, fanon, queue. Les quatre pattes forment deux paires en
# Λ aux extrémités du corps, pour que les sabots restent distincts à petite échelle. Dessiné à l'échelle 1 dans une
# boîte d'environ 14 x 7,6 (pattes en plus) ; zebu() le place et le met à l'échelle, les traits restent à 1,5.
CORPS_ZEBU = ("M0.6 5.8 L0.3 4.4 Q0.4 3.5 1.4 3.3 L2.8 3 Q3.8 3 4.2 2.6 Q4.6 0.8 5.6 0.9 Q6.6 1 6.8 2.8 H11.6 "
              "Q12.8 2.8 12.8 4 V6 Q12.8 7.2 11.6 7.2 H5.4 Q4.4 7.2 3.8 7.6 Q3.2 6.4 2.4 5.8 L1.4 6.2 Q0.8 6.3 0.6 5.8 Z")
TRAITS_ZEBU = "M2.2 3.1 Q1.6 1.8 2.4 0.8 M12.8 3.6 Q13.6 4.6 13.4 6.6"   # corne, queue

def place(d, s, x, y):
    """Réécrit un chemin absolu (M L H V Q Z) : mise à l'échelle s puis décalage (x, y)."""
    out, cmd, n = [], None, 0
    for t in re.findall(r"[MLHVQZ]|-?\d*\.?\d+", d):
        if t.isalpha():
            cmd, n = t, 0
            out.append(t)
            continue
        en_x = cmd == "H" or (cmd != "V" and n % 2 == 0)
        v = (x if en_x else y) + s * float(t)
        n += 1
        out.append(f"{v:.2f}".rstrip("0").rstrip("."))
    return " ".join(out)

def zebu(s, x, y, bas, ecart=0.6):
    """Zébu à l'échelle s, coin haut gauche (x, y) ; bas : ordonnée du bout des pattes ; ecart : demi-écart des sabots
    d'une paire (non mis à l'échelle)."""
    pattes = " ".join(f"M{x + s * c:.2f} {y + s * 6.6:.2f} L{x + s * c + d:.2f} {bas}"
                      for c in (4.9, 12.3) for d in (-ecart, ecart))
    return (f'<path d="{place(CORPS_ZEBU, s, x, y)}" fill="{{k}}"/>'
            f'<path d="{place(TRAITS_ZEBU, s, x, y)} {pattes}" stroke="{{k}}" {{T}}/>')

PICTOS = {
    "marche": '''<path d="M6.5 9 L8 6 H16 L17.5 9" stroke="{k}" {T}/>
<path d="M6.5 9 q1.375 2 2.75 0 q1.375 2 2.75 0 q1.375 2 2.75 0 q1.375 2 2.75 0" stroke="{k}" {T}/>
<path d="M7.5 11 V17.5 M16.5 11 V17.5 M6 17.5 H18 M7.5 15 H16.5" stroke="{k}" {T}/>
<circle cx="9.6" cy="13.4" r="1" fill="{k}"/><circle cx="12" cy="13.4" r="1" fill="{k}"/><circle cx="14.4" cy="13.4" r="1" fill="{k}"/>''',
    "gbaka": '''<rect x="6.5" y="8.5" width="11" height="6" rx="1.5" stroke="{k}" {T}/>
<path d="M6.5 11.2 H17.5 M10.2 8.5 V11.2 M13.8 8.5 V11.2" stroke="{k}" {T}/>
<circle cx="9.2" cy="15.6" r="1.1" fill="{k}"/><circle cx="14.8" cy="15.6" r="1.1" fill="{k}"/>''',
    # Gare de gbaka (TRA-02) : même minibus, réduit et abaissé pour tenir dans le losange, avec bagages sur le toit
    # (ballots sur la galerie). La paire TRA-01 / TRA-02 se distingue par la forme et par les bagages (docs/decisions.md)
    "gbakabagages": '''<rect x="7.6" y="7.6" width="3.8" height="2.8" rx="0.8" fill="{k}"/><rect x="12" y="8" width="4.4" height="2.4" rx="0.8" fill="{k}"/>
<rect x="7" y="11" width="10" height="5.2" rx="1.3" stroke="{k}" {T}/>
<path d="M7 13.4 H17 M10.3 11 V13.4 M13.7 11 V13.4" stroke="{k}" {T}/>
<circle cx="9.4" cy="17.2" r="1.1" fill="{k}"/><circle cx="14.6" cy="17.2" r="1.1" fill="{k}"/>''',
    # Pompe à motricité humaine : corps, tête, levier avec poignée, bec et goutte
    "pompe": '''<path d="M11.2 9 V17.2 M14 9 V17.2 M10.2 9 H15 M9.5 17.5 H15.7" stroke="{k}" {T}/>
<path d="M15 9 L18.6 6.6" stroke="{k}" {T}/><circle cx="18.8" cy="6.5" r="0.9" fill="{k}"/>
<path d="M11.2 11.5 H8.2 V12.6" stroke="{k}" {T}/>
<path d="M8.2 13.6 q-1.5 2 0 3.2 q1.5 -1.2 0 -3.2z" fill="{k}"/>''',
    # Dépôt sauvage : sac poubelle noué et débris au sol
    "depot": '''<path d="M8.6 19.6 Q7.2 13.6 10.6 12.2 L11.3 11 H12.7 L13.4 12.2 Q16.8 13.6 15.4 19.6 Z" fill="{k}"/>
<path d="M10.8 9.8 L12 11 L13.2 9.8" stroke="{k}" {T}/>
<path d="M5.6 19.6 H7 M17 19.6 H18.4" stroke="{k}" {T}/>''',
    # Arbre à palabres : houppier irrégulier, tronc épais, bancs de part et d'autre
    "palabres": '''<circle cx="8.7" cy="9.3" r="2.6" fill="{k}"/><circle cx="12" cy="7.4" r="3" fill="{k}"/>
<circle cx="15.3" cy="9.3" r="2.6" fill="{k}"/><rect x="8.7" y="8.5" width="6.6" height="3.2" fill="{k}"/>
<rect x="11" y="11" width="2" height="6.6" fill="{k}"/>
<path d="M6 15.2 H9.4 M14.6 15.2 H18 M6.8 15.2 V17.6 M8.6 15.2 V17.6 M15.4 15.2 V17.6 M17.2 15.2 V17.6" stroke="{k}" {T}/>''',
    # Chefferie : siège coutumier (assise incurvée, piliers, socle)
    "chefferie": '''<path d="M6.3 7.6 Q12 11.8 17.7 7.6 L17.1 10 Q12 13.4 6.9 10 Z" fill="{k}"/>
<path d="M9.4 11.8 V15.6 M14.6 11.8 V15.6" stroke="{k}" {T}/><rect x="11" y="12.4" width="2" height="3.4" fill="{k}"/>
<rect x="7" y="15.6" width="10" height="2" rx="0.6" fill="{k}"/>''',

    # Santé : bâtiment de soins avec croix (on évite la croix seule, emblème protégé et confusion avec le drapeau suisse)
    "sante": '''<path d="M5.8 11.2 L12 6 L18.2 11.2 M7.5 10.2 V18 H16.5 V10.2" stroke="{k}" {T}/>
<rect x="11.1" y="11.2" width="1.8" height="5.2" fill="{k}"/><rect x="9.4" y="12.9" width="5.2" height="1.8" fill="{k}"/>''',
    # École : bâtiment avec drapeau (présent devant chaque école de la région)
    "ecole": '''<path d="M5.8 12 L12 8.6 L18.2 12 M7 11.6 V18 H17 V11.6 M12 8.6 V4.8" stroke="{k}" {T}/>
<path d="M12.4 4.6 L15.6 5.6 L12.4 6.7 Z" fill="{k}"/><rect x="10.8" y="14" width="2.4" height="4" fill="{k}"/>''',
    # Bac à déchets (partagé : centre de transit formel / point de précollecte informel)
    "bac": '''<path d="M6.8 8.4 H17.2 M10.4 8.4 V6.8 H13.6 V8.4 M8 8.8 L9 18 H15 L16 8.8 M10.7 10.8 V16 M13.3 10.8 V16" stroke="{k}" {T}/>''',
    # Taxi-moto : moto et conducteur
    "taximoto": '''<circle cx="7.4" cy="15.6" r="2.1" stroke="{k}" {T}/><circle cx="16.6" cy="15.6" r="2.1" stroke="{k}" {T}/>
<path d="M7.4 15.6 L10.2 12.2 H14 L16.6 15.6 M14 12.2 L15.2 9.8 H16.8 M11.6 9.6 L12.4 12.2" stroke="{k}" {T}/>
<circle cx="11.2" cy="7.6" r="1.4" fill="{k}"/>''',
    # Orpaillage : pioche et pépite
    "orpaillage": '''<path d="M7.6 17.6 L15.4 9.8 M11.6 6.6 Q16.6 7 17.4 12.4" stroke="{k}" {T}/>
<path d="M15.4 15.2 L17.6 14.6 L18.4 16.6 L16.6 18 L14.8 17.2 Z" fill="{k}"/>''',
    # Mosquée : coupole, salle et minaret
    "mosquee": '''<path d="M6.8 12.6 Q6.8 8.4 11.2 7.8 Q15.6 8.4 15.6 12.6 Z" fill="{k}"/>
<path d="M6.8 13.4 V18 H15.6 V13.4 M17.4 18 V8.6" stroke="{k}" {T}/>
<path d="M17.4 6.2 L18.3 7.8 H16.5 Z" fill="{k}"/><path d="M9.9 18 V15.6 Q11.2 14 12.5 15.6 V18" fill="{k}"/>''',
    # Église : nef, toit et croix
    "eglise": '''<path d="M7 11.8 L12 7.8 L17 11.8 M8.2 11 V18 H15.8 V11 M12 4.4 V7.6 M10.6 5.6 H13.4" stroke="{k}" {T}/>
<path d="M10.6 18 V15.4 Q12 13.8 13.4 15.4 V18 Z" fill="{k}"/>''',
    # Carburant (partagé : station-service formelle / vente informelle)
    "carburant": '''<rect x="7.4" y="6.6" width="6.6" height="11.4" rx="1" stroke="{k}" {T}/>
<rect x="8.9" y="8.2" width="3.6" height="2.8" fill="{k}"/>
<path d="M14 9.4 L16.6 11.2 V15.8 Q16.6 16.8 15.6 16.8 M6.2 18 H15.2" stroke="{k}" {T}/>''',
    # Débarquement de pêche : pirogue et poisson
    "peche": '''<path d="M5.4 12.8 Q12 16.8 18.6 12.8 L17.4 15.4 Q12 18.6 6.6 15.4 Z" fill="{k}"/>
<ellipse cx="10.6" cy="8.6" rx="3" ry="1.6" fill="{k}"/><path d="M13.2 8.6 L15.6 7 V10.2 Z" fill="{k}"/>''',
    # Mobile money : téléphone et pièce
    "mobilemoney": '''<rect x="6.8" y="5.6" width="7" height="12.4" rx="1.4" stroke="{k}" {T}/>
<path d="M9.4 15.8 H11.2" stroke="{k}" {T}/>
<circle cx="15.6" cy="13.8" r="3" fill="{k}"/><path d="M15.6 12.2 V15.4" stroke="#000000" stroke-opacity="0.33" stroke-width="1.2" stroke-linecap="round"/>''',
    # Mairie : fronton et colonnes
    "mairie": '''<path d="M6 10 L12 6.4 L18 10 Z" fill="{k}"/>
<path d="M8.2 11.6 V16.2 M10.8 11.6 V16.2 M13.2 11.6 V16.2 M15.8 11.6 V16.2 M6 17.8 H18 M6.8 10.8 H17.2" stroke="{k}" {T}/>''',
    # Tradipraticien : calebasse et plantes médicinales
    "tradi": '''<path d="M7 12.6 H17 Q17 17.8 12 17.8 Q7 17.8 7 12.6 Z" fill="{k}"/>
<path d="M11.6 11.8 Q7.6 11 7.8 6.6 Q11.6 7.4 11.6 11.8 Z" fill="{k}"/><path d="M12.4 11.8 Q16.4 10.6 16.2 6 Q12.4 7 12.4 11.8 Z" fill="{k}"/>''',
    # Lieu sacré : masque stylisé générique (visage allongé, yeux en fente, longue arête du nez terminée par les narines,
    # frange de raphia dentelée sous le menton), sans reproduire de masque réel. Remplace le bois sacré (lu comme une
    # forêt) ; des arbres en arrière-plan se lisaient comme des cuillères, des brins de raphia séparés comme des tentacules
    "sacre": '''<path fill-rule="evenodd" d="M12 5.4 Q16 5.4 16 9.6 Q16 13 14.6 15.2 H9.4 Q8 13 8 9.6 Q8 5.4 12 5.4 Z M9.1 10 Q10.3 9 11.2 10.4 Q10 11 9.1 10 Z M14.9 10 Q13.7 9 12.8 10.4 Q14 11 14.9 10 Z M11.5 6.8 H12.5 V12.2 H13.4 V13.2 H10.6 V12.2 H11.5 Z" fill="{k}"/>
<path d="M9.4 15.9 H14.6 L14.3 17.6 L13.5 16.7 L12.8 18.2 L12 17 L11.2 18.2 L10.5 16.7 L9.7 17.6 Z" fill="{k}"/>''',
    # Ravinement : sol entaillé et pluie
    "ravine": '''<path d="M5.6 12.2 H9.4 L12 17.6 L14.6 12.2 H18.4 V18.4 H5.6 Z" fill="{k}"/>
<path d="M8 6.4 L7.2 8.6 M12 5.6 L11.2 7.8 M16 6.4 L15.2 8.6" stroke="{k}" {T}/>''',
    # Lot Santé (priorité 2, prototypes soumis à validation)
    # Hôpital : H des panneaux routiers d'hôpital, sur toute la zone utile, fûts et barre de 2,8 (exception au trait
    # de 1,5 décidée par Stéphane, voir docs/decisions.md)
    "hopital": '''<rect x="7" y="5.5" width="2.8" height="13" fill="{k}"/><rect x="14.2" y="5.5" width="2.8" height="13" fill="{k}"/>
<rect x="9.8" y="10.6" width="4.4" height="2.8" fill="{k}"/>''',
    # Maternité : silhouette de femme enceinte, de profil
    "maternite": '''<circle cx="11.2" cy="6.5" r="1.8" fill="{k}"/>
<path d="M9.6 9.2 Q11.4 8.6 12.8 9.4 Q13.6 10 13.4 11.2 Q16.2 12 16 14.6 Q15.8 16.2 13.6 16.4 L14 18.5 H9 L9.2 14.4 Q8.4 11.6 9.6 9.2 Z" fill="{k}"/>''',
    # Médicaments (partagé : pharmacie formelle / vente informelle) : gélule à moitié pleine et comprimé
    "medicament": '''<g transform="rotate(-45 10.2 10.2)"><rect x="5.7" y="8.2" width="9" height="4" rx="2" stroke="{k}" {T}/>
<path d="M10.2 8.2 H7.7 A2 2 0 0 0 7.7 12.2 H10.2 Z" fill="{k}"/></g>
<circle cx="15.4" cy="15.4" r="2.3" fill="{k}"/>''',
    # Case de santé communautaire : case ronde, mur bas à base arrondie (plus large que haut), toit de chaume conique
    # débordant nettement de chaque côté, petite croix sur le mur
    "casesante": '''<path d="M5.5 12.6 Q9 10.2 12 5.2 Q15 10.2 18.5 12.6 Z" fill="{k}"/>
<path d="M8 12.6 V16.4 Q12 19 16 16.4 V12.6" stroke="{k}" {T}/>
<rect x="11.25" y="13.2" width="1.5" height="3" fill="{k}"/><rect x="10.5" y="13.95" width="3" height="1.5" fill="{k}"/>''',
    # Lot Éducation (priorité 2, prototypes soumis à validation) : un concept par établissement, pas de bâtiment
    # (le bâtiment à drapeau reste à l'école primaire)
    # Préscolaire : adulte et enfant se tenant la main
    "prescolaire": '''<circle cx="8.6" cy="6.6" r="1.7" fill="{k}"/><path d="M7 9.2 H10.2 V14 H9.4 V18.5 H7.8 V14 H7 Z" fill="{k}"/>
<circle cx="15.4" cy="10.8" r="1.4" fill="{k}"/><path d="M14.2 12.9 H16.6 V15.8 H16 V18.5 H14.8 V15.8 H14.2 Z" fill="{k}"/>
<path d="M10.2 11 L14.2 13.6" stroke="{k}" {T}/>''',
    # Collège / lycée : livre ouvert
    "livre": '''<path d="M12 8.4 Q9 6.8 5.8 7.6 V17 Q9 16.2 12 17.8 Q15 16.2 18.2 17 V7.6 Q15 6.8 12 8.4 Z M12 8.4 V17.8" stroke="{k}" {T}/>
<path d="M7.8 10.6 Q9 10.3 10.2 10.9 M7.8 13.4 Q9 13.1 10.2 13.7 M13.8 10.9 Q15 10.3 16.2 10.6 M13.8 13.7 Q15 13.1 16.2 13.4" stroke="{k}" {T}/>''',
    # École coranique (formelle et informelle, même pictogramme) : livre ouvert en aplat (deux pages et couverture),
    # légèrement en V, sur environ 60 % de la hauteur, posé sur un lutrin en X (rehal) plus court (environ 35 %)
    # dont les branches dépassent des bords du livre. Aucune écriture. Livre limité à x 7,4 à 16,6 pour que ses coins
    # restent dans le losange de la version informelle.
    "coran": '''<path d="M11.6 8.2 Q9.4 6.6 7.4 6.6 V11 Q9.4 11 11.6 12.6 Z M12.4 8.2 Q14.6 6.6 16.6 6.6 V11 Q14.6 11 12.4 12.6 Z" fill="{k}"/>
<path d="M7.4 11.9 Q9.4 12 12 13.8 Q14.6 12 16.6 11.9" stroke="{k}" {T}/>
<path d="M6.6 14.2 L14.8 18.3 M17.4 14.2 L9.2 18.3" stroke="{k}" {T}/>''',
    # Université : toque universitaire (plateau, calotte, gland)
    "toque": '''<path d="M12 6 L18.4 9.2 L12 12.4 L5.6 9.2 Z" fill="{k}"/>
<path d="M8.2 11.2 V14.8 Q12 16.8 15.8 14.8 V11.2 L12 13.1 Z" fill="{k}"/>
<path d="M16.8 10 V14.6" stroke="{k}" {T}/><circle cx="16.8" cy="15.4" r="1.1" fill="{k}"/>''',
    # Centre de formation professionnelle : clé plate et marteau croisés
    "outils": '''<path d="M8.2 6.33 A2.3 2.3 0 1 1 6.33 8.2 M10.2 10.2 L17 17" stroke="{k}" {T}/>
<path d="M7 17 L13.6 10.4" stroke="{k}" {T}/><rect x="11.7" y="8.5" width="5.4" height="2.2" rx="0.4" fill="{k}" transform="rotate(45 14.4 9.6)"/>''',
    # Lot Eau (priorité 2, prototypes soumis à validation) : un concept par point d'eau, distinct de la pompe à levier
    # Forage motorisé : un tuyau qui descend dans le sol jusqu'à l'eau. Bande de sol épaisse traversée par le tubage,
    # ondulations d'eau sous le sol, simple tête de forage au-dessus (pas de bloc moteur)
    "forage": '''<rect x="9.8" y="5.6" width="4.4" height="1.8" rx="0.4" fill="{k}"/>
<rect x="5.5" y="9.6" width="13" height="2" fill="{k}"/>
<path d="M10.6 7.4 V16.2 M13.4 7.4 V16.2" stroke="{k}" {T}/>
<path d="M5.8 15.6 q1.1 -1 2.2 0 t2.2 0 M14 15.6 q1.1 -1 2.2 0 t2.2 0 M5.8 18 q1.55 -1 3.1 0 t3.1 0 t3.1 0 t3.1 0" stroke="{k}" {T}/>''',
    # Puits traditionnel : margelle ronde, potence et puisette
    "puits": '''<ellipse cx="12" cy="14.2" rx="5" ry="1.2" stroke="{k}" {T}/><path d="M7 14.2 V17 Q12 19 17 17 V14.2" stroke="{k}" {T}/>
<path d="M8 13.2 V6.4 M16 13.2 V6.4 M7.2 6.4 H16.8 M12 6.4 V8.8" stroke="{k}" {T}/><path d="M10.6 8.8 H13.4 L13 11.2 H11 Z" fill="{k}"/>''',
    # Puits pastoral : margelle du puits, réduite, sous le zébu de profil (signe commun du bétail)
    "puitspastoral": '<ellipse cx="12" cy="15.2" rx="4.6" ry="1" stroke="{k}" {T}/><path d="M7.4 15.2 V17.2 Q12 19 16.6 17.2 V15.2" stroke="{k}" {T}/>' + zebu(0.8, 6.2, 5.5, 12.6),
    # Château d'eau : réservoir à dôme perché sur de longs pieds écartés, contreventés en X (silhouette de tour)
    "chateau": '''<path d="M8.2 9.6 V7.6 Q8.2 5.4 12 5.4 Q15.8 5.4 15.8 7.6 V9.6 Z" fill="{k}"/>
<path d="M9.4 9.6 L7.8 18.4 M14.6 9.6 L16.2 18.4 M9.1 11.6 L15.6 16.8 M14.9 11.6 L8.4 16.8" stroke="{k}" {T}/>''',
    # Borne-fontaine : borne avec robinet (poignée en T) et goutte
    "borne": '''<rect x="6.2" y="8" width="2.6" height="10.4" rx="0.4" fill="{k}"/>
<path d="M8.8 9 H13.6 Q16.6 9 16.6 12 V12.8 H14.4 V12.2 Q14.4 11.4 13.6 11.4 H8.8 Z" fill="{k}"/>
<path d="M11.2 9 V6.8 M9.4 6.6 H13" stroke="{k}" {T}/><path d="M15.5 14.4 q-1.4 1.9 0 3 q1.4 -1.1 0 -3z" fill="{k}"/>''',
    # Latrine publique : lettres « WC » en capitales épaisses, sur le modèle du H de l'hôpital (traits de 2,5,
    # exception au trait de 1,5 décidée par Stéphane) ; pas de pictogrammes homme/femme, illisibles à 16 px
    "latrine": '''<path d="M5.9 7.6 L7.6 16.4 L9.4 10.8 L11.2 16.4 L12.9 7.6" stroke="{k}" stroke-width="2.5" stroke-linejoin="round" fill="none"/>
<path d="M18.2 9.1 A3.1 4.4 0 1 0 18.2 14.9" stroke="{k}" stroke-width="2.5" fill="none"/>''',
    # Lot Déchets (priorité 2 et 3, prototypes soumis à validation) ; la poubelle « bac » (DEC-01 / DEC-03) reste inchangée
    # Bac à ordures : caisson de collecte en trapèze (fond plat, côtés droits inclinés, plus large en haut, aucune
    # courbe), tas de déchets anguleux qui dépasse ; sans crochets (lus comme des anses de marmite). Concept distinct
    # de la poubelle haute à nervures verticales (DEC-01 / DEC-03)
    "benne": '''<path d="M7.8 10.6 L9 8.2 L10.6 9 L12 6.6 L13.6 8.6 L15 7.8 L16.2 10.6 Z" fill="{k}"/>
<path d="M7 10.6 H17 L15.4 17.6 H8.6 Z" stroke="{k}" {T}/>''',
    # Récupération / recyclage informel : symbole universel du recyclage (domaine public, voir docs/sources.md),
    # simplifié en trois flèches disposées en triangle
    "recyclage": '''<path d="M12.9 7.4 L16.1 13.1 M16.2 16.6 H9.4 M6.6 14.9 L10.3 8.8" stroke="{k}" {T}/>
<path d="M17 14.7 L15 13.8 L17.3 12.5 Z M7.6 16.6 L9.4 15.3 L9.4 17.9 Z M11.2 7.2 L11.5 9.4 L9.2 8.1 Z" fill="{k}" stroke="{k}" stroke-width="0.6" stroke-linejoin="round"/>''',
    # Base de collecte : charrette à bras des précollecteurs (caisse, grande roue, brancard, béquille), pas de camion
    "charrette": '''<path d="M10.4 10 Q11.2 7.4 13.2 8.2 Q14.8 6.6 16.4 8 Q17.6 8 17.8 10 Z" fill="{k}"/>
<path d="M9.4 10 H18.4 V13.4 H9.4 Z M9.4 10.6 L5.6 9 M10.4 13.4 V17.6" stroke="{k}" {T}/>
<circle cx="14.4" cy="15.6" r="2.4" fill="{k}"/>''',
    # Lot Transport (priorités 2 et 3, prototypes soumis à validation)
    # Débarcadère : ponton sur pilotis au-dessus de l'eau, un passager debout
    "ponton": '''<circle cx="12" cy="5.9" r="1.3" fill="{k}"/><rect x="11.2" y="7.4" width="1.6" height="2.2" fill="{k}"/>
<rect x="5.6" y="9.6" width="12.8" height="1.8" fill="{k}"/><path d="M7.4 11.4 V15 M12 11.4 V15 M16.6 11.4 V15" stroke="{k}" {T}/>
<path d="M5.8 16.8 q1.05 -1 2.1 0 t2.1 0 t2.1 0 t2.1 0 t2.1 0 t2.1 0" stroke="{k}" {T}/>''',
    # Radier / gué : route en perspective (bords et ligne médiane) qui s'enfonce dans les vagues
    "radier": '''<path d="M8.2 13.4 L10.9 5.8 M15.8 13.4 L13.1 5.8 M12 6.6 V8 M12 9.8 V11.4" stroke="{k}" {T}/>
<path d="M5.8 14.8 q1.05 -1 2.1 0 t2.1 0 t2.1 0 t2.1 0 t2.1 0 t2.1 0 M5.8 17.8 q1.05 -1 2.1 0 t2.1 0 t2.1 0 t2.1 0 t2.1 0 t2.1 0" stroke="{k}" {T}/>''',
    # Poste de contrôle routier : barrière levante rayée (trois segments) sur pivot, plot de signalisation ;
    # neutre, sans symbole policier
    "controle": '''<circle cx="7" cy="10.6" r="1.6" fill="{k}"/><rect x="6.2" y="10.6" width="1.6" height="7.8" fill="{k}"/>
<rect x="8.8" y="9.6" width="2.6" height="2" fill="{k}"/><rect x="12.4" y="9.6" width="2.6" height="2" fill="{k}"/><rect x="16" y="9.6" width="2.4" height="2" fill="{k}"/>
<path d="M13.8 18.4 L15.2 13.8 H16.4 L17.8 18.4 Z" fill="{k}"/>''',
    # Péage : petite pile de pièces vue de côté (« payer pour passer ») au-dessus d'une route en trapèze plein
    "peage": '''<rect x="9.6" y="5.6" width="5.6" height="1.5" rx="0.75" fill="{k}"/><rect x="8.8" y="7.9" width="5.6" height="1.5" rx="0.75" fill="{k}"/>
<rect x="9.4" y="10.2" width="5.6" height="1.5" rx="0.75" fill="{k}"/>
<path d="M10.8 12.6 H13.2 L17.6 18.4 H6.4 Z" fill="{k}"/>''',
    # Aérodrome : avion vu de dessus
    "avion": '''<path d="M12 5.4 Q12.9 5.4 12.9 7 V10.4 L18.4 13.6 V15 L12.9 13.4 V16.2 L14.6 17.4 V18.4 L12 17.7 L9.4 18.4 V17.4 L11.1 16.2 V13.4 L5.6 15 V13.6 L11.1 10.4 V7 Q11.1 5.4 12 5.4 Z" fill="{k}"/>''',
    # Lot Commerce (priorités 2 et 3, prototypes soumis à validation) ; pictogrammes dimensionnés pour tenir aussi dans
    # le losange (statuts informels et variables)
    # Marché périodique : pictogramme du marché (COM-01) réduit, petit calendrier dans le coin inférieur droit ; le
    # montant droit, le bout du comptoir et du sol et le troisième produit sont retirés pour laisser place au calendrier
    "marcheperiodique": '''<path d="M7.04 8.84 L8.12 6.68 H13.88 L14.96 8.84" stroke="{k}" {T}/>
<path d="M7.04 8.84 q0.99 1.44 1.98 0 q0.99 1.44 1.98 0 q0.99 1.44 1.98 0 q0.99 1.44 1.98 0" stroke="{k}" {T}/>
<path d="M7.76 10.3 V15.68 M6.68 15.68 H10.6 M7.76 13.16 H10.6" stroke="{k}" {T}/>
<circle cx="9.27" cy="12" r="0.75" fill="{k}"/><circle cx="11" cy="12" r="0.75" fill="{k}"/>
<rect x="12.9" y="12.7" width="4.2" height="3.4" rx="0.5" stroke="{k}" {T}/><rect x="12.9" y="12.7" width="4.2" height="1.2" fill="{k}"/>
<path d="M13.9 12.5 V11.5 M16.1 12.5 V11.5" stroke="{k}" {T}/>''',
    # Restauration populaire (maquis, chop bar, buka, garba) : marmite fumante à deux anses
    "marmite": '''<path d="M9.6 8.4 q-0.8 -1.2 0 -2.4 M12 8.4 q-0.8 -1.2 0 -2.4 M14.4 8.4 q-0.8 -1.2 0 -2.4 M7.6 10.2 H16.4 M7.6 12.4 H6 M16.4 12.4 H18" stroke="{k}" {T}/>
<path d="M7.6 11.2 H16.4 V14.6 Q16.4 17.8 12 17.8 Q7.6 17.8 7.6 14.6 Z" fill="{k}"/>''',
    # Boutique de quartier (tablier) : table sous un parasol, quelques produits ; distincte de l'auvent du marché
    "tablier": '''<path d="M6 10 Q12 2 18 10 Z" fill="{k}"/>
<path d="M12 10 V14.4 M7.4 14.4 H16.6 M8.4 14.4 V17.6 M15.6 14.4 V17.6" stroke="{k}" {T}/>
<circle cx="8.9" cy="12.6" r="0.8" fill="{k}"/><circle cx="10.5" cy="12.6" r="0.8" fill="{k}"/>
<rect x="13.3" y="11.4" width="2.3" height="2" fill="{k}"/>''',
    # Banque : liasse de deux billets décalés, cercle central du billet, sans symbole de monnaie ; ni colonnes
    # (mairie) ni pièces (péage)
    "billets": '''<path d="M8.4 8.2 H17.4 V13.8" stroke="{k}" {T}/>
<path fill-rule="evenodd" d="M7 10.4 H14.4 Q15.2 10.4 15.2 11.2 V15.2 Q15.2 16 14.4 16 H7 Q6.2 16 6.2 15.2 V11.2 Q6.2 10.4 7 10.4 Z M10.7 11.6 A1.6 1.6 0 1 0 10.7 14.8 A1.6 1.6 0 1 0 10.7 11.6 Z" fill="{k}"/>''',
    # Moulin / décortiqueuse : épi de céréale (mil, sorgho) et roue dentée (la trémie se lisait comme un verre à pied)
    "epiroue": '''<path d="M8.6 9 V17.4" stroke="{k}" {T}/><ellipse cx="8.6" cy="6.8" rx="0.8" ry="1.25" fill="{k}"/>
<ellipse cx="7.3" cy="8.6" rx="0.8" ry="1.3" transform="rotate(-35 7.3 8.6)" fill="{k}"/><ellipse cx="9.8" cy="8.6" rx="0.8" ry="1.3" transform="rotate(35 9.8 8.6)" fill="{k}"/><ellipse cx="7.3" cy="11" rx="0.8" ry="1.3" transform="rotate(-35 7.3 11)" fill="{k}"/><ellipse cx="9.8" cy="11" rx="0.8" ry="1.3" transform="rotate(35 9.8 11)" fill="{k}"/><ellipse cx="7.3" cy="13.4" rx="0.8" ry="1.3" transform="rotate(-35 7.3 13.4)" fill="{k}"/><ellipse cx="9.8" cy="13.4" rx="0.8" ry="1.3" transform="rotate(35 9.8 13.4)" fill="{k}"/>
<path fill-rule="evenodd" d="M17.12 13.69 L18.15 13.73 L18.15 14.87 L17.12 14.91 L16.90 15.43 L17.60 16.20 L16.80 17.00 L16.03 16.30 L15.51 16.52 L15.47 17.55 L14.33 17.55 L14.29 16.52 L13.77 16.30 L13.00 17.00 L12.20 16.20 L12.90 15.43 L12.68 14.91 L11.65 14.87 L11.65 13.73 L12.68 13.69 L12.90 13.17 L12.20 12.40 L13.00 11.60 L13.77 12.30 L14.29 12.08 L14.33 11.05 L15.47 11.05 L15.51 12.08 L16.03 12.30 L16.80 11.60 L17.60 12.40 L16.90 13.17 Z M14.9 13.3 A1 1 0 1 0 14.9 15.3 A1 1 0 1 0 14.9 13.3 Z" fill="{k}"/>''',
    # Fumoir à poisson (four chorkor) : grand poisson posé sur le four, fumée
    "fumoir": '''<path d="M9.6 7 q-0.8 -1 0 -2 M12.4 7 q-0.8 -1 0 -2" stroke="{k}" {T}/>
<ellipse cx="10.8" cy="9.6" rx="3.4" ry="1.6" fill="{k}"/><path d="M13.8 9.6 L16.6 7.9 V11.3 Z" fill="{k}"/>
<rect x="7.6" y="12.2" width="8.8" height="4.8" rx="0.6" stroke="{k}" {T}/><path d="M10.6 17 V15.8 Q12 14.6 13.4 15.8 V17 Z" fill="{k}"/>''',
    # Atelier artisanal : enclume (avec sa bigorne) et étincelles
    "enclume": '''<path d="M9 8.8 L8.2 7.4 M12 8.6 V7 M15 8.8 L15.8 7.4" stroke="{k}" {T}/>
<path d="M6 10.6 H17.6 V12.4 H14.4 V14.4 H16.2 V16.4 H7.8 V14.4 H9.6 V12.4 Q7.4 12.4 6 10.6 Z" fill="{k}"/>''',
    # Lot Agriculture (priorité 2, prototypes soumis à validation). Signe commun du bétail : le zébu de profil (zebu()),
    # aussi sur le puits pastoral (EAU-07) ; le second élément distingue l'objet.
    # Parc à bétail : zébu au-dessus d'une clôture basse (trois piquets, deux lisses), séparée des sabots
    "parcbetail": zebu(0.72, 6.8, 5.9, 13) + '<path d="M8.8 14.9 V17.6 M12 14.9 V17.6 M15.2 14.9 V17.6 M8.2 14.9 H15.8 M8.2 16.8 H15.8" stroke="{k}" {T}/>',
    # Marché à bétail (foirail) : zébu sous l'auvent festonné du marché (COM-01), aplati pour laisser place au zébu
    "marchebetail": '''<path d="M7.4 8.2 L8.6 6.2 H15.4 L16.6 8.2" stroke="{k}" {T}/>
<path d="M7.4 8.2 q1.15 1.4 2.3 0 q1.15 1.4 2.3 0 q1.15 1.4 2.3 0 q1.15 1.4 2.3 0" stroke="{k}" {T}/>''' + zebu(0.66, 7.23, 10.4, 17.2),
    # Magasin de stockage : entrepôt bas et large (toit à faible pente) contenant une pile de trois sacs ; ni grenier,
    # proche de la case ronde, ni épi, utilisé par le moulin COM-07
    "magasin": '''<path d="M5.6 10 L12 6.4 L18.4 10 M6.8 9.6 V18 H17.2 V9.6" stroke="{k}" {T}/>
<path d="M8.9 14.4 H10.9 Q11.5 15.4 11.4 16.5 Q11.4 17.0 10.8 17.0 H9.0 Q8.4 17.0 8.4 16.5 Q8.3 15.4 8.9 14.4 Z M13.1 14.4 H15.1 Q15.7 15.4 15.6 16.5 Q15.6 17.0 15.0 17.0 H13.2 Q12.6 17.0 12.6 16.5 Q12.5 15.4 13.1 14.4 Z M11.0 11.3 H13.0 Q13.6 12.3 13.5 13.4 Q13.5 13.9 12.9 13.9 H11.1 Q10.5 13.9 10.5 13.4 Q10.4 12.3 11.0 11.3 Z" fill="{k}"/>''',
    # Lot Culte, culture et loisirs (priorités 2 et 3, prototypes soumis à validation ; statut formel, carré seul)
    # Site patrimonial : ruines (mur large au sommet brisé de façon irrégulière, percé d'une arche ; un profil qui
    # descend d'un côté se lisait comme la lettre « h ») ; ni monument d'un seul pays, ni bouclier bleu
    # de La Haye ou emblème de l'UNESCO (usages protégés), ni colonnes (mairie)
    "ruines": '''<path fill-rule="evenodd" d="M5.8 17.8 V8 L7 6.8 L8.2 8.6 L9.4 7.8 L10.6 10 L12 9.2 L13.4 10.4 L14.6 8.4 L15.8 9.4 L17 7.6 L18.2 8.8 V17.8 Z M9.8 17.8 V14.8 Q9.8 12.6 12 12.6 Q14.2 12.6 14.2 14.8 V17.8 Z" fill="{k}"/>''',
    # Terrain de football : terrain vu de dessus (ligne médiane, rond central, surfaces de réparation)
    "football": '''<rect x="5.8" y="7.4" width="12.4" height="9.2" rx="0.6" stroke="{k}" {T}/>
<path d="M12 7.4 V16.6 M5.8 10.2 H7.8 V13.8 H5.8 M18.2 10.2 H16.2 V13.8 H18.2" stroke="{k}" {T}/><circle cx="12" cy="12" r="1.8" stroke="{k}" {T}/>''',
    # Centre culturel / foyer des jeunes : tambour cylindrique à cordage (dundun, tambour d'aisselle ou de fête) et deux
    # baguettes ; ni personnages (préscolaire), ni arbre (palabres). Le djembé en coupe se lisait comme un masque
    "tambour": '''<path d="M8.6 5.8 L11.4 9 M15.4 5.8 L12.6 9" stroke="{k}" {T}/>
<ellipse cx="12" cy="10.6" rx="4.8" ry="1.4" stroke="{k}" {T}/>
<path d="M7.2 10.8 V16.2 Q12 18.6 16.8 16.2 V10.8 M8.8 13 L10.4 15.8 L12 13 L13.6 15.8 L15.2 13" stroke="{k}" {T}/>''',
    # Lot Administration et gouvernance (priorité 2, prototypes soumis à validation ; statut formel, carré seul)
    # Préfecture / sous-préfecture : tampon administratif (cachet) et sa trace ; ni fronton ni colonnes (mairie), ni
    # bâtiment avec drapeau (école EDU-01)
    "prefecture": '''<circle cx="12" cy="7" r="1.7" fill="{k}"/><rect x="11" y="8" width="2" height="2.8" fill="{k}"/>
<path d="M7.6 13.6 L8.6 10.6 H15.4 L16.4 13.6 Z" fill="{k}"/><rect x="7" y="14" width="10" height="1.4" rx="0.4" fill="{k}"/>
<path d="M7 17.8 H17" stroke="{k}" {T}/>''',
    # Police / gendarmerie : casquette à visière (calot avec insigne rond évidé, bandeau, visière), sans arme ni geste
    "police": '''<path fill-rule="evenodd" d="M5.8 9.4 Q12 4.6 18.2 9.4 L16.6 12.2 H7.4 Z M10.9 9.6 A1.1 1.1 0 1 0 13.1 9.6 A1.1 1.1 0 1 0 10.9 9.6 Z" fill="{k}"/>
<path d="M7.6 12.4 V14.4 H16.4 V12.4 M7.2 15.6 Q12 18.6 16.8 15.6" stroke="{k}" {T}/>''',
    # Poste frontière : ligne de frontière oblique en tirets et points (convention cartographique), traversée par une
    # double flèche ; distinct du poste de contrôle routier (barrière). Écartées : la borne seule (lue comme une colonne
    # d'amarrage) et la ligne verticale (la flèche formait une croix)
    "frontiere": '''<path d="M15.17 5.87 L14.25 7.64 M9.75 16.36 L8.83 18.13 M6 12 H18 M8 10 L6 12 L8 14 M16 10 L18 12 L16 14" stroke="{k}" {T}/>
<circle cx="13.24" cy="9.6" r="0.8" fill="{k}"/><circle cx="10.76" cy="14.4" r="0.8" fill="{k}"/>''',
    # Lot Foncier et habitat (priorités 2 et 3, prototypes soumis à validation ; statut formel, carré seul)
    # Village : groupe d'habitations en silhouette (maison à pignon au fond, deux cases rondes à toit conique débordant
    # devant), portes évidées, sur un même sol
    "village": '''<path fill-rule="evenodd" d="M9 9.8 L12 6.6 L15 9.8 H14.4 V11.6 H9.6 V9.8 Z" fill="{k}"/>
<path fill-rule="evenodd" d="M5.4 13.4 L8.2 10.2 L11 13.4 H10.2 V17 H6.2 V13.4 Z M7.6 17 V15 H8.8 V17 Z M13 13.4 L15.8 10.2 L18.6 13.4 H17.8 V17 H13.8 V13.4 Z M15.2 17 V15 H16.4 V17 Z" fill="{k}"/>
<path d="M5.6 18.2 H18.4" stroke="{k}" {T}/>''',
    # Campement : une seule case ronde (toit conique débordant, porte évidée) à côté d'une jeune pousse à deux feuilles
    # (culture) ; hameau agricole rattaché à un village
    "campement": '''<path fill-rule="evenodd" d="M5.4 12 L9.2 7.4 L13 12 H12 V17.4 H6.4 V12 Z M8.4 17.4 V14.6 H10 V17.4 Z" fill="{k}"/>
<path d="M15.6 17.6 V13.8" stroke="{k}" {T}/><path d="M15.6 14.8 Q13.2 14.8 13 12.4 Q15.4 12.4 15.6 14.8 Z M15.6 13.8 Q15.8 11.2 18.3 11 Q18.3 13.6 15.6 13.8 Z" fill="{k}"/>''',
    # Borne de lotissement / géodésique : borne en béton vue de trois quarts (face avant, côté, sommet plat marqué d'un
    # point de repère), posée sur une limite de parcelle (sol continu au pied, tirets de part et d'autre)
    "bornelot": '''<path fill-rule="evenodd" d="M8.6 9.4 L10.4 7.2 H15.8 L14 9.4 Z M11.45 8.3 A0.75 0.75 0 1 0 12.95 8.3 A0.75 0.75 0 1 0 11.45 8.3 Z" fill="{k}"/>
<rect x="8.6" y="10.2" width="5.2" height="6.2" fill="{k}"/><path d="M14.6 10 L16.4 7.8 V14.2 L14.6 16.4 Z" fill="{k}"/>
<path d="M7.4 17.6 H16.6 M5.8 17.6 H6 M18 17.6 H18.2" stroke="{k}" {T}/>''',
    # Borne, variante de face (point de repère près du sommet) : hors PICTO_DE et hors sorties QGIS, écrite dans
    # docs/variantes/ (option --variantes) pour le test de reconnaissance, à comparer à « bornelot »
    "bornelot_face": '''<path fill-rule="evenodd" d="M9.2 7.8 H14.8 L15.2 16.4 H8.8 Z M11 10 A1 1 0 1 0 13 10 A1 1 0 1 0 11 10 Z" fill="{k}"/>
<path d="M7.4 17.6 H16.6 M5.8 17.6 H6 M18 17.6 H18.2" stroke="{k}" {T}/>''',
    # Logement abandonné : maison au toit crevé, ouverture condamnée par deux planches en croix ; ni sacs (magasin
    # AGR-05), ni arche (ruines CUL-05)
    "abandonne": '''<path d="M5.8 11.2 L12 6 L13.4 7.2 M15 8.5 L18.2 11.2 M7 10.6 V18 H17 V10.6 M9.4 12.6 L14.6 16.8 M14.6 12.6 L9.4 16.8" stroke="{k}" {T}/>''',
    # Cour commune (cour, compound) : plan vu de dessus, pièces en anneau (cloisons évidées) autour d'une cour ouverte
    # par une entrée ; un point central se lisait comme un trou de serrure
    "cour": '''<path fill-rule="evenodd" d="M5.8 5.8 H18.2 V18.2 H13.2 V14.6 H14.6 V9.4 H9.4 V14.6 H10.8 V18.2 H5.8 Z M9.4 5.8 H10.2 V9.4 H9.4 Z M13.8 5.8 H14.6 V9.4 H13.8 Z M5.8 13 H9.4 V13.8 H5.8 Z M14.6 13 H18.2 V13.8 H14.6 Z" fill="{k}"/>''',
    # Lot Énergie et télécoms (priorités 2 et 3, prototypes soumis à validation ; ENE-04 en deux versions, dimensionné
    # pour le losange)
    # Transformateur : cabine pleine, éclair évidé, deux traversées isolantes à tête ronde sur le toit
    "transfo": '''<path fill-rule="evenodd" d="M7.4 10.6 H16.6 V17.8 H7.4 Z M12.9 11.6 L10.2 14.9 H11.9 L11.1 17 L13.8 13.7 H12.1 Z" fill="{k}"/>
<path d="M9.8 10 V8.6 M14.2 10 V8.6" stroke="{k}" {T}/><circle cx="9.8" cy="7.4" r="1.2" fill="{k}"/><circle cx="14.2" cy="7.4" r="1.2" fill="{k}"/>''',
    # Mini-réseau solaire : soleil (disque plein, sans rayons : des rayons courts au trait de 1,5 se lisaient comme une
    # empreinte de patte) au-dessus d'un panneau incliné (cellules évidées) sur un pied
    "solaire": '''<circle cx="7.8" cy="7.6" r="2.2" fill="{k}"/>
<path d="M8.40 16.00 L9.30 13.48 L11.69 13.48 L10.79 16.00 Z M9.50 12.92 L10.40 10.40 L12.79 10.40 L11.89 12.92 Z M11.35 16.00 L12.25 13.48 L14.35 13.48 L13.45 16.00 Z M12.45 12.92 L13.35 10.40 L15.45 10.40 L14.55 12.92 Z M14.01 16.00 L14.91 13.48 L17.30 13.48 L16.40 16.00 Z M15.11 12.92 L16.01 10.40 L18.40 10.40 L17.50 12.92 Z" fill="{k}"/>
<path d="M13.4 16 V18 M10.8 18.2 H16" stroke="{k}" {T}/>''',
    # Antenne relais : pylône en A, deux entretoises, ondes de part et d'autre du sommet
    "antenne": '''<path d="M9.4 18 L12 8.4 L14.6 18 M10.4 14.4 H13.6 M9.9 16.4 L13.6 14.4" stroke="{k}" {T}/><circle cx="12" cy="7.4" r="1.2" fill="{k}"/>
<path d="M9.4 5.8 Q7.9 7.5 9.4 9.2 M14.6 5.8 Q16.1 7.5 14.6 9.2 M7.2 5.2 Q4.9 7.7 7.2 10.2 M16.8 5.2 Q19.1 7.7 16.8 10.2" stroke="{k}" {T}/>''',
    # Kiosque de recharge : batterie couchée (borne positive) avec éclair plein ; tient dans le losange
    "recharge": '''<rect x="6.6" y="9.2" width="9.8" height="5.6" rx="1" stroke="{k}" {T}/><path d="M17.8 11 V13" stroke="{k}" {T}/>
<path d="M12.4 9.9 L9.8 12.4 H11.5 L10.6 14.1 L13.2 11.6 H11.5 Z" fill="{k}"/>''',
    # Station de taxi-moto, version simplifiée (roues en contour, cadre, guidon, tête du pilote) : à tester au prochain
    # tour à côté de « taximoto ». Volontairement absente de PICTO_DE : elle ne remplace pas TRA-03 avant le test.
    "taximoto_simple": '''<circle cx="8.4" cy="14.8" r="2" stroke="{k}" {T}/><circle cx="15.6" cy="14.8" r="2" stroke="{k}" {T}/>
<path d="M8.4 14.8 L10.8 11.8 H13.6 L15.6 14.8 M13.6 11.8 L14.6 9.8" stroke="{k}" {T}/><circle cx="11.4" cy="9.2" r="1.5" fill="{k}"/>''',
    # Feu de brousse : flamme sur herbes
    "feu": '''<path d="M12 5.2 Q16.8 9.6 15.6 14 Q14.6 17.4 12 17.4 Q9.4 17.4 8.4 14 Q7.6 10.8 10.2 8.4 Q10.4 10.8 11.6 11.6 Q11 8.4 12 5.2 Z" fill="{k}"/>
<path d="M5.6 18.4 L6.6 16.4 L7.4 18.4 M16.6 18.4 L17.4 16.4 L18.4 18.4" stroke="{k}" {T}/>''',
}

# Correspondance objet de la nomenclature -> pictogramme (les paires partagent le même pictogramme)
PICTO_DE = {
    "Centre de santé":"sante", "Tradipraticien":"tradi", "École primaire":"ecole", "Pompe à motricité humaine":"pompe",
    "Point de précollecte":"bac", "Centre de transit / groupage":"bac", "Dépôt sauvage d'ordures":"depot",
    "Gare routière":"gbaka", "Gare de transport collectif informel":"gbakabagages", "Station de taxi-moto":"taximoto",
    "Station-service":"carburant", "Vente informelle de carburant":"carburant", "Marché":"marche",
    "Agent de mobile money":"mobilemoney", "Site de débarquement de pêche":"peche", "Mosquée":"mosquee",
    "Église":"eglise", "Lieu sacré traditionnel":"sacre", "Chefferie":"chefferie", "Arbre à palabres":"palabres",
    "Mairie":"mairie", "Site d'orpaillage":"orpaillage", "Ravinement / érosion":"ravine", "Feu de brousse":"feu",
    # Lot Santé (priorité 2)
    "Hôpital":"hopital", "Maternité":"maternite", "Pharmacie":"medicament",
    "Vente informelle de médicaments":"medicament", "Case de santé communautaire":"casesante",
    # Lot Éducation (priorité 2)
    "Préscolaire":"prescolaire", "Collège / lycée":"livre", "École coranique":"coran", "Université":"toque",
    "Centre de formation professionnelle":"outils",
    # Lot Eau (priorité 2)
    "Forage motorisé":"forage", "Puits traditionnel":"puits", "Château d'eau":"chateau", "Borne-fontaine":"borne",
    "Latrine publique":"latrine", "Puits pastoral":"puitspastoral",
    # Lot Déchets (priorités 2 et 3)
    "Bac à ordures":"benne", "Récupération / recyclage informel":"recyclage",
    "Base de collecte par charrette / tricycle":"charrette",
    # Lot Transport (priorités 2 et 3)
    "Débarcadère":"ponton", "Radier / gué":"radier", "Poste de contrôle routier":"controle", "Péage":"peage",
    "Aérodrome":"avion",
    # Lot Commerce (priorités 2 et 3)
    "Marché périodique":"marcheperiodique", "Restauration populaire":"marmite", "Boutique de quartier":"tablier",
    "Banque":"billets", "Moulin / décortiqueuse":"epiroue", "Fumoir à poisson":"fumoir", "Atelier artisanal":"enclume",
    "Parc à bétail":"parcbetail", "Marché à bétail":"marchebetail", "Magasin de stockage":"magasin",
    "Site patrimonial":"ruines", "Terrain de football":"football", "Centre culturel / foyer des jeunes":"tambour",
    "Préfecture / sous-préfecture":"prefecture", "Police / gendarmerie":"police", "Poste frontière":"frontiere",
    "Village":"village", "Campement":"campement", "Borne de lotissement / géodésique":"bornelot",
    "Logement abandonné":"abandonne", "Cour commune":"cour",
    "Transformateur électrique":"transfo", "Mini-réseau solaire":"solaire", "Antenne relais":"antenne",
    "Kiosque de recharge":"recharge",
}
STATUTS = {"Formel":"formel", "Coutumier":"coutumier", "Informel":"informel", "Risque":"risque"}
# Statut « Variable (deux versions) » : une icône par version, même pictogramme, code suffixé (EDU03F, EDU03I)
VERSIONS = {"Variable (deux versions)": (("F", "formel"), ("I", "informel"))}
NOMS_VERSIONS = {"F": "version formelle", "I": "version informelle"}

def code_nomenclature(code):
    """Code d'une icône -> (code de sa ligne de nomenclature sans tiret, suffixe de version ou "")."""
    return (code[:-1], code[-1]) if code[-1].isalpha() else (code, "")

def libelle(objet, code):
    """Nom affiché d'une icône : l'objet, suivi de la version pour les statuts variables."""
    v = code_nomenclature(code)[1]
    return f"{objet} ({NOMS_VERSIONS[v]})" if v else objet

def retenu(ligne, i, priorite, famille):
    """Sélection d'une ligne : par famille (toutes priorités, pour les lots de dessin), par priorité,
    ou toutes les lignes si priorite vaut None (sorties QGIS : toutes les icônes dessinées)."""
    if famille:
        return str(ligne[i["ID"]]).startswith(f"{famille}-")
    return priorite is None or ligne[i["Priorité"]] == priorite

def lire_nomenclature(chemin, priorite=1, famille=None):
    """Lit la nomenclature Excel et renvoie [(code, objet, pictogramme, statut, bloc)] pour la priorité demandée,
    pour toute une famille (ex. « SAN ») si famille est donnée, ou pour tous les objets dessinés si priorite=None."""
    from openpyxl import load_workbook
    ws = load_workbook(chemin, read_only=True)["Nomenclature"]
    tete = [c.value for c in next(ws.iter_rows(max_row=1))]
    i = {n: tete.index(n) for n in ("ID", "Objet (FR)", "Statut (forme)", "Priorité", "Bloc de test")}
    out = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if retenu(r, i, priorite, famille) and r[i["Objet (FR)"]] in PICTO_DE:
            code, objet, statut = r[i["ID"]].replace("-", ""), r[i["Objet (FR)"]], r[i["Statut (forme)"]]
            versions = VERSIONS[statut] if statut in VERSIONS else (("", STATUTS[statut]),)
            for suffixe, forme in versions:
                out.append((code + suffixe, objet, PICTO_DE[objet], forme, r[i["Bloc de test"]]))
    return out

NOMENCLATURE = Path(os.environ.get("NOMENCLATURE", RACINE / "data" / "nomenclature_icones_afrique_ouest.xlsx"))
ICONES = lire_nomenclature(NOMENCLATURE)

@functools.lru_cache(maxsize=None)
def domaines(chemin=NOMENCLATURE):
    """Code sans tiret -> libellé de la colonne « Domaine (couleur) » de la nomenclature."""
    from openpyxl import load_workbook
    ws = load_workbook(chemin, read_only=True)["Nomenclature"]
    tete = [c.value for c in next(ws.iter_rows(max_row=1))]
    i, j = tete.index("ID"), tete.index("Domaine (couleur)")
    return {r[i].replace("-", ""): r[j] for r in ws.iter_rows(min_row=2, values_only=True) if r[i]}

def couleur(code):
    """Couleur de fond d'une icône, d'après le domaine de sa ligne de nomenclature (jaune pour le domaine risque)."""
    d = domaines()[code_nomenclature(code)[0]]
    if d == DOMAINE_RISQUE:
        return JAUNE_RISQUE
    if d not in DOMAINES:
        raise KeyError(f"Domaine « {d} » ({code}) absent de DOMAINES dans gen.py")
    return DOMAINES[d]

ICONE_PONCTUELLE = "Icône ponctuelle"  # les autres types (lignes, trames) relèvent d'un module à venir

def non_dessines(chemin=NOMENCLATURE, priorite=1, famille=None, ponctuels=True):
    """Objets de la priorité (ou de la famille) demandée qui n'ont pas encore de pictogramme. ponctuels=True :
    icônes ponctuelles à dessiner ; ponctuels=False : objets linéaires ou surfaciques (module de lignes et trames)."""
    from openpyxl import load_workbook
    ws = load_workbook(chemin, read_only=True)["Nomenclature"]
    tete = [c.value for c in next(ws.iter_rows(max_row=1))]
    i = {n: tete.index(n) for n in ("ID", "Objet (FR)", "Priorité", "Type de symbole")}
    return [r[i["Objet (FR)"]] for r in ws.iter_rows(min_row=2, values_only=True)
            if retenu(r, i, priorite, famille) and r[i["Objet (FR)"]] not in PICTO_DE
            and (r[i["Type de symbole"]] == ICONE_PONCTUELLE) == ponctuels]

def svg(corps, titre):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">'
            f'<title>{titre}</title>{corps}</svg>\n')

# Version QGIS : seule la couleur réglable passe par param(fill), la valeur par défaut suit la charte.
# Le liseré, le pictogramme blanc et tout le triangle de risque restent fixes (voir docs/decisions.md).
QGIS_SVG = RACINE / "qgis" / "collections" / "icones_ao" / "svg"

def param(c):
    """Couleur réglable dans QGIS (param(fill)), avec la couleur de la charte par défaut."""
    return f"param(fill) {c}"

# Halo du pictogramme monochrome : sans fond, le pictogramme noir se fond dans les trames (hachures, grilles, motifs) ;
# un halo blanc de HALO unités de la grille 24 l'en sépare. Il est dessiné sous le pictogramme, par une copie de chaque
# élément tracé dans la couleur du pictogramme : aplat bordé d'un trait de 2 x HALO, trait élargi de 2 x HALO (1,5 -> 4,5,
# lettres 2,5 -> 5,5). En version QGIS, sa couleur est réglable par param(outline) (blanc par défaut). Les éléments
# d'une autre couleur (trait gris de COM-04, intérieur à la forme) n'ont pas de halo.
HALO = 1.5
ELEMENT = re.compile(r"<(path|rect|circle|ellipse|polygon|line|polyline)\b[^>]*/>")

def halo(picto, k, couleur_halo):
    """Copie du pictogramme (couleur k) en couleur_halo, élargie de HALO de chaque côté, dans un groupe id="halo"."""
    def elargir(m):
        el = m.group(0)
        if f'"{k}"' not in el:
            return ""
        el = re.sub(r'\s(stroke-opacity|fill-opacity|opacity)="[^"]*"', "", el)
        if f'stroke="{k}"' in el:
            w = float(re.search(r'stroke-width="([\d.]+)"', el).group(1)) if "stroke-width" in el else 1.0
            el = re.sub(r'\sstroke-width="[\d.]+"', "", el)
            el = el.replace("/>", f' stroke-width="{w + 2 * HALO:g}"/>', 1)
        else:
            el = el.replace("/>", f' stroke="{k}" stroke-width="{2 * HALO:g}"/>', 1)
        for att in ("stroke-linecap", "stroke-linejoin"):   # arrondis, sans doublon d'attribut (refusé par Qt6)
            if att not in el:
                el = el.replace("/>", f' {att}="round"/>', 1)
        return el.replace(f'"{k}"', f'"{couleur_halo}"')
    return f'<g id="halo">{ELEMENT.sub(elargir, picto)}</g>'

def contenus(code, nom, statut, parametrable=False):
    """Texte SVG des deux versions d'une icône : (avec fond, monochrome). parametrable=True produit la version
    QGIS : fond (version colorée) et pictogramme (version monochrome) en param(fill), sauf pour les risques ; halo de
    la version monochrome en param(outline)."""
    p = PICTOS[nom].replace("{T}", TRAIT)
    blanc = p.replace("{k}", NOIR if statut == "risque" else BLANC)
    if statut in AJUSTE:
        blanc = f'<g transform="{AJUSTE[statut]}">{blanc}</g>'
    c = couleur(code)
    if parametrable and statut != "risque":
        c = param(c)
    fond = FONDS[statut](c)
    noir = param(NOIR) if parametrable else NOIR
    mono = p.replace("{k}", noir)
    mono = halo(mono, noir, f"param(outline) {BLANC}" if parametrable else BLANC) + mono
    return svg(fond + blanc, f"{code} {nom} ({statut})"), svg(mono, f"{code} {nom}")

def verifier_cles_uniques(chemin=None, noms=("PICTOS", "PICTO_DE")):
    """Arrête le script si l'un des dictionnaires nommés (par défaut PICTOS et PICTO_DE de ce fichier) contient une clé
    en double : un dictionnaire Python garde silencieusement la dernière valeur, ce qui remplacerait un pictogramme ou
    un symbole existant sans erreur. Utilisé aussi par lignes_trames.py pour ses motifs et symboles."""
    import ast
    for n in ast.walk(ast.parse(Path(chemin or __file__).read_text(encoding="utf-8"))):
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Dict):
            nom = getattr(n.targets[0], "id", "")
            if nom in noms:
                cles = [k.value for k in n.value.keys if isinstance(k, ast.Constant)]
                doubles = sorted({c for c in cles if cles.count(c) > 1})
                if doubles:
                    raise SystemExit(f"Clés en double dans {nom} : {', '.join(doubles)}")

verifier_cles_uniques()

# Variantes à tester auprès d'usagers, hors PICTO_DE et hors sorties QGIS : (code, objet, pictogramme, statut, bloc).
# Le pictogramme d'une variante est nommé <pictogramme retenu>_<suffixe> (ex. bornelot_face pour bornelot)
VARIANTES = [("FON05", "Borne de lotissement / géodésique", "bornelot_face", "formel", None)]
VARIANTES_DOSSIER = RACINE / "docs" / "variantes"

def fichier_svg(code, suffixe=""):
    """Nom du fichier SVG d'une icône : le code seul (ex. TRA02.svg, AGR03I.svg), pour que le nom reste stable quand le
    dessin change ; une variante garde un suffixe (ex. FON05_face.svg), pour ne pas prendre le nom de l'icône retenue."""
    return f"{code}_{suffixe}.svg" if suffixe else f"{code}.svg"

def suffixe_variante(objet, nom):
    """Suffixe du fichier d'une variante : son pictogramme moins le pictogramme retenu (bornelot_face -> face)."""
    retenu = PICTO_DE[objet]
    assert nom.startswith(retenu + "_"), f"variante {nom} : son nom doit commencer par {retenu}_"
    return nom[len(retenu) + 1:]

def generer(dossier=RACINE / "svg", icones=None, parametrable=False, variantes=False):
    """Écrit les deux versions de chaque icône (voir contenus), sous le nom donné par fichier_svg."""
    icones = ICONES if icones is None else icones
    os.makedirs(f"{dossier}/avec-fond", exist_ok=True)
    os.makedirs(f"{dossier}/monochrome", exist_ok=True)
    for code, objet, nom, statut, bloc in icones:
        avec_fond, monochrome = contenus(code, nom, statut, parametrable)
        fichier = fichier_svg(code, suffixe_variante(objet, nom) if variantes else "")
        with open(f"{dossier}/avec-fond/{fichier}", "w", encoding="utf-8", newline="\n") as f:
            f.write(avec_fond)
        with open(f"{dossier}/monochrome/{fichier}", "w", encoding="utf-8", newline="\n") as f:
            f.write(monochrome)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Génère les SVG depuis la nomenclature")
    ap.add_argument("--priorite", type=int, help="défaut : 1 pour svg/, toutes les icônes dessinées avec --qgis")
    ap.add_argument("--famille", help="toute une famille, toutes priorités (ex. SAN), pour un lot de dessin")
    ap.add_argument("--qgis", action="store_true", help="SVG paramétrables pour QGIS dans qgis/collections/")
    ap.add_argument("--variantes", action="store_true", help="variantes à tester (VARIANTES) dans docs/variantes/")
    a = ap.parse_args()
    if a.variantes:
        generer(VARIANTES_DOSSIER, icones=VARIANTES, variantes=True)
        print(f"{len(VARIANTES)} variante(s) générée(s) dans {VARIANTES_DOSSIER.relative_to(RACINE).as_posix()}/")
        raise SystemExit
    if a.priorite is None and not a.famille and not a.qgis:
        a.priorite = 1
    ic = lire_nomenclature(NOMENCLATURE, a.priorite, a.famille)
    if a.qgis:
        generer(QGIS_SVG, icones=ic, parametrable=True)
        print(f"{len(ic)} icônes paramétrables générées dans {QGIS_SVG.relative_to(RACINE).as_posix()}/")
    else:
        generer(icones=ic)
        print(f"{len(ic)} icônes générées dans svg/")
    manque = non_dessines(NOMENCLATURE, a.priorite, a.famille)
    lignes = non_dessines(NOMENCLATURE, a.priorite, a.famille, ponctuels=False)
    detail = a.famille or a.priorite is not None
    quoi = (f"de la famille {a.famille}" if a.famille else f"de priorité {a.priorite}") if detail else "de la nomenclature"
    if manque:
        print(f"{len(manque)} icônes ponctuelles {quoi} sans pictogramme" + (" : " + ", ".join(manque) if detail else ""))
    if lignes:
        print(f"{len(lignes)} objets linéaires ou surfaciques {quoi}, pour le module de lignes et trames"
              + (" : " + ", ".join(lignes) if detail else ""))
