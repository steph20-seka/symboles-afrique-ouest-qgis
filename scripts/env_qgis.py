r"""Profil QGIS isolé pour les scripts sans interface (Python de QGIS).

QgsApplication ignore le dossier de profil qu'on lui passe en argument : sans autre réglage, un script sans interface
écrit ses réglages dans le profil par défaut d'une application nommée « python » (sous Windows,
%APPDATA%\python\profiles\default), distinct des profils QGIS de l'utilisateur. Seule la variable d'environnement
QGIS_CUSTOM_CONFIG_PATH, posée avant le premier import de qgis.core, place le profil ailleurs. isoler_profil() la pose
vers build/profils_qgis/<version de QGIS>/ : un profil par version, QGIS 3 et QGIS 4 n'écrivant pas les mêmes réglages.

Garde-fous : une version de QGIS non prévue (VERSIONS) arrête le script, sans profil par défaut ; sous Windows,
QT_QPA_PLATFORM=offscreen est refusé (QGIS ne trouve alors pas les polices et dessine le texte en carrés noirs).

Usage, en première ligne de code d'un script, avant tout import de qgis :
    import env_qgis; env_qgis.isoler_profil()
Pour un profil neuf par essai (tests de l'extension), passer un sous-dossier : isoler_profil("extension/<essai>")
donne build/profils_qgis/extension/<essai>/<version>/.
"""
import os, re, sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
DOSSIER = RACINE / "build" / "profils_qgis"
VERSIONS = ("3.44", "4.0")     # versions essayées ; en ajouter une après l'avoir essayée

def version_qgis():
    """(version de QGIS, chemin lu), ex. (« 3.44 », « C:/Program Files/QGIS 3.44.12 »), d'après le chemin
    d'installation, sans importer qgis (qui doit venir après). Les lanceurs de QGIS donnent des chemins courts
    (QGIS34~1.12) : realpath les rend longs. Version None si aucun chemin ne la contient."""
    lus = []
    for chemin in (os.environ.get("OSGEO4W_ROOT", ""), os.environ.get("QGIS_PREFIX_PATH", ""), sys.executable):
        if chemin:
            long = os.path.realpath(chemin)
            m = re.search(r"QGIS[ _-]?(\d+)\.(\d+)", long, re.I)
            if m:
                return f"{m.group(1)}.{m.group(2)}", long
            lus.append(long)
    return None, " ; ".join(lus) or "aucun chemin d'installation"

def isoler_profil(sous_dossier=None):
    """Pose QGIS_CUSTOM_CONFIG_PATH vers build/profils_qgis/[<sous_dossier>/]<version>/ et renvoie ce dossier.
    À appeler avant d'importer qgis.core : après, QGIS a déjà choisi son profil."""
    if "qgis.core" in sys.modules:
        raise RuntimeError("env_qgis.isoler_profil() doit être appelé avant tout import de qgis.core")
    if os.name == "nt" and os.environ.get("QT_QPA_PLATFORM", "").strip().lower() == "offscreen":
        raise RuntimeError("QT_QPA_PLATFORM=offscreen est posée : sous Windows, QGIS ne trouve alors pas les polices et "
                           "dessine le texte (étiquettes, titres de planche) en carrés noirs. Retirer cette variable "
                           "avant de lancer le script.")
    version, chemin = version_qgis()
    if version not in VERSIONS:
        raise SystemExit(f"env_qgis : version de QGIS non prévue ({version or 'introuvable'}), lue dans : {chemin}. "
                         f"Versions prévues : {', '.join(VERSIONS)}. Ajouter la version à VERSIONS après l'avoir essayée.")
    dossier = (DOSSIER / sous_dossier if sous_dossier else DOSSIER) / version
    dossier.mkdir(parents=True, exist_ok=True)
    os.environ["QGIS_CUSTOM_CONFIG_PATH"] = str(dossier)
    return dossier
