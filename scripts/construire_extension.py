"""Construit le ZIP de l'extension QGIS « Icônes Afrique de l’Ouest » (dossier qgis/plugin/icones_ao_installateur/,
identifiant technique inchangé) dans build/extension/icones-afrique-ouest-<version>.zip. Le dossier interne du ZIP
reste icones_ao_installateur : c'est lui que QGIS installe et met à jour.

Le ZIP est construit depuis git archive d'un commit (HEAD par défaut), jamais depuis les fichiers de l'arbre de
travail : le script refuse de construire si l'arbre n'est pas propre (git status --porcelain non vide, fichiers non
suivis compris). Il contient le code de l'extension et ses données, assemblées ici et jamais versionnées dans
qgis/plugin/ :
- donnees/icones_ao.xml : la bibliothèque de symboles de la collection (bibliotheque_qgis.py) ;
- donnees/manifeste.json : version (metadata.txt de l'extension), version de la bibliothèque (empreinte sha256 de
  icones_ao.xml, fins de ligne Windows ramenées à celles d'Unix, 12 caractères), nombre de symboles, nom de la
  collection Resource Sharing (qgis/metadata.ini), noms et étiquettes de l'ancienne version de la bibliothèque
  (avant le 2026-10-07, lus dans ANCIEN_XML, copie versionnée de icones_ao.xml au commit 8407b27), pour la migration,
  et commit de la construction (écrit dans le ZIP seulement, jamais dans l'arbre) ;
- « Icones AO/avec-fond » et « Icones AO/monochrome » : les SVG paramétrables de la collection ;
- icon.png : l'icône de l'extension (64 x 64, rendue depuis logo.svg par scripts/icone_extension.py), déclarée par
  icon=icon.png dans metadata.txt ; logo.svg : le logo des fenêtres ; tous deux font partie du dossier de l'extension
  et y sont contrôlés ici.
Construction reproductible : entrées triées, date de chaque entrée fixée à celle du commit (date du committer, UTC),
permissions fixes (fichier ordinaire 644, système Unix), compression deflate de niveau fixe. Deux constructions du même
commit donnent le même fichier (même SHA-256) avec la même version de zlib.
Usage local et tests seulement : aucune publication.

Usage : python scripts/construire_extension.py [commit]   (HEAD par défaut ; régénérer et commiter d'abord la
collection si la nomenclature a changé : python scripts/gen.py --qgis, python scripts/bibliotheque_qgis.py)
Dépendances : git dans le PATH.
"""
import configparser, hashlib, io, json, subprocess, sys, tarfile, zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]

NOM = "icones_ao_installateur"                  # identifiant technique : dossier interne du ZIP et de l'extension
NOM_ZIP = "icones-afrique-ouest"                # nom du fichier ZIP remis aux testeurs (sans mot technique)
SOURCE = f"qgis/plugin/{NOM}"                   # chemins dans le dépôt git (séparateur /)
XML = "qgis/collections/icones_ao/symbol/icones_ao.xml"
SVG = "qgis/collections/icones_ao/svg"
METADATA_INI = "qgis/metadata.ini"
# Copie versionnée de icones_ao.xml au commit 8407b27, dernier où la bibliothèque avait les noms sans code et
# l'étiquette « prototype » (symboles dessinés pour ce dépôt, aucune donnée OpenStreetMap)
ANCIEN_XML = "qgis/anciennes_versions/icones_ao_8407b27.xml"
EXCLUS = ("__pycache__/", ".pyc", "preferences.json")
SIGNATURE_PNG = bytes([0x89]) + b"PNG" + bytes([13, 10, 26, 10])
SORTIE = RACINE / "build" / "extension"
NIVEAU_COMPRESSION = 9
PERMISSIONS = 0o100644                          # fichier ordinaire, rw-r--r--


def symboles(texte_xml):
    """[(nom, [étiquettes], type)] des symboles d'un XML de bibliothèque QGIS."""
    racine = ET.fromstring(texte_xml)
    return [(s.get("name"), [t for t in s.get("tags", "").split(",") if t], s.get("type"))
            for s in racine.find("symbols").findall("symbol")]


def version_bibliotheque(octets):
    """Version de la bibliothèque : empreinte sha256 (12 caractères) du contenu de icones_ao.xml, fins de ligne
    Windows ramenées à celles d'Unix (même empreinte sous Windows et Linux, quelle que soit la conversion faite par
    git). Elle change avec la bibliothèque seulement (bandeau « Une nouvelle version des symboles est disponible. »,
    noyau.invitation())."""
    return hashlib.sha256(octets.replace(b"\r\n", b"\n")).hexdigest()[:12]


def git(*arguments):
    return subprocess.run(["git", *arguments], cwd=RACINE, check=True, capture_output=True).stdout


def fichiers_du_commit(commit):
    """{chemin dans le dépôt : octets} des fichiers utiles au ZIP, lus dans git archive du commit."""
    archive = git("archive", "--format=tar", commit, "--", SOURCE, XML, f"{SVG}/avec-fond", f"{SVG}/monochrome",
                  METADATA_INI, ANCIEN_XML)
    fichiers = {}
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for membre in tar.getmembers():
            if membre.isfile():
                fichiers[membre.name] = tar.extractfile(membre).read()
    return fichiers


def manifeste(version, fichiers, commit):
    anciens = symboles(fichiers[ANCIEN_XML].decode("utf-8"))
    meta = configparser.ConfigParser()
    meta.read_string(fichiers[METADATA_INI].decode("utf-8"))
    return {"version": version, "nombre_symboles": len(symboles(fichiers[XML].decode("utf-8"))),
            "version_bibliotheque": version_bibliotheque(fichiers[XML]),
            "collection_resource_sharing": meta["icones_ao"]["name"],
            "anciens_noms": [n for n, _, _ in anciens],
            "anciennes_etiquettes": sorted({t for _, tags, _ in anciens for t in tags}),
            "commit": commit[:7]}


def construire(reference="HEAD"):
    if git("status", "--porcelain").strip():
        sys.exit("Arbre de travail non propre (git status --porcelain) : commiter ou mettre de côté les changements "
                 "avant de construire.")
    commit = git("rev-parse", "--verify", f"{reference}^{{commit}}").decode().strip()
    horodatage = int(git("log", "-1", "--format=%ct", commit).decode().strip())
    date_zip = datetime.fromtimestamp(horodatage, timezone.utc).timetuple()[:6]
    fichiers = fichiers_du_commit(commit)
    meta = configparser.ConfigParser()
    meta.read_string(fichiers[f"{SOURCE}/metadata.txt"].decode("utf-8"))
    version = meta["general"]["version"]
    # Contenu du ZIP : {chemin dans le ZIP : octets}
    contenu = {f"{NOM}/{c[len(SOURCE) + 1:]}": o for c, o in fichiers.items()
               if c.startswith(SOURCE + "/") and not any(x in c for x in EXCLUS)}
    contenu[f"{NOM}/donnees/icones_ao.xml"] = fichiers[XML]
    m = manifeste(version, fichiers, commit)
    contenu[f"{NOM}/donnees/manifeste.json"] = json.dumps(m, ensure_ascii=False, indent=1).encode("utf-8")
    for version_svg in ("avec-fond", "monochrome"):
        prefixe = f"{SVG}/{version_svg}/"
        contenu.update({f"{NOM}/Icones AO/{version_svg}/{c[len(prefixe):]}": o for c, o in fichiers.items()
                        if c.startswith(prefixe)})
    # Icône : présente, déclarée dans metadata.txt, 64 x 64 px (largeur et hauteur lues dans l'en-tête PNG)
    entete = contenu.get(f"{NOM}/icon.png", b"")[:24]
    taille = (int.from_bytes(entete[16:20], "big"), int.from_bytes(entete[20:24], "big"))
    if meta["general"].get("icon") != "icon.png" or entete[:8] != SIGNATURE_PNG or taille != (64, 64):
        sys.exit(f"Icône absente, non déclarée ou pas en 64 x 64 : lancer scripts/icone_extension.py ({SOURCE}/icon.png)")
    if b"<svg" not in contenu.get(f"{NOM}/logo.svg", b"")[:200]:
        sys.exit(f"Logo absent ou illisible : {SOURCE}/logo.svg")
    SORTIE.mkdir(parents=True, exist_ok=True)
    archive = SORTIE / f"{NOM_ZIP}-{version}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=NIVEAU_COMPRESSION) as z:
        for chemin in sorted(contenu):
            info = zipfile.ZipInfo(chemin, date_time=date_zip)
            info.create_system = 3                        # Unix : permissions lues dans external_attr
            info.external_attr = PERMISSIONS << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, contenu[chemin], compresslevel=NIVEAU_COMPRESSION)
    n_svg = sum(1 for c in contenu if c.startswith(f"{NOM}/Icones AO/") and c.endswith(".svg"))
    print(f"{archive.relative_to(RACINE).as_posix()} : version {version}, commit {commit[:7]}, {m['nombre_symboles']}"
          f" symboles, {n_svg} SVG ; ancienne version : {len(m['anciens_noms'])} noms, {len(m['anciennes_etiquettes'])}"
          f" étiquettes ; sha256 {hashlib.sha256(archive.read_bytes()).hexdigest()}")
    return archive


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    construire(*sys.argv[1:2])
