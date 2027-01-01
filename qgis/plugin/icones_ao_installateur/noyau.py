# SPDX-License-Identifier: GPL-2.0-or-later
"""Cœur de l'extension, sans interface : diagnostic, installation et désinstallation des icônes.

Ce que l'installation ajoute au profil QGIS, et rien d'autre :
- les symboles de donnees/icones_ao.xml dans la bibliothèque de symboles du profil, avec leurs noms et leurs étiquettes
  (« Domaine : … », « Statut : … », « Type : … ») ;
- le dossier « Icones AO » de l'extension dans les chemins SVG, une seule fois ;
- un registre (icones_ao_installateur.json, dans le dossier du profil) qui liste ces ajouts. La désinstallation retire
  exactement ce que le registre liste, puis le registre lui-même.
Avant la première modification de la bibliothèque de symboles, son fichier (symbology-style.db) est copié une fois en
symbology-style.db.avant_icones_ao.bak, dans le même dossier : jamais écrasée, jamais supprimée par la désinstallation.
La copie est contrôlée (intégrité SQLite, nombre de symboles) ; si elle échoue, l'installation s'arrête avant toute
modification.
Bandeau d'invitation au démarrage (invitation()) : sans registre, invitation à installer ; registre d'une autre
version de la bibliothèque (version_bibliotheque du manifeste, empreinte de icones_ao.xml notée dans le registre ;
absente des registres 0.1.0 et 0.1.1), invitation à mettre à jour. « Ne plus proposer » est noté dans les réglages du
profil (QgsSettings) avec la version de la bibliothèque refusée : une autre version fait réapparaître le bandeau. La
trace d'une installation empêche seulement l'invitation à réinstaller après « Désinstaller les symboles ». Depuis la
0.1.6, elle est dans les réglages du profil (QgsSettings, clé icones_ao/bandeau) et non plus dans preferences.json (dossier
de l'extension, effacé avec lui) : comme « Ne plus proposer », elle survit à « Désinstaller les symboles », à la
désinstallation et à la réinstallation de l'extension. Migration : à la première lecture, sans clé icones_ao/bandeau,
les valeurs d'un preferences.json présent sont importées (le fichier n'est pas supprimé).

Cas détectés avant d'agir (la fenêtre de confirmation de fenetres.py les signale) :
- symboles d'une ancienne version importée à la main (nom de l'ancienne liste et étiquette « prototype ») : supprimés,
  avec les étiquettes de l'ancienne version devenues vides ;
- symboles de même nom importés à la main depuis icones_ao.xml : remplacés, puis gérés par l'extension ;
- symboles installés par Resource Sharing (étiquette au nom de la collection) : signalés, laissés en place.
Une seconde installation de la même version ne change rien ; des symboles de l'extension dont les étiquettes ne sont
plus celles de la bibliothèque sont remis à jour.

Écritures de fichiers : le registre et la copie de sauvegarde sont écrits par un fichier temporaire voisin, puis
renommés (os.replace) : une coupure de courant ou un arrêt de QGIS pendant l'écriture ne laisse jamais un fichier à
moitié écrit. Un registre illisible est mis de côté (« <nom>.<AAAAMMJJTHHMMSS>.corrompu »), jamais supprimé ; une
copie de sauvegarde existante mais illisible est mise de côté (« <nom>.<AAAAMMJJTHHMMSS>.invalide ») et refaite ; un
fichier mis de côté n'en écrase jamais un autre.
Ordre de l'installation (0.1.3) : après la copie de sauvegarde et avant toute modification de la bibliothèque, le
registre est écrit dans l'état « en cours » (symboles et étiquettes de l'ancien registre et de la nouvelle
bibliothèque, chemin SVG prévu) ; il est finalisé à la fin. Une installation interrompue (coupure, arrêt de QGIS) laisse
un registre « en cours » : elle est reconnue comme telle (et non comme un import manuel), reprise par la prochaine
installation, et la désinstallation retire tout ce qu'elle a pu ajouter.
Une opération (diagnostic, installation) lit icones_ao.xml une seule fois et la liste des symboles du profil une seule
fois.
Étiquette vide « icones_ao » (0.1.4) : la boîte d'import du gestionnaire de styles de QGIS propose le nom du fichier
comme étiquette ; un ancien import manuel peut la laisser vide. Une installation ou une mise à jour confirmée la retire,
annoncée dans la confirmation, si et seulement si elle existe, ne porte aucun élément, n'est pas une étiquette de la
bibliothèque et n'est pas une étiquette créée par l'extension. Aucune autre étiquette n'est concernée.
"""
import json, os, re, shutil, sqlite3
from datetime import datetime, timezone
from urllib.parse import quote
from pathlib import Path

from qgis.core import Qgis, QgsApplication, QgsMessageLog, QgsSettings, QgsStyle

DOSSIER = Path(__file__).resolve().parent
DONNEES = DOSSIER / "donnees"
XML = DONNEES / "icones_ao.xml"
MANIFESTE = DONNEES / "manifeste.json"
DOSSIER_SVG = DOSSIER / "Icones AO"
PREFERENCES = DOSSIER / "preferences.json"     # préférences jusqu'à la 0.1.5, lues une fois pour la migration
CLE_PREFERENCES = "icones_ao/"                 # racine des préférences dans les réglages du profil (0.1.6)
CLE_BANDEAU = CLE_PREFERENCES + "bandeau"      # INSTALLATION_FAITE ou absent
NOM_REGISTRE = "icones_ao_installateur.json"
SUFFIXE_SAUVEGARDE = ".avant_icones_ao.bak"
CLE_SVG = "svg/searchPathsForSVG"
MARQUE_ANCIENNE = "prototype"       # étiquette portée par tous les symboles de l'ancienne version (avant 2026-10-07)
INSTALLATION_FAITE = "installation_faite"      # valeur de la préférence (preferences.json)
CLE_NE_PLUS_PROPOSER = "icones_ao_installateur/ne_plus_proposer"   # réglage du profil : version refusée
INVITER_INSTALLATION, INVITER_MISE_A_JOUR = "installer", "mettre_a_jour"   # bandeaux d'invitation (invitation())
INVITER_REPRISE = "reprendre"                  # bandeau d'une installation interrompue (registre « en cours »)
ETIQUETTE_IMPORT = "icones_ao"                 # étiquette proposée par la boîte d'import de QGIS (nom du fichier)
EN_COURS = "en_cours"                          # état d'un registre écrit avant les modifications, finalisé ensuite
# Code d'un nom de symbole : « (SAN-01) », « (version formelle, COM-09-F) » (0.1.0), « formel (COM-09-F) » (0.1.1)
CODE = re.compile(r"([A-Z]{3}-\d{2}(?:-[FI])?)\)")

# Types d'éléments d'une bibliothèque de symboles qui peuvent porter une étiquette
ENTITES = [getattr(QgsStyle, n) for n in ("SymbolEntity", "ColorrampEntity", "TextFormatEntity", "LabelSettingsEntity",
                                         "LegendPatchShapeEntity", "Symbol3DEntity") if hasattr(QgsStyle, n)]


class ErreurInstallation(RuntimeError):
    """Erreur dont le message s'adresse à l'utilisateur (français, sans chemin de fichier) : l'interface l'affiche
    telle quelle. Les autres exceptions sont signalées par un message général."""


def manifeste():
    """Version, nom de la collection Resource Sharing, noms et étiquettes de l'ancienne version : écrit par
    scripts/construire_extension.py."""
    return json.loads(MANIFESTE.read_text(encoding="utf-8"))


def chemin_registre():
    return Path(QgsApplication.qgisSettingsDirPath()) / NOM_REGISTRE


def _ecrire_atomique(chemin, texte):
    """Écrit le texte dans le fichier sans jamais laisser un fichier à moitié écrit : fichier temporaire voisin,
    écrit et forcé sur le disque, puis renommé (os.replace remplace le fichier d'un seul geste, Windows compris)."""
    chemin = Path(chemin)
    temporaire = chemin.with_name(chemin.name + ".tmp")
    try:
        with open(temporaire, "w", encoding="utf-8") as f:
            f.write(texte)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporaire, chemin)
    finally:
        if temporaire.exists():
            temporaire.unlink()


def _mettre_de_cote(chemin, suffixe):
    """Renomme le fichier en « <nom>.<AAAAMMJJTHHMMSS>.<suffixe> » (heure UTC), sans jamais écraser un fichier mis
    de côté auparavant (« -2 », « -3 »… si le nom existe déjà) ; renvoie le nouveau chemin."""
    chemin = Path(chemin)
    horodatage = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    cible, n = chemin.with_name(f"{chemin.name}.{horodatage}.{suffixe}"), 1
    while cible.exists():
        n += 1
        cible = chemin.with_name(f"{chemin.name}.{horodatage}-{n}.{suffixe}")
    os.replace(chemin, cible)
    return cible


def lire_registre():
    """Le registre, ou None s'il n'existe pas. Un registre illisible (écriture interrompue, fichier modifié à la
    main) est mis de côté sous un nom horodaté « .corrompu », signalé dans le journal de QGIS, et traité comme
    absent : les symboles déjà installés sont alors repris comme un import manuel à la prochaine installation. Ne lève
    jamais d'exception : le chargement de l'extension ne doit pas en dépendre."""
    chemin = chemin_registre()
    if not chemin.exists():
        return None
    try:
        registre = json.loads(chemin.read_text(encoding="utf-8"))
        # Les clés dont l'interface a besoin doivent exister : un registre « {} » ou sans liste de symboles est traité
        # comme illisible (sinon fenetres.py lèverait une KeyError à la désinstallation et dans « À propos »)
        if (not isinstance(registre, dict) or not isinstance(registre.get("symboles"), list)
                or not all(isinstance(n, str) for n in registre["symboles"])
                or not isinstance(registre.get("etiquettes_creees", []), list)):
            raise ValueError("structure inattendue")
        return registre
    except (OSError, ValueError) as e:
        try:
            _mettre_de_cote(chemin, "corrompu")
        except OSError:
            pass
        QgsMessageLog.logMessage(f"Registre illisible, mis de côté (.corrompu) : {e!r}", "Icônes Afrique de l’Ouest")
        return None


def _migrer_preferences(reglages):
    """Importe les valeurs de preferences.json (0.1.5 et avant) dans les réglages du profil, sous icones_ao/ ; le
    fichier est gardé."""
    try:
        anciennes = json.loads(PREFERENCES.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    if not isinstance(anciennes, dict):
        return
    for cle, valeur in anciennes.items():
        if isinstance(valeur, str) and valeur:
            reglages.setValue(CLE_PREFERENCES + cle, valeur)


def lire_preference():
    """None ou INSTALLATION_FAITE (réglages du profil). Migration depuis preferences.json à la première lecture."""
    try:
        reglages = QgsSettings()
        if not reglages.contains(CLE_BANDEAU):
            _migrer_preferences(reglages)
        return reglages.value(CLE_BANDEAU, "") or None
    except Exception:                            # le chargement de l'extension ne doit pas en dépendre
        return None


def ecrire_preference(valeur):
    """Trace d'une installation, dans les réglages du profil. Sans importance pour le travail de l'extension : une
    erreur ne doit pas faire échouer une installation déjà réussie."""
    try:
        QgsSettings().setValue(CLE_BANDEAU, valeur)
    except Exception as e:
        QgsMessageLog.logMessage(f"Préférence non enregistrée : {e!r}", "Icônes Afrique de l’Ouest")


def invitation():
    """Bandeau d'invitation à afficher au démarrage : None, INVITER_INSTALLATION (pas de registre, et aucune
    installation depuis l'installation de l'extension), INVITER_REPRISE (installation interrompue : registre « en
    cours ») ou INVITER_MISE_A_JOUR (registre d'une autre version de la bibliothèque, ou sans version notée). None si
    « Ne plus proposer » a été choisi pour cette version de la
    bibliothèque. Lit seulement le registre, le manifeste et les réglages : aucun diagnostic complet au démarrage.
    Ne lève jamais d'exception : si la lecture échoue (manifeste absent, illisible ou sans version de bibliothèque,
    réglage inattendu), aucune invitation, et une ligne dans le journal de QGIS."""
    try:
        registre = lire_registre()
        version = manifeste()["version_bibliotheque"]
        if not isinstance(version, str) or not version:
            raise ValueError(f"version de bibliothèque inattendue : {version!r}")
        if registre is None:
            etat = INVITER_INSTALLATION if lire_preference() is None else None
        elif registre.get("etat") == EN_COURS:
            etat = INVITER_REPRISE                 # installation interrompue
        elif registre.get("version_bibliotheque") != version:
            etat = INVITER_MISE_A_JOUR             # autre bibliothèque
        else:
            etat = None
        if etat and QgsSettings().value(CLE_NE_PLUS_PROPOSER, "") == version:
            return None
        return etat
    except Exception as e:                       # le chargement de l'extension ne doit pas en dépendre
        QgsMessageLog.logMessage(f"Invitation au démarrage non évaluée : {e!r}", "Icônes Afrique de l’Ouest")
        return None


def ne_plus_proposer():
    """« Ne plus proposer » : version de la bibliothèque refusée, dans les réglages du profil (pas dans le dossier de
    l'extension, effacé par une réinstallation)."""
    QgsSettings().setValue(CLE_NE_PLUS_PROPOSER, manifeste().get("version_bibliotheque", ""))


def chemins_svg():
    valeur = QgsSettings().value(CLE_SVG, [])
    if not valeur:
        return []
    return [valeur] if isinstance(valeur, str) else list(valeur)


def fichier_bibliotheque(style):
    """Fichier SQLite de la bibliothèque de symboles. QgsStyle.fileName() est vide au premier démarrage d'un profil
    neuf (QGIS 3.44 et 4.0) : QgsApplication.userStylePath() donne alors le même fichier."""
    return Path(style.fileName() or QgsApplication.userStylePath())


def chemin_sauvegarde(style):
    base = fichier_bibliotheque(style)
    return base.with_name(base.name + SUFFIXE_SAUVEGARDE)


def _verifier_copie(chemin):
    """(copie intègre ?, nombre de symboles ou message d'erreur) d'un fichier de bibliothèque, ouvert en lecture
    seule : contrôle d'intégrité SQLite et comptage des symboles."""
    try:
        lecture = sqlite3.connect(f"file:{quote(Path(chemin).as_posix())}?mode=ro", uri=True)
        try:
            integre = lecture.execute("PRAGMA quick_check").fetchone()[0] == "ok"
            n = lecture.execute("SELECT COUNT(*) FROM symbol").fetchone()[0]
        finally:
            lecture.close()
        return integre, n
    except sqlite3.Error as e:
        return False, repr(e)


def sauvegarder(style):
    """Copie le fichier de la bibliothèque avant modification, une seule fois : (chemin, créée maintenant ?).
    QGIS garde la base ouverte (journal SQLite en mode « delete », sans fichier annexe) : hors écriture en cours, le
    fichier est cohérent et se copie tel quel.
    La copie est faite sous un nom provisoire (« .partiel »), contrôlée (intégrité SQLite, nombre de symboles égal à
    celui de la bibliothèque), puis renommée : une copie à moitié écrite (coupure de courant, disque plein) ne prend
    jamais la place d'une sauvegarde. Si la copie échoue, le fichier provisoire est supprimé et l'installation
    s'arrête avant toute modification. Une sauvegarde existante est gardée telle quelle si elle est intègre ; si elle
    est illisible, elle est mise de côté sous un nom horodaté (« .invalide ») et refaite."""
    copie = chemin_sauvegarde(style)
    if copie.exists():
        if _verifier_copie(copie)[0]:
            return copie, False
        _mettre_de_cote(copie, "invalide")
    provisoire = copie.with_name(copie.name + ".partiel")
    try:
        try:
            shutil.copyfile(fichier_bibliotheque(style), provisoire)    # sans les dates : la copie porte sa propre date
        except OSError as e:
            raise ErreurInstallation("La copie de sauvegarde de votre bibliothèque n’a pas pu être faite (espace disque "
                                     "insuffisant ?). L’installation est annulée : rien n’a changé.") from e
        integre, n = _verifier_copie(provisoire)
        if not integre or n != style.symbolCount():
            raise ErreurInstallation(f"La copie de sauvegarde de votre bibliothèque est incomplète ({n} symboles au lieu "
                                     f"de {style.symbolCount()}). L’installation est annulée : rien n’a changé.")
        os.replace(provisoire, copie)
    finally:
        if provisoire.exists():
            provisoire.unlink()
    return copie, True


def date_sauvegarde(chemin):
    """Date de la copie de sauvegarde, en UTC (« 07/10/2026 23:15 UTC »), ou None si elle n'existe pas."""
    chemin = Path(chemin)
    if not chemin.exists():
        return None
    return datetime.fromtimestamp(chemin.stat().st_mtime, timezone.utc).strftime("%d/%m/%Y %H:%M UTC")


def texte_retour(chemin):
    """Phrase de retour en arrière, sans chemin : le chemin est affiché à part, dans la fenêtre de détail."""
    nom = Path(chemin).name[:-len(SUFFIXE_SAUVEGARDE)]
    return (f"Pour revenir à votre bibliothèque d’avant l’installation : fermer QGIS, puis remplacer le fichier {nom} "
            f"par cette copie, renommée {nom}. Les symboles créés ou modifiés depuis l’installation sont perdus.")


def _cle(nom):
    """(code, monochrome ?) d'un nom de symbole, quelle que soit la règle de nommage : « Centre de santé (SAN-01)
    monochrome » (0.1.0) et « Centre de santé (SAN-01) mono » (0.1.1) ont la même clé. Code None sans code."""
    m = CODE.search(nom)
    return (m.group(1) if m else None, nom.endswith((" mono", " monochrome")))


def etiquette_vide_a_retirer(existe, porteurs, etiquettes_voulues, etiquettes_creees):
    """Nom de l'étiquette « icones_ao » à retirer, ou None : elle doit exister, ne porter aucun élément, ne pas être
    une étiquette de la bibliothèque et ne pas avoir été créée par l'extension. Règle volontairement étroite : aucune
    autre étiquette n'est jamais concernée."""
    if (existe and not porteurs and ETIQUETTE_IMPORT not in etiquettes_voulues
            and ETIQUETTE_IMPORT not in etiquettes_creees):
        return ETIQUETTE_IMPORT
    return None


def _meme_chemin(a, b):
    return os.path.normcase(os.path.normpath(a)) == os.path.normcase(os.path.normpath(b))


def version_differente(registre, m):
    """La bibliothèque installée (registre) diffère-t-elle de celle de l'extension (manifeste m) ? Si le registre
    note une version de bibliothèque (0.1.2 et suivantes), seule celle-ci compte : une nouvelle version de l'extension
    avec la même bibliothèque ne demande pas de mise à jour. Sinon (registres 0.1.0 et 0.1.1), la version de
    l'extension. Faux sans registre."""
    if not registre:
        return False
    if registre.get("version_bibliotheque"):
        return registre["version_bibliotheque"] != m.get("version_bibliotheque")
    return registre.get("version") != m["version"]


def source_xml():
    """Bibliothèque de l'extension (donnees/icones_ao.xml), lue une fois par opération ; à passer à diagnostiquer()
    et installer() pour ne pas la relire."""
    return _symboles_source()


def _symboles_source():
    """Bibliothèque temporaire (en mémoire) lue depuis le XML, comme le fait le dialogue d'import de QGIS."""
    source = QgsStyle()
    source.createMemoryDatabase()
    if not source.importXml(str(XML)):
        raise ErreurInstallation("Les symboles fournis avec l’extension sont illisibles. Réinstaller l’extension "
                                 "depuis son fichier ZIP.")
    return source


def _elements_portant(style, etiquette):
    """[(type d'élément, nom)] des éléments qui portent l'étiquette."""
    ident = style.tagId(etiquette)
    return [(entite, nom) for entite in ENTITES for nom in style.symbolsWithTag(entite, ident)] if ident else []


def _retirer_etiquette_vide(style, etiquette):
    if etiquette in style.tags() and not _elements_portant(style, etiquette):
        return style.remove(QgsStyle.TagEntity, style.tagId(etiquette))
    return False


def _retirer_groupes(style, groupes):
    """Groupes intelligents listés par le registre d'une version de test antérieure (0.1.0 de développement)."""
    n = 0
    for nom, ident in (groupes or {}).items():
        if style.smartgroupId(nom) == ident and style.remove(QgsStyle.SmartgroupEntity, ident):
            n += 1
    return n


def diagnostiquer(style=None, source=None):
    """État du profil par rapport à l'extension, sans rien modifier. source : bibliothèque déjà lue (source_xml())."""
    style = style or QgsStyle.defaultStyle()
    return _diagnostic(style, source if source is not None else _symboles_source(), lire_registre() or {}, manifeste())


def _diagnostic(style, source, registre, m):
    voulus = source.symbolNames()
    existants = set(style.symbolNames())           # une seule lecture de la liste des symboles du profil
    a_nous = set(registre.get("symboles", []))
    anciens, anciens_sans_marque = [], []
    for nom in sorted(existants & set(m["anciens_noms"]) - set(voulus)):
        (anciens if MARQUE_ANCIENNE in style.tagsOfSymbol(QgsStyle.SymbolEntity, nom) else anciens_sans_marque).append(nom)
    prefixe_rs = m["collection_resource_sharing"] + " ("
    resource_sharing = sorted(n for n in existants
                              if any(t.startswith(prefixe_rs) for t in style.tagsOfSymbol(QgsStyle.SymbolEntity, n)))
    svg_present = any(_meme_chemin(c, DOSSIER_SVG) for c in chemins_svg())
    a_ajouter = [n for n in voulus if n not in existants]
    import_manuel = [n for n in voulus if n in existants and n not in a_nous]
    perimes = sorted(a_nous - set(voulus))         # symboles d'une version précédente de l'extension
    etiquettes_changees = [n for n in voulus if n in existants and n in a_nous and
                           set(style.tagsOfSymbol(QgsStyle.SymbolEntity, n)) !=
                           set(source.tagsOfSymbol(QgsStyle.SymbolEntity, n))]
    # Installation précédente interrompue : registre resté « en cours » (tout est réécrit)
    interrompue = registre.get("etat") == EN_COURS
    differente = interrompue or version_differente(registre, m)
    # Symboles d'une version précédente : renommés (même code et même variante dans la bibliothèque actuelle) ou retirés
    cles = {_cle(n) for n in voulus}
    renommes = [n for n in perimes if _cle(n)[0] and _cle(n) in cles]
    retires = [n for n in perimes if n not in renommes]
    # Symboles à (ré)écrire : tous si la version change, sinon ceux qui manquent, ceux d'un import manuel et ceux dont
    # les étiquettes ont changé
    a_ecrire = (sorted(voulus) if differente
                else sorted(set(a_ajouter) | set(import_manuel) | set(etiquettes_changees)))
    modifie_bibliotheque = bool(anciens or perimes or a_ecrire or registre.get("groupes"))
    # Étiquette vide « icones_ao » d'un ancien import manuel : annoncée dans la confirmation, retirée par installer()
    existe = ETIQUETTE_IMPORT in style.tags()
    etiquette_vide = etiquette_vide_a_retirer(
        existe, _elements_portant(style, ETIQUETTE_IMPORT) if existe else [],
        {t for n in voulus for t in source.tagsOfSymbol(QgsStyle.SymbolEntity, n)}, registre.get("etiquettes_creees", []))
    rien_a_faire = (bool(registre) and not differente and not a_ajouter and not import_manuel and not perimes
                    and not anciens and not etiquettes_changees and not registre.get("groupes") and svg_present)
    return {"version": m["version"], "version_installee": registre.get("version"), "installee": bool(registre),
            "voulus": voulus, "a_ajouter": a_ajouter, "import_manuel": import_manuel, "perimes": perimes,
            "renommes": renommes, "retires": retires, "etiquettes_changees": etiquettes_changees, "anciens": anciens,
            "etiquette_vide_a_retirer": etiquette_vide,
            "anciens_sans_marque": anciens_sans_marque,
            "resource_sharing": resource_sharing, "svg_present": svg_present, "a_ecrire": a_ecrire,
            "modifie_bibliotheque": modifie_bibliotheque, "sauvegarde": str(chemin_sauvegarde(style)),
            "sauvegarde_existante": chemin_sauvegarde(style).exists(), "interrompue": interrompue,
            "version_differente": differente and not interrompue, "rien_a_faire": rien_a_faire, "existants": existants}


def installer(style=None, source=None):
    """Installe ou met à jour ; renvoie un rapport. Sans effet si tout est déjà en place (même bibliothèque).
    source : bibliothèque déjà lue (source_xml()), pour ne lire le XML qu'une fois par opération."""
    style = style or QgsStyle.defaultStyle()
    m = manifeste()
    registre = lire_registre() or {}
    source = source if source is not None else _symboles_source()
    d = _diagnostic(style, source, registre, m)
    if d["rien_a_faire"]:
        # Registre d'avant la version de bibliothèque, mais rien à changer : il reçoit la version de bibliothèque (sans
        # quoi le bandeau d'invitation reviendrait à chaque démarrage)
        complete = registre.get("version_bibliotheque") != m.get("version_bibliotheque")
        if complete:
            _ecrire_atomique(chemin_registre(), json.dumps(
                {**registre, "version": m["version"], "version_bibliotheque": m.get("version_bibliotheque")},
                ensure_ascii=False, indent=1))
        return {"change": False, "diagnostic": d, "registre_complete": complete}
    voulus = set(d["voulus"])
    existants = d["existants"]
    tags_voulus = {t for n in voulus for t in source.tagsOfSymbol(QgsStyle.SymbolEntity, n)}

    # 0. Sauvegarde du fichier de la bibliothèque, avant la première modification (une seule fois)
    sauvegarde, sauvegarde_creee = (sauvegarder(style) if d["modifie_bibliotheque"]
                                    else (registre.get("sauvegarde"), False))

    # 1. Étiquettes : celles qui n'existent pas encore, ou qui ne sont portées que par des symboles remplacés ici
    #    (import manuel, version précédente), deviennent celles de l'extension (calculé avant toute modification)
    remplaces = set(d["import_manuel"]) | set(registre.get("symboles", []))
    etiquettes_a_nous = set(registre.get("etiquettes_creees", []))
    for t in tags_voulus:
        porteurs = _elements_portant(style, t)
        if not porteurs or all(e == QgsStyle.SymbolEntity and n in remplaces for e, n in porteurs):
            etiquettes_a_nous.add(t)
    svg_ajoute = registre.get("chemin_svg_ajoute", False)

    # 2. Registre « en cours », avant toute modification : symboles et étiquettes de l'ancien registre et de la nouvelle
    #    bibliothèque, chemin SVG prévu ; versions de l'ancien registre (la bibliothèque n'est pas encore à jour)
    _ecrire_atomique(chemin_registre(), json.dumps(
        {"extension": "icones_ao_installateur", "etat": EN_COURS, "version": registre.get("version"),
         "version_bibliotheque": registre.get("version_bibliotheque"),
         "date": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
         "symboles": sorted(set(registre.get("symboles", [])) | voulus),
         "etiquettes_creees": sorted(etiquettes_a_nous | set(registre.get("etiquettes_creees", []))),
         "chemin_svg": str(DOSSIER_SVG), "chemin_svg_ajoute": svg_ajoute or not d["svg_present"],
         "groupes": registre.get("groupes"), "sauvegarde": str(sauvegarde) if sauvegarde else None},
        ensure_ascii=False, indent=1))

    # 3. Ancienne version importée à la main : suppression des symboles, puis des étiquettes devenues vides
    for nom in d["anciens"]:
        style.removeSymbol(nom)
        existants.discard(nom)
    if d["anciens"]:
        for t in set(m["anciennes_etiquettes"]):
            _retirer_etiquette_vide(style, t)
    # Groupes intelligents d'une version de test antérieure de l'extension
    _retirer_groupes(style, registre.get("groupes"))

    # 4. Symboles : versions précédentes de l'extension et imports manuels remplacés, nouveaux ajoutés
    for nom in d["perimes"]:
        style.removeSymbol(nom)
        existants.discard(nom)
    for nom in d["a_ecrire"]:
        if nom in existants:
            style.removeSymbol(nom)
        style.addSymbol(nom, source.symbol(nom).clone(), True)
        style.tagSymbol(QgsStyle.SymbolEntity, nom, source.tagsOfSymbol(QgsStyle.SymbolEntity, nom))
        existants.add(nom)
    # Étiquettes de l'extension devenues vides (version précédente) : retirées
    for t in sorted(etiquettes_a_nous - tags_voulus):
        _retirer_etiquette_vide(style, t)
    etiquettes_a_nous &= tags_voulus
    # Étiquette vide « icones_ao » annoncée dans la confirmation : retirée si elle est toujours vide (échec toléré)
    etiquette_vide_retiree = False
    if d["etiquette_vide_a_retirer"]:
        try:
            etiquette_vide_retiree = bool(_retirer_etiquette_vide(style, d["etiquette_vide_a_retirer"]))
            cause = "étiquette non vide ou introuvable au moment du retrait"
        except Exception as e:
            cause = repr(e)
        if etiquette_vide_retiree:
            QgsMessageLog.logMessage(f"Étiquette vide « {d['etiquette_vide_a_retirer']} » retirée.",
                                     "Icônes Afrique de l’Ouest", Qgis.MessageLevel.Info)
        else:
            QgsMessageLog.logMessage(f"Étiquette vide « {d['etiquette_vide_a_retirer']} » non retirée : {cause}",
                                     "Icônes Afrique de l’Ouest", Qgis.MessageLevel.Warning)

    # 5. Chemin SVG, une seule fois
    if not d["svg_present"]:
        QgsSettings().setValue(CLE_SVG, chemins_svg() + [str(DOSSIER_SVG)])
        svg_ajoute = True

    nouveau = {"extension": "icones_ao_installateur", "version": m["version"],
               "version_bibliotheque": m.get("version_bibliotheque"),
               "date": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "symboles": sorted(voulus), "etiquettes_creees": sorted(etiquettes_a_nous),
               "chemin_svg": str(DOSSIER_SVG), "chemin_svg_ajoute": svg_ajoute,
               "sauvegarde": str(sauvegarde) if sauvegarde else None}
    _ecrire_atomique(chemin_registre(), json.dumps(nouveau, ensure_ascii=False, indent=1))   # 6. registre finalisé
    ecrire_preference(INSTALLATION_FAITE)          # le bandeau d'invitation ne reviendra plus
    resume = {"installes": len(voulus), "ajoutes": len(d["a_ajouter"]),
              "remplaces": len(d["a_ecrire"]) - len(d["a_ajouter"]), "ignores": len(voulus) - len(d["a_ecrire"]),
              "anciens_retires": len(d["anciens"]), "perimes_retires": len(d["perimes"]),
              "renommes": len(d["renommes"]), "retires": len(d["retires"]),
              "resource_sharing": len(d["resource_sharing"]), "etiquette_vide_retiree": etiquette_vide_retiree}
    return {"change": True, "diagnostic": d, "registre": nouveau, "sauvegarde_creee": sauvegarde_creee,
            "resume": resume}


def desinstaller(style=None):
    """Retire exactement ce que le registre liste ; renvoie un rapport. Sans registre, ne fait rien."""
    style = style or QgsStyle.defaultStyle()
    registre = lire_registre()
    if registre is None:
        return {"change": False}
    retires = {"symboles": 0, "etiquettes": 0, "chemin_svg": False}
    existants = set(style.symbolNames())           # une seule lecture de la liste des symboles du profil
    for nom in registre.get("symboles", []):
        if nom in existants and style.removeSymbol(nom):
            retires["symboles"] += 1
    retires["groupes"] = _retirer_groupes(style, registre.get("groupes"))
    for t in registre.get("etiquettes_creees", []):
        if _retirer_etiquette_vide(style, t):
            retires["etiquettes"] += 1
    if registre.get("chemin_svg_ajoute") and registre.get("chemin_svg"):
        chemins = chemins_svg()
        restants = [c for c in chemins if not _meme_chemin(c, registre["chemin_svg"])]
        if len(restants) != len(chemins):
            if restants:
                QgsSettings().setValue(CLE_SVG, restants)
            else:
                QgsSettings().remove(CLE_SVG)
            retires["chemin_svg"] = True
    chemin_registre().unlink(missing_ok=True)
    return {"change": True, "retires": retires, "sauvegarde": registre.get("sauvegarde")}
