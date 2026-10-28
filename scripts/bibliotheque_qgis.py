"""Bibliothèque de symboles pour le gestionnaire de styles de QGIS (Style Manager), générée depuis la nomenclature.

Écrit qgis/collections/icones_ao/symbol/icones_ao.xml : deux symboles par objet dessiné, nommés d'après la
colonne « Objet (FR) » suivie du code entre parenthèses : « Centre de santé (SAN-01) » (version en couleur) et
« Centre de santé (SAN-01) mono » (version monochrome) ; pour les objets en deux versions, l'adjectif accordé avant le
code : « Atelier artisanal formel (COM-09-F) », « École coranique informelle (EDU-03-I) mono ». Le code est dans le
nom, pas en étiquette : la liste des groupes du sélecteur de symbole reste courte, et la recherche du sélecteur trouve
le code dans le nom. Le nom mono commence par le nom en couleur : le sélecteur range ainsi la version en couleur
juste avant la monochrome sous QGIS 3.44 comme sous 4.0 (avec « (SAN-01, monochrome) », 3.44 rangeait la monochrome
en premier, sa comparaison de textes plaçant la virgule avant la parenthèse fermante).
Noms courts (2026-10-10) : le sélecteur coupe un nom au-delà de 3 lignes ; « mono » plutôt que « monochrome », et
« Moulin-décortiqueuse » (NOMS_COURTS), gardent les 194 noms sur 3 lignes au plus sous QGIS 3.44 (mesure :
scripts/mesurer_noms.py, contrôlée par scripts/tester_extension.py).
Étiquettes (choix du 2026-10-07, docs/decisions.md), préfixées par leur catégorie pour former des blocs dans la liste
du sélecteur : « Domaine : Santé » (« Domaine : Risque » pour le domaine de risque), « Statut : Formel » (icônes
ponctuelles seulement, risques compris : « Statut : Risque »), « Type : avec fond » ou « Type : monochrome » pour les
icônes, « Type : couleur » ou « Type : monochrome » pour les lignes et les surfaces. Trois étiquettes par icône
ponctuelle, deux par ligne ou surface. Ni étiquette de validation ni étiquette de géométrie : le sélecteur ne montre
déjà que les symboles du type de la couche.
Les SVG paramétrables sont intégrés (base64) : la bibliothèque s'importe seule, sans configurer de chemin SVG, et la
couleur reste réglable (param(fill)). Les objets linéaires et surfaciques du module de lignes et trames
(lignes_trames.py) y figurent aussi, en symboles de ligne et de remplissage (couleur et monochrome), avec leurs motifs
intégrés.
Format calqué sur un export du Style Manager de QGIS 3.44 (<qgis_style version="2">).

Usage : python scripts/bibliotheque_qgis.py [--priorite N]
Par défaut, toutes les icônes dessinées sont incluses, quelle que soit leur priorité.
Dépendance : openpyxl >= 3.1 (Python >= 3.9), via gen.py. Décisions QGIS dans docs/decisions.md.
"""
import argparse, os
import xml.etree.ElementTree as ET
from gen import (RACINE, NOMENCLATURE, NOIR, DOMAINE_RISQUE, lire_nomenclature, contenus, code_nomenclature,
                 couleur)
from qml import COLLECTION, TAILLE, TAILLE_RISQUE, TAILLE_MONO, JAUNE_RISQUE, svg_marker, symbole, identifiant, integre

SORTIE = COLLECTION / "symbol" / "icones_ao.xml"
RISQUE = "Risque"         # domaine de risque (« Risque (jaune ISO) » dans la nomenclature), même mot que le statut
AVEC_FOND, MONOCHROME, COULEUR = "avec fond", "monochrome", "couleur"   # types
DOMAINE, STATUT, TYPE = "Domaine", "Statut", "Type"                     # catégories, préfixes des étiquettes
MONO = "mono"             # fin du nom de la version monochrome (l'étiquette reste « Type : monochrome »)
ADJECTIFS = {"F": "formel", "I": "informel"}       # versions des objets au statut « Variable (deux versions) »
# Genre du nom des objets en deux versions, pour l'accord de l'adjectif : absent de la nomenclature. Un nouvel objet en
# deux versions arrête la génération tant que son genre n'est pas ajouté ici. Moulin / décortiqueuse : accord au
# premier nom.
GENRES = {"École coranique": "f", "Marché périodique": "m", "Restauration populaire": "f", "Moulin / décortiqueuse": "m",
          "Atelier artisanal": "m", "Parc à bétail": "m", "Marché à bétail": "m", "Kiosque de recharge": "m"}
# Noms d'objets raccourcis dans les noms de symboles (exception du 2026-10-10) : « Moulin / décortiqueuse informel
# (COM-07-I) mono » tenait sur 4 lignes dans le sélecteur de QGIS 3.44, 3 avec le trait d'union. Nomenclature inchangée.
NOMS_COURTS = {"Moulin / décortiqueuse": "Moulin-décortiqueuse"}

def colonnes(chemin=NOMENCLATURE):
    """Code sans tiret -> {ID, Domaine (couleur), Statut (forme)}, lus dans la nomenclature."""
    from openpyxl import load_workbook
    ws = load_workbook(chemin, read_only=True)["Nomenclature"]
    tete = [c.value for c in next(ws.iter_rows(max_row=1))]
    i = {n: tete.index(n) for n in ("ID", "Domaine (couleur)", "Statut (forme)")}
    return {r[i["ID"]].replace("-", ""): {n: r[j] for n, j in i.items()}
            for r in ws.iter_rows(min_row=2, values_only=True) if r[i["ID"]]}

def etiquette(texte):
    """QGIS sépare les étiquettes par des virgules : « Éducation, culte et culture » -> « Éducation / culte et culture »."""
    return str(texte).replace(", ", " / ").replace(",", " /")

def prefixee(categorie, valeur):
    """Étiquette préfixée par sa catégorie : « Domaine : Santé », « Statut : Formel », « Type : monochrome »."""
    return f"{categorie} : {valeur}"

def etiquette_domaine(texte):
    """« Domaine : <domaine> », « Domaine : Risque » pour le domaine de risque (« Risque (jaune ISO) »)."""
    return prefixee(DOMAINE, RISQUE if texte == DOMAINE_RISQUE else etiquette(texte))

def nom_symbole(objet, ident, version="", monochrome=False):
    """« Objet (code) », « Objet (code) mono » ; version F ou I d'un objet en deux versions : « Objet formel (code) »,
    adjectif accordé (« École coranique informelle (EDU-03-I) mono »)."""
    nom = NOMS_COURTS.get(objet, objet)
    if version:
        if objet not in GENRES:
            raise KeyError(f"genre de « {objet} » (objet en deux versions) à ajouter dans GENRES")
        nom += f" {ADJECTIFS[version]}{'le' if GENRES[objet] == 'f' else ''}"
    nom = f"{nom} ({ident})"
    return f"{nom} {MONO}" if monochrome else nom

def bibliotheque(icones, infos):
    racine = ET.Element("qgis_style", version="2")
    symboles = ET.SubElement(racine, "symbols")
    for code, objet, nom, statut, bloc in icones:
        avec_fond, monochrome = contenus(code, nom, statut, parametrable=True)
        ligne = infos[code_nomenclature(code)[0]]
        # Statut de la version dessinée (Formel, Informel...), y compris pour les statuts variables
        ids = {code_nomenclature(code)[0]: ligne["ID"]}
        tags = [etiquette_domaine(ligne["Domaine (couleur)"]), prefixee(STATUT, statut.capitalize())]
        ident, v = identifiant(code, ids), code_nomenclature(code)[1]
        couleur_fond = JAUNE_RISQUE if statut == "risque" else couleur(code)
        taille = TAILLE_RISQUE if statut == "risque" else TAILLE
        # Monochrome : le pictogramme de risque n'est pas réduit dans un triangle, même taille pour tous
        for nom, svg, c, t, version in ((nom_symbole(objet, ident, v), avec_fond, couleur_fond, taille, AVEC_FOND),
                                        (nom_symbole(objet, ident, v, True), monochrome, NOIR, TAILLE_MONO, MONOCHROME)):
            s = symbole(symboles, nom, "SvgMarker", svg_marker(integre(svg), c, t))
            s.set("tags", ",".join(tags + [prefixee(TYPE, version)]))
    # Lignes et surfaces (module de lignes et trames)
    import lignes_trames as lt
    for geometrie in ("ligne", "surface"):
        for ident, objet, code in lt.objets(geometrie):
            tags = [etiquette_domaine(infos[code]["Domaine (couleur)"])]
            for mono, version in ((False, COULEUR), (True, MONOCHROME)):
                s = lt.symbole_objet(geometrie, objet, code, mono, lambda m: integre(lt.motif_svg(m)),
                                     nom_symbole(objet, ident, monochrome=mono))
                s.set("tags", ",".join(tags + [prefixee(TYPE, version)]))
                symboles.append(s)
    for vide in ("colorramps", "textformats", "labelsettings", "legendpatchshapes", "symbols3d"):
        ET.SubElement(racine, vide)
    ET.indent(racine, space="  ")
    return racine

def generer(icones, chemin=SORTIE):
    os.makedirs(chemin.parent, exist_ok=True)
    corps = ET.tostring(bibliotheque(icones, colonnes()), encoding="unicode")
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write("<!DOCTYPE qgis_style>\n" + corps + "\n")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Génère la bibliothèque de symboles QGIS depuis la nomenclature")
    ap.add_argument("--priorite", type=int, help="défaut : toutes les icônes dessinées")
    a = ap.parse_args()
    ic = lire_nomenclature(NOMENCLATURE, a.priorite)
    generer(ic)
    import lignes_trames as lt
    n_lt = len(lt.objets("ligne")) + len(lt.objets("surface"))
    print(f"{2 * len(ic)} symboles d'icônes ({len(ic)} objets, avec fond et monochrome) et "
          f"{2 * n_lt} symboles de ligne ou de remplissage ({n_lt} objets) écrits dans {SORTIE.relative_to(RACINE).as_posix()}")
