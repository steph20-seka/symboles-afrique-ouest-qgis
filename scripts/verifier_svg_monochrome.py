"""Contrôle des SVG monochromes générés par gen.py (svg/, qgis/collections/, docs/variantes/).

Pour chaque fichier :
  - XML valide, sans attribut en double (Qt6, donc QGIS 4, refuse un SVG qui en contient) ;
  - fins de ligne LF ;
  - halo présent : un groupe id="halo", placé avant le pictogramme, qui contient une copie de chaque élément tracé dans
    la couleur du pictogramme (aplat bordé d'un trait de 2 x HALO, trait élargi de 2 x HALO), dans la couleur du halo :
    « param(outline) #FFFFFF » pour la version QGIS, « #FFFFFF » ailleurs.
Dernière ligne : « FIN DES CONTRÔLES : n anomalie(s) » ; code de sortie 1 s'il y a une anomalie.

Usage : python scripts/verifier_svg_monochrome.py (après gen.py, gen.py --qgis et gen.py --variantes)
"""
import sys
import xml.etree.ElementTree as ET
from gen import RACINE, NOIR, BLANC, HALO, QGIS_SVG, VARIANTES_DOSSIER, param

NS = "{http://www.w3.org/2000/svg}"
TRACES = {f"{NS}{t}" for t in ("path", "rect", "circle", "ellipse", "polygon", "line", "polyline")}
DOSSIERS = [(RACINE / "svg" / "monochrome", NOIR, BLANC), (QGIS_SVG / "monochrome", param(NOIR), f"param(outline) {BLANC}"),
            (VARIANTES_DOSSIER / "monochrome", NOIR, BLANC)]

def traces(noeud):
    return [e for e in noeud.iter() if e.tag in TRACES]

def controler(chemin, k, couleur_halo):
    """Liste des anomalies d'un fichier."""
    octets = chemin.read_bytes(); pb = []
    if b"\r" in octets:
        pb.append("fins de ligne CRLF")
    try:
        racine = ET.fromstring(octets)
    except ET.ParseError as e:
        return pb + [f"XML invalide ({e})"]
    enfants = [e for e in racine if e.tag != f"{NS}title"]
    halos = [e for e in racine.iter() if e.get("id") == "halo"]
    if len(halos) != 1:
        return pb + [f"{len(halos)} groupe(s) halo"]
    if not enfants or enfants[0] is not halos[0]:
        pb.append("halo absent en tête : il doit être dessiné sous le pictogramme")
    picto = [e for x in enfants[1:] for e in ([x] if x.tag in TRACES else traces(x))
             if k in (e.get("fill"), e.get("stroke"))]
    copie = traces(halos[0])
    if len(copie) != len(picto):
        return pb + [f"halo de {len(copie)} élément(s) pour {len(picto)} élément(s) tracé(s)"]
    for h, p in zip(copie, picto):
        couleurs = {h.get("fill"), h.get("stroke")} - {None, "none"}
        if couleurs != {couleur_halo}:
            pb.append(f"couleur du halo {sorted(couleurs)} au lieu de {couleur_halo}")
        w = float(p.get("stroke-width", "1")) if p.get("stroke") == k else 0.0
        if abs(float(h.get("stroke-width", "0")) - (w + 2 * HALO)) > 1e-6:
            pb.append(f"trait du halo {h.get('stroke-width')} au lieu de {w + 2 * HALO:g}")
    return pb

if __name__ == "__main__":
    n_fichiers = n_anomalies = 0
    for dossier, k, couleur_halo in DOSSIERS:
        fichiers = sorted(dossier.glob("*.svg"))
        for f in fichiers:
            for a in controler(f, k, couleur_halo):
                n_anomalies += 1
                print(f"{f.relative_to(RACINE).as_posix()} : {a}")
        n_fichiers += len(fichiers)
        print(f"{dossier.relative_to(RACINE).as_posix()} : {len(fichiers)} SVG contrôlés")
    print(f"FIN DES CONTRÔLES : {n_anomalies} anomalie(s) sur {n_fichiers} fichiers")
    sys.exit(1 if n_anomalies else 0)
