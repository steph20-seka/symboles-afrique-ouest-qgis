"""Lecture d'une feuille .xlsx avec la bibliothèque standard (zipfile, xml.etree), pour les scripts qui tournent avec le
Python de QGIS, sans openpyxl (scripts/etiquettes.py), et pour qml.py, afin qu'un seul lecteur serve aux deux.

Lit les valeurs enregistrées (texte, nombres, booléens, résultat des formules), pas les mises en forme. Gère les chaînes
partagées (texte simple ou enrichi) et les chaînes en ligne, telles qu'Excel, LibreOffice et openpyxl les écrivent.
qml.py compare à chaque génération les niveaux lus ici à ceux lus par openpyxl, code par code (verifier_niveaux).
"""
import posixpath, re, zipfile
import xml.etree.ElementTree as ET

M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
P = "{http://schemas.openxmlformats.org/package/2006/relationships}"

def _texte(el):
    """Texte d'une chaîne partagée ou en ligne : <t> simple ou suite de <r><t>, sans la phonétique (<rPh>)."""
    phonetique = {t for ph in el.iter(M + "rPh") for t in ph.iter(M + "t")}
    return "".join(t.text or "" for t in el.iter(M + "t") if t not in phonetique)

def _colonne(ref):
    """Indice (à partir de 0) de la colonne d'une référence de cellule (« T12 » -> 19)."""
    n = 0
    for c in re.match(r"[A-Z]+", ref).group():
        n = n * 26 + ord(c) - 64
    return n - 1

def lignes(chemin, feuille):
    """Valeurs de la feuille, ligne par ligne (listes complétées par None) ; nombres en float."""
    with zipfile.ZipFile(chemin) as z:
        classeur = ET.fromstring(z.read("xl/workbook.xml"))
        rid = next(s.get(R + "id") for s in classeur.iter(M + "sheet") if s.get("name") == feuille)
        liens = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        cible = next(l.get("Target") for l in liens.iter(P + "Relationship") if l.get("Id") == rid)
        cible = cible.lstrip("/") if cible.startswith("/") else posixpath.normpath(posixpath.join("xl", cible))
        partagees = []
        if "xl/sharedStrings.xml" in z.namelist():
            partagees = [_texte(si) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(M + "si")]
        donnees = ET.fromstring(z.read(cible))
    sortie = []
    for row in donnees.iter(M + "row"):
        valeurs = {}
        for c in row.iter(M + "c"):
            t, v = c.get("t"), c.find(M + "v")
            if t == "s":
                x = partagees[int(v.text)]
            elif t == "inlineStr":
                x = _texte(c.find(M + "is"))
            elif v is None or v.text is None:
                x = None
            elif t in ("str", "e"):
                x = v.text
            elif t == "b":
                x = v.text == "1"
            else:
                x = float(v.text)
            valeurs[_colonne(c.get("r"))] = x
        i = int(row.get("r")) - 1
        while len(sortie) < i:
            sortie.append([])
        sortie.append([valeurs.get(j) for j in range(max(valeurs) + 1)] if valeurs else [])
    return sortie

def niveaux(chemin):
    """Identifiant de la nomenclature -> niveau d'échelle (1, 2 ou 3), colonne « Niveau d'échelle » de la feuille
    Nomenclature ; les lignes sans niveau (lignes et surfaces) sont omises."""
    rangees = lignes(chemin, "Nomenclature")
    tete = rangees[0]
    if "Niveau d'échelle" not in tete:
        raise ValueError(f"{chemin} : colonne « Niveau d'échelle » absente de la feuille Nomenclature")
    i, j = tete.index("ID"), tete.index("Niveau d'échelle")
    return {r[i]: int(r[j]) for r in rangees[1:] if len(r) > j and r[i] and r[j] is not None}
