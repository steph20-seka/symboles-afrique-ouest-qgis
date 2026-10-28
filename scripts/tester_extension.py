"""Tests de l'extension « Icônes Afrique de l’Ouest » (dossier qgis/plugin/icones_ao_installateur/) sous QGIS 3.44
et 4.0.

Chaque essai tourne dans un profil QGIS neuf (env_qgis.isoler_profil("extension/<série>/<essai>")) :
1. le ZIP de build/extension/ est décompressé dans le dossier des extensions du profil, comme « Installer depuis un
   ZIP » ;
2. l'état de départ de l'essai est préparé (import manuel, ancienne version, Resource Sharing simulé) ;
3. l'extension est chargée avec une interface QGIS simulée (vraie fenêtre principale et vraie barre de messages) ;
   les fenêtres de question reçoivent « Oui » et sont comptées ;
4. symboles, étiquettes, groupes intelligents, chemins SVG, registre et réglages sont relevés avant et après ;
5. sauvegarde de la bibliothèque : copie identique au fichier d'avant l'installation, pas de nouvelle copie aux
   passages suivants ; pour l'ancienne version et l'import manuel, restauration manuelle de la copie, QGIS fermé
   (processus séparé), puis comparaison avec l'état de départ ;
6. interface : menu (« Désinstaller les symboles » grisé sans installation), bandeaux de fin (une ligne, 15 s, bouton
   « Voir le détail », sans chemin), fenêtres de détail et « À propos » construites puis lues (titre, taille minimale,
   champ du chemin en lecture seule, boutons « Copier le chemin » et « Ouvrir le dossier ») ; tous les textes vus par
   l'utilisateur sont relevés et contrôlés (mots interdits, chemins, tirets longs, points d'exclamation, apostrophes
   droites, mot « icône »).
Contrôles sans QGIS, dans le Python du venv : metadata.txt (nom, description, about, version, drapeau experimental,
icon.png déclarée, liens du dépôt public et contact), icon.png présente dans le ZIP en 64 x 64, licences (LICENSE
GPL v2, LICENSE_SYMBOLES.txt, en-tête SPDX), balayage des chaînes du code de l'extension.
Confirmations : la méthode confirmer(...) de l'extension est remplacée ; elle répond « oui », relève les textes et
construit la vraie fenêtre de confirmation (boutons, bouton par défaut) sans l'ouvrir.
Captures de revue (option --captures, lancée par tout()) : chaque fenêtre rendue en image par QWidget.grab(), dans
build/extension/revue/captures/<version de QGIS>/, puis une seconde fois à 200 % (QT_SCALE_FACTOR=2, dossier
<version>-200) pour contrôler la netteté du logo (pixmap à la densité de l'écran).
Vrai exec() (option --exec, lancée par tout()) : confirmations, fenêtres de détail et « À propos » réellement ouvertes
(fenêtres visibles un instant), puis touche Entrée, touche Échap ou clic, envoyés par un minuteur à la fenêtre modale
active ; résultat de confirmer(), fermeture, bouton qui a le focus à l'ouverture.
Le ZIP actuel est build/extension/icones-afrique-ouest-<version>.zip ; le ZIP précédent garde son ancien nom
(build/extension/precedent/icones_ao_installateur-*.zip). Consignes du testeur (build/extension/consignes_testeur.html) :
le nom du ZIP actuel y est cité, sans « installateur ».
Test de mise à jour, dans un profil séparé : ZIP précédent (build/extension/precedent/), puis ZIP actuel, installés
par le code de QGIS (pyplugin_installer, installFromZipFile) ; un seul dossier, une seule entrée, nom et icône mis à
jour, symboles et registre intacts.
Essais de robustesse : « registre_tronque » (registre tronqué à moitié, extension rechargée), « registre_vide »
(registre « {} »), « sauvegarde_tronquee » (copie .bak tronquée, désinstallation puis réinstallation),
« date_sauvegarde » (bibliothèque datée de 40 jours : la copie porte la date du jour).
Phrase « Les modifications faites à ces symboles sont remplacées. » : absente à la première installation (essai
« installation »), présente pour un import manuel (« apres_import_manuel »), une remise en état avec symboles réécrits
et une mise à jour de version (« seconde_installation »), absente d'une remise en état sans symbole réécrit.
Captures à 100, 150 et 200 % : hauteur proposée (sizeHint) et hauteur du contenu à la largeur de la fenêtre, blanc
sous la rangée de boutons, textes coupés ; avec une mise à jour où des symboles changent de nom (confirmation et
détail).
Noms des symboles (contrôles statiques) : uniques sans tenir compte de la casse, aucun égal à un ancien nom du
manifeste, code entre parenthèses, 3 lignes au plus dans le sélecteur de QGIS 3.44 (scripts/mesurer_noms.py, calibrage
vérifié), version en couleur juste avant la mono dans la liste du sélecteur (QGIS 3.44 et 4.0).
Mise à jour (profil séparé, une par version précédente : build/extension/precedent/ et build/extension/archives/, ZIP
de référence optionnels et non versionnés, version courante exclue ; sans eux, essais marqués ignorés) :
ZIP précédent, symboles installés par lui, puis ZIP actuel et installation par la nouvelle extension : bandeau « Une nouvelle version des symboles est disponible. », symboles
retirés, ajoutés et gardés, registre, copie de sauvegarde, textes de la confirmation.
Session (profil séparé) : extension désinstallée puis réinstallée par le gestionnaire d'extensions (uninstallPlugin,
installFromZipFile) dans la même session : entrées de menu retirées puis recréées une seule fois, bandeau d'invitation
selon le registre (absent, 0.1.0, à jour, sans version de bibliothèque, illisible) et « Ne plus proposer » lié à la
version de la bibliothèque ; manifeste absent, illisible ou sans version de bibliothèque (aucune invitation, une ligne
au journal, aucune erreur) ; noyau.invitation() n'appelle pas diagnostiquer().
Version de la bibliothèque (contrôles statiques) : celle du manifeste est l'empreinte du XML du ZIP, la même pour une
copie du XML en fins de ligne \r\n.
Installation interrompue (essai « installation_interrompue ») : coupure simulée après l'écriture du registre « en
cours » ; le diagnostic la décrit comme interrompue (pas comme un import manuel), la reprise la termine.
Étiquette vide « icones_ao » (essai « etiquette_vide ») : présente et vide (annoncée, retirée, rappelée dans le
détail, journalisée au niveau Info), portant un symbole (gardée, non annoncée), absente (aucune ligne), rien à faire
(rien retiré), créée par l'extension (non annoncée par cette règle, retirée à la mise à jour par le retrait des
étiquettes de l'extension devenues vides).
Équivalence (profil séparé) : la même suite d'actions (installation, seconde installation, mise à jour depuis un
registre 0.1.0, désinstallation) avec le cœur de la version précédente et celui de la version actuelle, sur deux
bibliothèques neuves : mêmes symboles, étiquettes, chemins SVG et registre à chaque étape.
Resource Sharing est simulé d'après ce que l'extension 1.2.0 a produit lors de l'essai du 2026-10-07 : noms suffixés
« (<nom du dépôt>) », une seule étiquette « <collection> (<nom du dépôt>)/icones_ao ».

Usage, depuis la racine du dépôt, avec le Python du venv (lance lui-même les Python de QGIS) :
    python scripts/construire_extension.py
    python scripts/tester_extension.py                 (tout)
    python scripts/tester_extension.py --sans-essais   (contrôles statiques, mise à jour, captures, vrai exec())
Sortie : build/extension/tests/<série>/resultats.json (un relevé par essai et par version de QGIS).
Ne pas poser QT_QPA_PLATFORM=offscreen (env_qgis l'interdit).
"""
import hashlib, json, os, shutil, sqlite3, subprocess, sys, time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
NOM = "icones_ao_installateur"
# Lanceurs Python de QGIS : variables d'environnement QGIS_PYTHON_3_44 et QGIS_PYTHON_4_0, sinon les chemins
# d'installation Windows par défaut
QGIS = {"3.44": os.environ.get("QGIS_PYTHON_3_44", r"C:\Program Files\QGIS 3.44.12\bin\python-qgis-ltr.bat"),
        "4.0": os.environ.get("QGIS_PYTHON_4_0", r"C:\Program Files\QGIS 4.0.1\bin\python-qgis.bat")}
ESSAIS = ["installation", "seconde_installation", "desinstallation", "apres_resource_sharing",
          "apres_import_manuel", "apres_ancienne_version",
          "registre_tronque", "registre_vide", "sauvegarde_tronquee", "date_sauvegarde", "installation_interrompue",
          "etiquette_vide"]
DEPOT_RS = "EssaiIconesAO"
RESTAURES = ("apres_import_manuel", "apres_ancienne_version")     # essais suivis d'une restauration manuelle
NOM_AFFICHE = "Icônes Afrique de l’Ouest"
MOTS_MAX = 25                                                       # longueur maximale d'une phrase affichée
AUTEUR = "STEPHANE K. SEKA"                                       # auteur affiché dans le gestionnaire d'extensions
EMAIL = "Stephenseka33@gmail.com"                                 # contact public (metadata.txt)
DEPOT = "https://github.com/steph20-seka/symboles-afrique-ouest-qgis"   # dépôt public : homepage, repository
SPDX = "# SPDX-License-Identifier: GPL-2.0-or-later"              # première ligne de chaque fichier .py
PRECEDENT = RACINE / "build" / "extension" / "precedent"           # ZIP de la version précédente (test de mise à jour)
ARCHIVES = RACINE / "build" / "extension" / "archives"             # ZIP de versions plus anciennes (test de mise à jour)
VERSION = "0.1.6"                  # version attendue dans metadata.txt (contrôles statiques)
# Cœur de la version précédente (0.1.5) pour l'essai d'équivalence : copie versionnée, décrite (version, commit et
# chemin d'origine, SHA-256) dans qgis/anciennes_versions/references.json ; empreinte vérifiée avant usage
REFERENCES = RACINE / "qgis" / "anciennes_versions" / "references.json"
# Mots interdits dans les textes affichés (point 1 de la directive de finition)
INTERDITS = (r"(?i)installateur", r"(?i)prototype", r"(?i)\btests?\b", r"\bAO\b", r"(?i)\bnoyau\b",
             r"(?i)\bregistre\b", r"(?i)manifeste", r"(?i)profil isolé")


PHRASE_REMPLACEES = "Les modifications faites à ces symboles sont remplacées."
# Phrase de découverte (0.1.6) : à la fin du bandeau de réussite d'une installation ou d'une mise à jour, et nulle
# part ailleurs (ni fenêtres, ni chemin « rien à faire », ni désinstallation)
TROUVER = ("Pour trouver un symbole, ouvrez le choix d’un symbole et filtrez par étiquette : « Domaine : … », "
           "« Statut : … » ou « Type : … ».")


def avec_trouver(texte):
    """Le texte contient-il la phrase de découverte (espaces insécables ramenés à des espaces) ?"""
    return bool(texte) and TROUVER in texte.replace(" ", " ")


def anomalies_texte(texte, chemins_interdits=True):
    """Anomalies d'un texte affiché : mots interdits, chemin de fichier, tiret long ou demi-cadratin, point
    d'exclamation, apostrophe droite, « icône » hors du nom d'affichage. Les noms de symboles cités en exemple
    (« Exemples : … », issus de la nomenclature) ne sont pas contrôlés."""
    import re
    texte = re.sub(r"Exemples : [^\n]*", "", texte)
    a = [f"mot interdit {m.group(0)!r}" for motif in INTERDITS for m in re.finditer(motif, texte)]
    if chemins_interdits and re.search(r"[A-Za-z]:[\\/]|\\", texte):
        a.append("chemin de fichier")
    a += [f"caractère {c!r}" for c in ("\u2014", "\u2013", "!", "'") if c in texte]
    if re.search(r"(?i)icône", texte.replace(NOM_AFFICHE, "")):
        a.append("mot « icône » hors du nom")
    if "Attention :" in texte:
        a.append("« Attention : »")
    for phrase in re.split(r"(?<=[.?])\s+", texte):
        mots = [m for m in phrase.split() if re.search(r"\w", m)]
        if len(mots) > MOTS_MAX:
            a.append(f"phrase de {len(mots)} mots")
    return a


def empreinte(chemin):
    return hashlib.sha256(Path(chemin).read_bytes()).hexdigest()


def lire_copie(chemin):
    """Intégrité SQLite et nombre de symboles d'une copie de la bibliothèque, lue sans QGIS."""
    c = sqlite3.connect(f"file:{Path(chemin).as_posix()}?mode=ro", uri=True)
    try:
        return {"integrite": c.execute("PRAGMA integrity_check").fetchone()[0],
                "symboles": c.execute("SELECT COUNT(*) FROM symbol").fetchone()[0]}
    finally:
        c.close()


# ---------------------------------------------------------------------------------------------------------------
# Partie lancée dans le Python de QGIS : un essai
# ---------------------------------------------------------------------------------------------------------------
def essai(nom_essai, serie, zip_extension, xml_ancien):
    sys.path.insert(0, str(RACINE / "scripts"))
    import env_qgis
    profil = env_qgis.isoler_profil(f"extension/{serie}/{nom_essai}")
    import zipfile
    from unittest import mock
    from qgis.core import (Qgis, QgsApplication, QgsMarkerSymbol, QgsSettings, QgsStyle, QgsSvgMarkerSymbolLayer)
    from qgis.gui import (QgisInterface, QgsMessageBar, QgsSvgMarkerSymbolLayerWidget, QgsSvgSelectorGroupsModel,
                          QgsSymbolsListWidget)
    from qgis.PyQt.QtCore import QModelIndex, Qt
    from qgis.PyQt.QtWidgets import (QApplication, QComboBox, QDialog, QLabel, QLineEdit, QListView, QMainWindow,
                                     QMessageBox, QPushButton, QWidget)
    from qgis.PyQt.QtGui import QDesktopServices
    app = QgsApplication([], True)
    app.initQgis()
    res = {"essai": nom_essai, "qgis": Qgis.version(), "profil": str(profil)}
    erreurs, journal = [], []
    # QGIS 4 émet messageReceivedWithFormat (message, étiquette, niveau, format) et plus messageReceived
    log = QgsApplication.messageLog()
    signal = getattr(log, "messageReceivedWithFormat", None) or log.messageReceived
    signal.connect(lambda msg, tag, niveau, *_: journal.append((tag, int(getattr(niveau, "value", niveau)), msg)))
    sys.excepthook = lambda t, v, tb: erreurs.append(f"{t.__name__}: {v}")

    def attendre(secondes=0.5):
        fin = time.time() + secondes
        while time.time() < fin:
            app.processEvents()

    style = QgsStyle.defaultStyle()

    def etat():
        return {"symboles": sorted(style.symbolNames()), "etiquettes": sorted(style.tags()),
                "groupes": sorted(style.smartgroupNames()), "chemins_svg": list(QgsApplication.svgPaths()),
                "registre": (Path(QgsApplication.qgisSettingsDirPath()) / f"{NOM}.json").exists(),
                "reglages": sorted(QgsSettings().allKeys()),
                "fichiers_profil": fichiers_profil()}

    def fichiers_profil():
        """Fichiers du profil, hors dossier de l'extension (preferences.json y est, et part avec elle)."""
        racine = Path(QgsApplication.qgisSettingsDirPath())
        ext = racine / "python" / "plugins" / NOM
        return sorted(f.relative_to(racine).as_posix() for f in racine.rglob("*")
                      if f.is_file() and ext not in f.parents)

    def resume(e):
        return {"symboles": len(e["symboles"]), "etiquettes": len(e["etiquettes"]), "groupes": len(e["groupes"]),
                "chemins_svg": len(e["chemins_svg"]), "registre": e["registre"]}

    def ecarts(a, b):
        """Différences entre deux états (ajouts et retraits par rubrique)."""
        d = {}
        for k in a:
            if isinstance(a[k], list):
                plus, moins = sorted(set(b[k]) - set(a[k])), sorted(set(a[k]) - set(b[k]))
                if plus or moins:
                    d[k] = {"ajouts": plus[:8] + (["…"] if len(plus) > 8 else []), "n_ajouts": len(plus),
                            "retraits": moins[:8] + (["…"] if len(moins) > 8 else []), "n_retraits": len(moins)}
            elif a[k] != b[k]:
                d[k] = {"avant": a[k], "apres": b[k]}
        return d

    def importer_xml(chemin, renommer=None, etiquettes=None):
        """Import comme le dialogue du gestionnaire de styles (étiquettes intégrées conservées)."""
        temp = QgsStyle()
        temp.createMemoryDatabase()
        assert temp.importXml(str(chemin)), chemin
        for n in temp.symbolNames():
            nouveau = renommer(n) if renommer else n
            style.addSymbol(nouveau, temp.symbol(n).clone(), True)
            style.tagSymbol(QgsStyle.SymbolEntity, nouveau,
                            etiquettes if etiquettes is not None else temp.tagsOfSymbol(QgsStyle.SymbolEntity, n))

    # 1. « Installer depuis un ZIP » : décompression dans le dossier des extensions du profil
    dossier_ext = Path(QgsApplication.qgisSettingsDirPath()) / "python" / "plugins"
    dossier_ext.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_extension) as z:
        z.extractall(dossier_ext)
    # Contrôle des métadonnées comme le gestionnaire d'extensions (version, compatibilité, Qt6)
    import configparser
    from pyplugin_installer.version_compare import isCompatible, pyQgisVersion
    from qgis.PyQt.QtCore import QT_VERSION_STR
    meta = configparser.ConfigParser()
    meta.read(dossier_ext / NOM / "metadata.txt", encoding="utf-8")
    g = meta["general"]
    res["metadonnees"] = {"compatible": isCompatible(pyQgisVersion(), g["qgisMinimumVersion"], g["qgisMaximumVersion"]),
                          "qt": QT_VERSION_STR, "supportsQt6": g.get("supportsQt6")}
    xml_extension = dossier_ext / NOM / "donnees" / "icones_ao.xml"
    m = json.loads((dossier_ext / NOM / "donnees" / "manifeste.json").read_text(encoding="utf-8"))

    res["etat_profil_neuf"] = resume(etat_neuf := etat())
    # 2. État de départ de l'essai
    if nom_essai == "apres_import_manuel":
        importer_xml(xml_extension)
    elif nom_essai == "apres_ancienne_version":
        importer_xml(xml_ancien)
    elif nom_essai == "apres_resource_sharing":
        importer_xml(xml_extension, renommer=lambda n: f"{n} ({DEPOT_RS})",
                     etiquettes=[f"{m['collection_resource_sharing']} ({DEPOT_RS})/icones_ao"])
    res["etat_depart"] = resume(depart := etat())
    if nom_essai in RESTAURES:
        res["depart_detail"] = {"symboles": depart["symboles"], "etiquettes": depart["etiquettes"]}
    base = Path(style.fileName() or QgsApplication.userStylePath())
    res["bibliotheque"] = {"fileName_vide": not style.fileName(), "fichier": str(base)}
    if nom_essai == "date_sauvegarde":                # bibliothèque modifiée pour la dernière fois il y a 40 jours
        recul = time.time() - 40 * 86400
        os.utime(base, (recul, recul))
        res["bibliotheque"]["date_reculee"] = time.strftime("%d/%m/%Y", time.gmtime(recul))

    # 3. Chargement de l'extension avec une interface simulée
    fenetre = QMainWindow()
    barre = QgsMessageBar(fenetre)
    iface = mock.Mock(spec=QgisInterface)
    iface.mainWindow.return_value = fenetre
    iface.messageBar.return_value = barre
    questions = []

    textes = []                                    # (origine, texte) de tout ce que l'utilisateur voit

    def repondre(texte_titre_bouton):
        def f(parent, titre, texte, *args, **kwargs):
            questions.append({"type": texte_titre_bouton, "titre": titre, "texte": texte})
            textes.extend([(f"fenêtre {texte_titre_bouton} (titre)", titre), (f"fenêtre {texte_titre_bouton}", texte)])
            return QMessageBox.StandardButton.Yes
        return staticmethod(f)
    urls = []
    QDesktopServices.openUrl = staticmethod(lambda url: urls.append(url.toLocalFile()) or True)
    QMessageBox.question = repondre("question")
    QMessageBox.information = repondre("information")
    QMessageBox.critical = repondre("critique")
    QMessageBox.warning = repondre("avertissement")
    import qgis.utils
    qgis.utils.iface = iface
    sys.path.insert(0, str(dossier_ext))
    module = __import__(NOM)
    noyau = sys.modules[f"{NOM}.noyau"] if f"{NOM}.noyau" in sys.modules else __import__(f"{NOM}.noyau").noyau
    fenetres_ouvertes = []

    fenetres = sys.modules[f"{NOM}.fenetres"] if f"{NOM}.fenetres" in sys.modules else __import__(
        f"{NOM}.fenetres").fenetres
    confirmations = []

    def confirmer(contenu):
        """Remplace ExtensionIconesAO.confirmer : construit la vraie fenêtre, la relit, répond « oui »."""
        d = fenetres.confirmation(contenu, fenetre)
        boutons = [x for x in d.findChildren(QPushButton) if x.text()]
        confirmations.append({"action": contenu["action"], "boutons": [x.text() for x in boutons],
                              "bouton_par_defaut": next((x.text() for x in boutons if x.isDefault()), None),
                              "avertissements": len(contenu["avertissements"]), "titre": d.windowTitle()})
        texte = "\n".join([contenu["phrase"]] + contenu["details"] + contenu["avertissements"])
        questions.append({"type": "confirmation", "titre": d.windowTitle(), "texte": texte})
        textes.extend([("confirmation (titre)", d.windowTitle())] +
                      [("confirmation", x) for x in [contenu["phrase"]] + contenu["details"] + contenu["avertissements"]] +
                      [("confirmation (bouton)", x.text()) for x in boutons])
        d.deleteLater()
        return True

    def ouvrir_releve(f):
        """Fenêtre relevée au lieu d'être ouverte ; boîte de message : texte relevé comme une question."""
        if isinstance(f, QMessageBox):
            questions.append({"type": "message", "titre": f.windowTitle(), "texte": f.text(),
                              "texte_brut": f.textFormat() == Qt.TextFormat.PlainText})
            textes.extend([("message (titre)", f.windowTitle()), ("message", f.text())])
            f.deleteLater()
        else:
            fenetres_ouvertes.append(f)

    def brancher(ext):
        """Fenêtres modales relevées au lieu d'être ouvertes (exec bloquerait l'essai) ; confirmations automatiques."""
        ext.ouvrir = ouvrir_releve
        ext.confirmer = confirmer
        return ext
    extension = brancher(module.classFactory(iface))
    extension.initGui()
    attendre()

    def menu():
        return {a.text(): a.isEnabled() for a in extension.actions.values()}
    res["menu"] = {"au_depart": menu()}
    textes.extend(("menu", a) for a in menu())

    def lire_bandeau():
        """Bandeau affiché en dernier : titre, texte, durée, boutons (relevés dans les textes affichés)."""
        item = barre.currentItem()
        if item is None:
            return None
        b = {"titre": item.title(), "texte": item.text(), "duree": item.duration(),
             "niveau": int(getattr(item.level(), "value", item.level())),
             "boutons": [x.text() for x in item.findChildren(QPushButton) if x.text()]}
        textes.extend([("bandeau", b["titre"]), ("bandeau", b["texte"])] + [("bandeau (bouton)", x) for x in b["boutons"]])
        return b

    def lire_fenetre(d):
        """Fenêtre construite par l'extension : propriétés, textes, champ du chemin, boutons essayés."""
        champs = [c for c in d.findChildren(QLineEdit)]
        f = {"titre": d.windowTitle(), "modale": d.isModal(), "largeur_min": d.minimumWidth(),
             "poignee": d.isSizeGripEnabled(), "icone": not d.windowIcon().isNull(),
             "textes": [x.text() for x in d.findChildren(QLabel) if x.text()],
             "boutons": [x.text() for x in d.findChildren(QPushButton) if x.text()],
             "chemins": [c.text() for c in champs], "lecture_seule": all(c.isReadOnly() for c in champs)}
        textes.extend([("fenêtre (titre)", f["titre"])] + [("fenêtre", x) for x in f["textes"]] +
                      [("fenêtre (bouton)", x) for x in f["boutons"]])
        if champs:
            QApplication.clipboard().setText("")
            next(x for x in d.findChildren(QPushButton) if x.text() == "Copier le chemin").click()
            f["copier_le_chemin"] = QApplication.clipboard().text() == champs[0].text()
            n = len(urls)
            next(x for x in d.findChildren(QPushButton) if x.text() == "Ouvrir le dossier").click()
            f["ouvrir_le_dossier"] = urls[n:] == [str(Path(champs[0].text()).parent).replace("\\", "/")]
        fermer = next((x for x in d.findChildren(QPushButton) if x.text() == "Fermer"), None)
        f["fermer"] = fermer is not None
        return f

    def detail_du_bandeau():
        """Clic sur « Voir le détail » du bandeau affiché, puis lecture de la fenêtre ouverte."""
        item = barre.currentItem()
        bouton = next((x for x in item.findChildren(QPushButton) if x.text() == "Voir le détail"), None)
        if bouton is None:
            return None
        n = len(fenetres_ouvertes)
        bouton.click()
        attendre(0.1)
        return lire_fenetre(fenetres_ouvertes[n]) if len(fenetres_ouvertes) > n else None

    def boutons():
        """Boutons du bandeau d'invitation affiché, [] s'il n'y en a pas."""
        if extension.bandeau is None:
            return []
        return [b.text() for b in extension.bandeau.findChildren(QPushButton) if b.text()]

    def cliquer(texte):
        next(b for b in extension.bandeau.findChildren(QPushButton) if b.text() == texte).click()
        attendre()

    def redemarrer():
        """Fermeture puis réouverture de QGIS, vues par l'extension : unload, nouvelle instance, initGui."""
        nonlocal extension
        extension.unload()
        extension = brancher(module.classFactory(iface))
        extension.initGui()
        attendre()
        return {"bandeau": boutons(), "preference": noyau.lire_preference()}

    bandeau = res["bandeau"] = {"au_premier_demarrage": boutons(), "preference": noyau.lire_preference(),
                                "fichier_preference": noyau.PREFERENCES.relative_to(dossier_ext).as_posix(),
                                "invitation": lire_bandeau()}

    def installer_par_le_bandeau():
        """Clic sur « Installer » du bandeau, ou menu s'il n'y a pas de bandeau, puis « Oui » à chaque question ;
        renvoie le nombre de clics et les questions posées."""
        n0 = len(questions)
        if "Installer" in boutons():
            cliquer("Installer")
            clics = 1
        else:
            extension.actions["installer"].trigger()     # menu Extensions > Icônes Afrique de l’Ouest > Installer
            attendre()
            clics = 2
        return clics + (len(questions) - n0), questions[n0:]

    # 4. Scénario
    if nom_essai == "installation":               # « Plus tard » : bandeau fermé, rien de mémorisé, revient
        cliquer("Plus tard")
        bandeau["apres_plus_tard"] = {"bandeau": boutons(), "preference": noyau.lire_preference()}
        bandeau["redemarrage_apres_plus_tard"] = redemarrer()
    if nom_essai == "seconde_installation":       # « Ne plus proposer » : mémorisé, ne revient pas
        cliquer("Ne plus proposer")
        bandeau["apres_ne_plus_proposer"] = {"bandeau": boutons(), "preference": noyau.lire_preference(),
                                             "reglage": QgsSettings().value(noyau.CLE_NE_PLUS_PROPOSER, "")}
        bandeau["redemarrage_apres_ne_plus_proposer"] = redemarrer()
    if nom_essai == "installation_interrompue":
        # Coupure simulée : la bibliothèque de l'extension cesse de répondre après 50 symboles écrits
        class SourceInterrompue:
            def __init__(self, source):
                self.source, self.n = source, 0

            def __getattr__(self, nom):
                return getattr(self.source, nom)

            def symbol(self, nom):
                self.n += 1
                if self.n > 50:
                    raise RuntimeError("coupure simulée")
                return self.source.symbol(nom)
        try:
            noyau.installer(source=SourceInterrompue(noyau.source_xml()))
            coupure = None
        except RuntimeError as e:
            coupure = str(e)
        reg_coupe = noyau.lire_registre() or {}
        d_coupe = noyau.diagnostiquer()
        presents = set(style.symbolNames()) & set(d_coupe["voulus"])
        res["interruption"] = {
            "coupure": coupure, "registre_etat": reg_coupe.get("etat"), "registre_symboles": len(reg_coupe.get("symboles", [])),
            "symboles_presents": len(presents), "interrompue": d_coupe["interrompue"],
            "import_manuel": len(d_coupe["import_manuel"]), "rien_a_faire": d_coupe["rien_a_faire"],
            "phrase": fenetres.contenu_confirmation(d_coupe)["phrase"],
            "avertissements": fenetres.contenu_confirmation(d_coupe)["avertissements"]}
    ETIQUETTE = "icones_ao"
    if nom_essai == "etiquette_vide":
        style.addTag(ETIQUETTE)                      # comme après un ancien import manuel : étiquette vide
    empreinte_avant = empreinte(base)              # base telle qu'elle est juste avant l'installation
    n_journal_installation = len(journal)
    clics, q = installer_par_le_bandeau()
    if nom_essai == "installation_interrompue":
        it = res["interruption"]
        reg_fin = noyau.lire_registre() or {}
        it.update(confirmation_reprise=[x["texte"].split("\n", 1)[0] for x in q if x["type"] == "confirmation"],
                  registre_final_etat=reg_fin.get("etat"), registre_final_symboles=len(reg_fin.get("symboles", [])),
                  symboles_finaux=len(set(style.symbolNames()) & set(d_coupe["voulus"])))
        it["conforme"] = (it["coupure"] == "coupure simulée" and it["registre_etat"] == noyau.EN_COURS
                          and it["registre_symboles"] == len(d_coupe["voulus"]) and 0 < it["symboles_presents"] < 194
                          and it["interrompue"] and it["import_manuel"] == 0 and not it["rien_a_faire"]
                          and it["phrase"] == f"Reprendre l’installation des {len(d_coupe['voulus'])} symboles ?"
                          and not it["avertissements"]
                          and it["confirmation_reprise"] == [it["phrase"]] and it["registre_final_etat"] is None
                          and it["symboles_finaux"] == len(d_coupe["voulus"]))
    res["installation"] = {"clics": clics, "questions": q, "etat": resume(apres := etat()),
                           "ecarts_depuis_depart": ecarts(depart, apres)}

    def phrase_remplacees(questions_posees):
        """(action de la confirmation, phrase « sont remplacées » présente ?) ; None sans confirmation."""
        conf = [x for x in questions_posees if x["type"] == "confirmation"]
        return ({"confirmation": conf[-1]["texte"].split("\n", 1)[0], "phrase": PHRASE_REMPLACEES in conf[-1]["texte"]}
                if conf else None)
    remplacees = res["phrase_remplacees"] = {}
    if nom_essai == "installation":
        remplacees["premiere_installation"] = phrase_remplacees(q)
    if nom_essai == "apres_import_manuel":
        remplacees["import_manuel"] = phrase_remplacees(q)
    reg = json.loads((Path(QgsApplication.qgisSettingsDirPath()) / f"{NOM}.json").read_text(encoding="utf-8")) \
        if apres["registre"] else {}
    res["registre"] = {k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in reg.items()}
    res["installation"]["bandeau_de_fin"] = lire_bandeau()
    res["installation"]["fenetre_detail"] = detail_installation = detail_du_bandeau()
    decouverte = res["decouverte"] = {}
    if res["installation"]["bandeau_de_fin"]:
        decouverte["bandeau_installation_finit_par_la_phrase"] = res["installation"]["bandeau_de_fin"]["texte"].replace(
            " ", " ").endswith(TROUVER)
        decouverte["detail_installation_sans_la_phrase"] = not any(avec_trouver(x) for x in
                                                                (detail_installation or {}).get("textes", []))
    res["menu"]["apres_installation"] = menu()
    bandeau["redemarrage_apres_installation"] = redemarrer()
    copie = Path(reg.get("sauvegarde") or "")
    sv = res["sauvegarde"] = {"chemin": str(copie), "nom": copie.name, "existe": copie.is_file(),
                              "meme_dossier": copie.parent == base.parent,
                              "identique_a_la_base_avant": copie.is_file() and empreinte(copie) == empreinte_avant,
                              "base_modifiee_depuis": empreinte(base) != empreinte_avant,
                              "chemin_dans_la_fenetre_de_detail": bool(detail_installation) and
                              detail_installation["chemins"] == [str(copie)],
                              "phrase_de_retour": bool(detail_installation) and any(
                                  "Pour revenir à votre bibliothèque" in x for x in detail_installation["textes"])}
    if copie.is_file():
        sv.update(lire_copie(copie))
        empreinte_copie, date_copie = empreinte(copie), copie.stat().st_mtime_ns

    def copie_inchangee():
        return copie.is_file() and empreinte(copie) == empreinte_copie and copie.stat().st_mtime_ns == date_copie

    chemin_reg = Path(QgsApplication.qgisSettingsDirPath()) / f"{NOM}.json"
    if nom_essai == "installation":
        # Sélecteur de symbole d'une couche de points, comme à l'ouverture de la symbologie
        w = QgsSymbolsListWidget(QgsMarkerSymbol(), style, None, None)
        liste = w.findChild(QWidget, "mStyleItemsListWidget")
        combo = liste.findChild(QComboBox, "groupsCombo")
        vue = liste.findChild(QListView, "viewSymbols")
        attendre(0.2)
        entrees = [combo.itemText(i) for i in range(combo.count())]
        nos = set(reg.get("symboles", []))

        def nos_affiches():
            attendre(0.2)
            m = vue.model()
            return len([r for r in range(m.rowCount()) if m.data(m.index(r, 0)) in nos])
        s = {"groupe_a_l_ouverture": combo.currentText(), "nos_symboles_a_l_ouverture": nos_affiches(),
             "lignes_a_l_ouverture": vue.model().rowCount(), "entrees_liste": len([x for x in entrees if x]),
             "liste": [x for x in entrees if x]}
        for choix in ("Domaine : Santé", "Domaine : Éducation / culte et culture", "Domaine : Risque",
                      "Statut : Formel", "Statut : Informel", "Statut : Risque", "Type : avec fond",
                      "Type : monochrome"):
            combo.setCurrentIndex(combo.findText(choix))
            s[f"filtre « {choix} »"] = nos_affiches()
        combo.setCurrentIndex(combo.findText("All Symbols"))
        recherche = liste.findChild(QLineEdit)
        for q in ("Santé", "Domaine : Santé", "sante", "formel", "SAN-01", "mono"):
            recherche.setText(q)
            s[f"recherche « {q} »"] = nos_affiches()
        recherche.setText("")
        res["selecteur"] = s
        # « À propos », symboles installés
        n = len(fenetres_ouvertes)
        extension.actions["a_propos"].trigger()
        res["a_propos"] = lire_fenetre(fenetres_ouvertes[n]) if len(fenetres_ouvertes) > n else None
        # Sélecteur de SVG : groupe « Icones AO » et ses dossiers
        modele = QgsSvgSelectorGroupsModel(None)
        attendre(3)
        arbre = []
        for r in range(modele.rowCount(QModelIndex())):
            i = modele.index(r, 0, QModelIndex())
            enfants = [modele.data(modele.index(k, 0, i), Qt.ItemDataRole.DisplayRole) for k in range(modele.rowCount(i))]
            arbre.append({"groupe": modele.data(i, Qt.ItemDataRole.DisplayRole), "dossiers": enfants})
        res["selecteur_svg"] = arbre
        # Choix d'un SVG dans le marqueur SVG : la couleur du domaine est-elle appliquée ?
        couleurs = {}
        for code in ("SAN01", "COM02I", "ENV05"):
            couche = QgsSvgMarkerSymbolLayer("")
            widget = QgsSvgMarkerSymbolLayerWidget(None)
            widget.setSymbolLayer(couche)
            widget.setSvgPath(str(dossier_ext / NOM / "Icones AO" / "avec-fond" / f"{code}.svg"))
            attendre(0.1)
            c = widget.symbolLayer()
            couleurs[code] = {"remplissage": c.fillColor().name(), "contour": c.strokeColor().name()}
        res["marqueur_svg"] = couleurs

    if nom_essai == "etiquette_vide":
        LIGNE = f"L’étiquette vide « {ETIQUETTE} » (laissée par un ancien import manuel) est retirée."
        ev = res["etiquette_vide"] = {}

        def confirmation_de(questions_posees):
            conf = [x["texte"] for x in questions_posees if x["type"] == "confirmation"]
            return conf[-1] if conf else None

        def mise_a_jour_forcee():
            """Registre d'une autre bibliothèque : l'installation suivante est une mise à jour confirmée."""
            reg = json.loads(chemin_reg.read_text(encoding="utf-8"))
            chemin_reg.write_text(json.dumps({**reg, "version_bibliotheque": "000000000000"}, ensure_ascii=False),
                                  encoding="utf-8")

        def installer_menu():
            n0 = len(questions)
            extension.actions["installer"].trigger()
            attendre()
            return confirmation_de(questions[n0:])
        conf = confirmation_de(q)
        ev["presente_vide"] = {
            "annoncee": bool(conf) and LIGNE in conf, "retiree": ETIQUETTE not in style.tags(),
            "rappel_detail": any(f"Étiquette vide « {ETIQUETTE} » retirée" in x.replace(" ", " ")
                                 for x in (detail_installation or {}).get("textes", [])),
            "journal": [[niveau, m] for _, niveau, m in journal[n_journal_installation:] if f"« {ETIQUETTE} »" in m]}
        ev["presente_vide"]["conforme"] = (ev["presente_vide"]["annoncee"] and ev["presente_vide"]["retiree"]
                                           and ev["presente_vide"]["rappel_detail"]
                                           and ev["presente_vide"]["journal"]
                                           == [[int(getattr(Qgis.MessageLevel.Info, "value", Qgis.MessageLevel.Info)),
                                                f"Étiquette vide « {ETIQUETTE} » retirée."]])
        # Étiquette portant un symbole qui n'est pas de l'extension : ni annoncée ni retirée
        autre = next(n for n in style.symbolNames() if n not in set(json.loads(chemin_reg.read_text(encoding="utf-8"))
                                                                     ["symboles"]))
        style.addTag(ETIQUETTE)
        style.tagSymbol(QgsStyle.SymbolEntity, autre, [ETIQUETTE])
        mise_a_jour_forcee()
        conf = installer_menu()
        ev["portant_un_symbole"] = {"symbole": autre, "confirmation": bool(conf), "annoncee": bool(conf) and LIGNE in conf,
                                    "gardee": ETIQUETTE in style.tags()}
        ev["portant_un_symbole"]["conforme"] = (ev["portant_un_symbole"]["confirmation"]
                                                and not ev["portant_un_symbole"]["annoncee"]
                                                and ev["portant_un_symbole"]["gardee"])
        # Étiquette absente : aucune ligne
        style.detagSymbol(QgsStyle.SymbolEntity, autre, [ETIQUETTE])
        style.remove(QgsStyle.TagEntity, style.tagId(ETIQUETTE))
        mise_a_jour_forcee()
        conf = installer_menu()
        ev["absente"] = {"confirmation": bool(conf), "annoncee": bool(conf) and LIGNE in conf}
        ev["absente"]["conforme"] = ev["absente"]["confirmation"] and not ev["absente"]["annoncee"]
        # Rien à faire : aucune confirmation, rien retiré
        style.addTag(ETIQUETTE)
        conf = installer_menu()
        ev["rien_a_faire"] = {"confirmation": bool(conf), "gardee": ETIQUETTE in style.tags(),
                              "bandeau": (lire_bandeau() or {}).get("texte")}
        ev["rien_a_faire"]["conforme"] = not ev["rien_a_faire"]["confirmation"] and ev["rien_a_faire"]["gardee"]
        decouverte["rien_a_faire_sans_la_phrase"] = (bool(ev["rien_a_faire"]["bandeau"])
                                                     and not avec_trouver(ev["rien_a_faire"]["bandeau"]))
        # Étiquette de même nom déjà dans etiquettes_creees : hors de cette règle (non annoncée)
        reg = json.loads(chemin_reg.read_text(encoding="utf-8"))
        chemin_reg.write_text(json.dumps({**reg, "etiquettes_creees": reg["etiquettes_creees"] + [ETIQUETTE],
                                          "version_bibliotheque": "000000000000"}, ensure_ascii=False),
                              encoding="utf-8")
        d_creee = noyau.diagnostiquer()
        conf = installer_menu()
        ev["creee_par_l_extension"] = {"diagnostic": d_creee["etiquette_vide_a_retirer"], "confirmation": bool(conf),
                                       "annoncee": bool(conf) and LIGNE in conf,
                                       "presente_apres_mise_a_jour": ETIQUETTE in style.tags()}
        # Option A (2026-10-13) : non annoncée par la règle de la 0.1.4, retirée à la mise à jour comme toute étiquette
        # de l'extension devenue vide (mécanisme existant)
        ev["creee_par_l_extension"]["conforme"] = (ev["creee_par_l_extension"]["diagnostic"] is None
                                                   and ev["creee_par_l_extension"]["confirmation"]
                                                   and not ev["creee_par_l_extension"]["annoncee"]
                                                   and not ev["creee_par_l_extension"]["presente_apres_mise_a_jour"])
        ev["conforme"] = all(v["conforme"] for v in ev.values() if isinstance(v, dict))

    if nom_essai == "seconde_installation":
        n0 = len(questions)
        extension.actions["installer"].trigger()
        attendre()
        res["seconde"] = {"questions": questions[n0:], "ecarts": ecarts(apres, etat()), "bandeau": lire_bandeau()}
        decouverte["rien_a_faire_sans_la_phrase"] = (bool(res["seconde"]["bandeau"])
                                                     and not avec_trouver(res["seconde"]["bandeau"]["texte"]))
        sv["seconde_installation_copie_inchangee"] = copie_inchangee()
        sv["fichiers_bak"] = sorted(f.name for f in base.parent.glob("*.bak"))
        # Remise en état sans symbole réécrit : seul le dossier de SVG manque
        QgsSettings().setValue(noyau.CLE_SVG, [c for c in noyau.chemins_svg()
                                               if not noyau._meme_chemin(c, noyau.DOSSIER_SVG)])
        n0 = len(questions)
        extension.actions["installer"].trigger()
        attendre()
        remplacees["remise_en_etat_sans_symbole_reecrit"] = phrase_remplacees(questions[n0:])
        # Remise en état avec un symbole réécrit : étiquette ajoutée à la main à un symbole de l'extension
        style.tagSymbol(QgsStyle.SymbolEntity, noyau.lire_registre()["symboles"][0], ["essai remise en état"])
        n0 = len(questions)
        extension.actions["installer"].trigger()
        attendre()
        remplacees["remise_en_etat_symbole_reecrit"] = phrase_remplacees(questions[n0:])
        # Mise à jour de version : registre d'une version antérieure de la bibliothèque (la seule version de l'extension
        # ne demande plus de mise à jour depuis la 0.1.3)
        reg_actuel = json.loads(chemin_reg.read_text(encoding="utf-8"))
        chemin_reg.write_text(json.dumps({**reg_actuel, "version": "0.0.9", "version_bibliotheque": "000000000000"},
                                         ensure_ascii=False), encoding="utf-8")
        n0 = len(questions)
        extension.actions["installer"].trigger()
        attendre()
        remplacees["mise_a_jour_de_version"] = phrase_remplacees(questions[n0:])
        bandeau_maj = lire_bandeau() or {}
        decouverte["bandeau_mise_a_jour_finit_par_la_phrase"] = bandeau_maj.get("texte", "").replace(
            " ", " ").endswith(TROUVER)
        decouverte["detail_mise_a_jour_sans_la_phrase"] = not any(avec_trouver(x) for x in
                                                               (detail_du_bandeau() or {}).get("textes", []))

    if nom_essai in ("desinstallation", "apres_resource_sharing", "apres_import_manuel", "apres_ancienne_version"):
        n0 = len(questions)
        extension.actions["desinstaller"].trigger()
        attendre()
        fin = etat()
        res["desinstallation"] = {"clics": 1 + 1 + (len(questions) - n0), "questions": questions[n0:],
                                  "etat": resume(fin), "ecarts_depuis_depart": ecarts(depart, fin),
                                  "ecarts_depuis_profil_neuf": ecarts(etat_neuf, fin),
                                  "bandeau_de_fin": lire_bandeau(), "fenetre_detail": detail_du_bandeau()}
        res["menu"]["apres_desinstallation"] = menu()
        des = res["desinstallation"]
        decouverte["desinstallation_sans_la_phrase"] = (
            bool(des["bandeau_de_fin"]) and not avec_trouver(des["bandeau_de_fin"]["texte"])
            and not any(avec_trouver(x) for x in (des["fenetre_detail"] or {}).get("textes", [])))
        # Désinstallation sans installation : entrée de menu grisée ; si elle est quand même déclenchée, rien ne change
        n0 = len(questions)
        extension.actions["desinstaller"].trigger()
        attendre()
        res["desinstallation_repetee"] = {"questions": questions[n0:], "ecarts": ecarts(fin, etat())}
        if nom_essai == "desinstallation":
            n = len(fenetres_ouvertes)
            extension.actions["a_propos"].trigger()
            res["a_propos_apres_desinstallation"] = (lire_fenetre(fenetres_ouvertes[n])
                                                    if len(fenetres_ouvertes) > n else None)
        bandeau["redemarrage_apres_desinstallation"] = redemarrer()
        sv["apres_desinstallation_copie_gardee"] = copie_inchangee()
        if nom_essai == "desinstallation":
            # Réinstallation après désinstallation : la copie existante n'est pas remplacée
            n0 = len(questions)
            extension.actions["installer"].trigger()
            attendre()
            res["reinstallation_fenetre_detail"] = detail_du_bandeau()
            reg2 = json.loads((Path(QgsApplication.qgisSettingsDirPath()) / f"{NOM}.json").read_text(encoding="utf-8"))
            sv["reinstallation"] = {"copie_inchangee": copie_inchangee(),
                                    "registre_meme_copie": reg2.get("sauvegarde") == str(copie),
                                    "annonce_copie_existante": any("installation précédente" in q["texte"]
                                                                   for q in questions[n0:]),
                                    "fichiers_bak": sorted(f.name for f in base.parent.glob("*.bak"))}

    if nom_essai in ("registre_tronque", "registre_vide"):
        # Registre abîmé à la main, puis extension rechargée (comme au démarrage suivant de QGIS)
        extension.unload()
        if nom_essai == "registre_tronque":
            octets = chemin_reg.read_bytes()
            chemin_reg.write_bytes(octets[:len(octets) // 2])
        else:
            chemin_reg.write_text("{}", encoding="utf-8")
        n_journal, n_erreurs = len(journal), len(erreurs)
        try:
            extension = brancher(module.classFactory(iface))
            extension.initGui()
            attendre()
            initgui = True
        except Exception as e:
            initgui = repr(e)
        corrompus = sorted(f.name for f in chemin_reg.parent.glob(chemin_reg.name + ".*.corrompu"))
        ri = res["registre_illisible"] = {
            "initgui_sans_erreur": initgui is True, "desinstaller_grise": not extension.actions["desinstaller"].isEnabled(),
            "corrompu_existe": len(corrompus) == 1, "fichiers_corrompus": corrompus, "registre_retire": not chemin_reg.exists(),
            "journal_signale": any("Registre illisible" in m for _, _, m in journal[n_journal:])}
        if nom_essai == "registre_vide":
            n = len(fenetres_ouvertes)
            extension.actions["a_propos"].trigger()          # « À propos » sans registre lisible
            attendre(0.1)
            ri["a_propos_construite"] = len(fenetres_ouvertes) > n
            extension.desinstaller()                         # appel direct (l'entrée de menu est grisée)
            attendre(0.1)
        ri["erreurs_python_apres_rechargement"] = erreurs[n_erreurs:]
        # Nouvelle installation : les symboles déjà présents sont repris comme un import manuel
        n0 = len(questions)
        extension.actions["installer"].trigger()
        attendre()
        ri["reinstallation_annonce_reprise"] = any("importés à la main" in q["texte"] for q in questions[n0:])
        ri["reinstallation_registre_lisible"] = noyau.lire_registre() is not None
        ri["reinstallation_bandeau"] = (lire_bandeau() or {}).get("texte")
        ri["conforme"] = (ri["initgui_sans_erreur"] and ri["desinstaller_grise"] and ri["corrompu_existe"]
                          and ri["registre_retire"] and ri["journal_signale"] and not ri["erreurs_python_apres_rechargement"]
                          and ri["reinstallation_annonce_reprise"] and ri["reinstallation_registre_lisible"]
                          and ri.get("a_propos_construite", True))
    if nom_essai == "sauvegarde_tronquee":
        # Copie de sauvegarde tronquée à la main, puis désinstallation et réinstallation
        octets = copie.read_bytes()
        copie.write_bytes(octets[:len(octets) // 2])
        extension.actions["desinstaller"].trigger()
        attendre()
        extension.actions["installer"].trigger()
        attendre()
        invalides = sorted(f.name for f in copie.parent.glob(copie.name + ".*.invalide"))
        partiel = copie.with_name(copie.name + ".partiel")
        lue = lire_copie(copie) if copie.exists() else {}
        st = res["sauvegarde_tronquee"] = {
            "invalide_existe": len(invalides) == 1, "fichiers_invalides": invalides, "nouvelle_copie_integre": lue.get("integrite") == "ok",
            "symboles_dans_la_copie": lue.get("symboles"), "partiel_absent": not partiel.exists(),
            "fichiers_de_sauvegarde": sorted(f.name for f in base.parent.glob(base.name + ".avant_icones_ao*"))}
        st["conforme"] = st["invalide_existe"] and st["nouvelle_copie_integre"] and st["partiel_absent"]
    if nom_essai == "date_sauvegarde":
        aujourdhui = time.strftime("%d/%m/%Y", time.gmtime())
        affiches = (detail_installation or {}).get("textes", [])
        ds = res["date_sauvegarde"] = {
            "date_du_jour": aujourdhui, "date_reculee": res["bibliotheque"]["date_reculee"],
            "copie_du_jour_affichee": any(f"Copie du {aujourdhui}" in x for x in affiches),
            "date_reculee_absente": not any(res["bibliotheque"]["date_reculee"] in x for x in affiches)}
        ds["conforme"] = ds["copie_du_jour_affichee"] and ds["date_reculee_absente"]
    attendus = {"premiere_installation": False, "import_manuel": True, "remise_en_etat_sans_symbole_reecrit": False,
                "remise_en_etat_symbole_reecrit": True, "mise_a_jour_de_version": True}
    if decouverte:
        # Nulle part ailleurs que dans le bandeau : ni fenêtres, ni confirmations, ni menus, ni messages
        decouverte["absente_hors_bandeau"] = not any(avec_trouver(x) for o, x in textes if o != "bandeau")
        decouverte["conforme"] = all(decouverte.values())
    if remplacees:
        remplacees["conforme"] = all(v is not None and v["phrase"] is attendus[k] for k, v in remplacees.items())
    extension.unload()
    res["confirmations"] = confirmations
    res["textes_affiches"] = sorted({x for _, x in textes})
    res["anomalies_textes"] = sorted({f"{o} : {a} : {x[:80]}" for o, x in textes
                                      for a in anomalies_texte(x, o != "fenêtre")})
    res["journal"] = journal
    res["erreurs_python"] = erreurs
    print("RESULTAT " + json.dumps(res, ensure_ascii=False), flush=True)
    for f in fenetres_ouvertes:                   # fenêtres relevées : libérées avant la fermeture de QGIS
        f.deleteLater()
    attendre(0.2)
    app.exitQgis()


def controles_statiques(zip_extension):
    """Contrôles du ZIP sans QGIS : metadata.txt, icon.png, chaînes du code de l'extension."""
    import ast, configparser, re, zipfile
    import xml.etree.ElementTree as ET
    res = {}
    with zipfile.ZipFile(zip_extension) as z:
        noms = z.namelist()
        meta = configparser.ConfigParser()
        meta.read_string(z.read(f"{NOM}/metadata.txt").decode("utf-8"))
        g = meta["general"]
        about = g.get("about", "")
        res["metadata"] = {
            "name": g.get("name"), "name_conforme": g.get("name") == NOM_AFFICHE,
            "about_sans_groupes": "groupe" not in about.lower(),
            "experimental": g.get("experimental"), "version": g.get("version"), "icon": g.get("icon"),
            "version_attendue": g.get("version") == VERSION,
            "qgisMinimumVersion": g.get("qgisMinimumVersion"), "supportsQt6": g.get("supportsQt6"),
            "liens": {k: g.get(k) for k in ("homepage", "tracker", "repository")},
            "liens_conformes": (g.get("homepage") == DEPOT and g.get("repository") == DEPOT
                                and g.get("tracker") == DEPOT + "/issues"),
            "email_conforme": g.get("email") == EMAIL,
            # description en anglais (lot B1) : longueur des phrases seulement, pas les règles des mots français
            "anomalies": sorted({f"{k} : {a}" for k in ("name", "about", "tags")
                                 for a in anomalies_texte(g.get(k, ""))}
                                | {f"description : {a}" for a in anomalies_texte(g.get("description", ""))
                                   if a.startswith("phrase de ")})}     # changelog : contrôlé ligne par ligne
        manifeste = json.loads(z.read(f"{NOM}/donnees/manifeste.json").decode("utf-8"))
        res["metadata"]["changelog"] = g.get("changelog")
        # Fiche du gestionnaire d'extensions (0.1.5), lue comme QGIS (configparser) : textes entiers, auteur, chiffres
        # égaux à ceux de la bibliothèque du ZIP (symboles par type de géométrie, total du manifeste)
        types = [s.get("type") for s in ET.fromstring(z.read(f"{NOM}/donnees/icones_ao.xml")).find("symbols")]
        par_type = {"points": types.count("marker"), "lignes": types.count("line"), "surfaces": types.count("fill")}
        description, tags = g.get("description", ""), [x.strip() for x in g.get("tags", "").split(",") if x.strip()]
        chiffres_about = re.search(r"(\d+) symboles de points, (\d+) de lignes et (\d+) de surfaces", about)
        chiffre_description = re.search(r"(\d+) cartographic symbols", description)
        fiche = res["fiche"] = {
            "about_lignes": len(about.split("\n")),
            "tags": tags, "nombre_tags": len(tags), "legende_dans_les_tags": "légende" in tags, "auteur": g.get("author"),
            "sans_registre_ni_manifeste": not any(re.search(r"(?i)\b(registre|manifeste)\b", x)
                                                  for x in (description, about, g.get("tags", ""))),
            "symboles_par_type": par_type, "total_manifeste": manifeste.get("nombre_symboles"),
            "chiffres_about": [int(x) for x in chiffres_about.groups()] if chiffres_about else None,
            "chiffre_description": int(chiffre_description.group(1)) if chiffre_description else None,
            "description_phrases": len([x for x in re.split(r"(?<=[.?])\s+", description.strip()) if x]),
            "description_classement": "sorted by domain, status and type" in description}
        fiche["chiffres_conformes"] = (fiche["chiffres_about"] == [par_type["points"], par_type["lignes"],
                                                                   par_type["surfaces"]]
                                       and fiche["chiffre_description"] == fiche["total_manifeste"] == len(types))
        # Journal des versions (changelog) : au moins un en-tête « Version X.Y.Z: », le premier égal à la version de
        # metadata.txt, les suivants décroissants ; éléments « * », 100 caractères au plus par ligne ; règles de texte
        # appliquées ligne par ligne (un élément = une phrase). Avant publication : une seule entrée de synthèse
        lignes = g.get("changelog", "").split("\n")
        entetes = [re.fullmatch(r"Version (\d+)\.(\d+)\.(\d+):", l.strip()) for l in lignes]
        versions = [tuple(int(x) for x in e.groups()) for e in entetes if e]
        fiche["journal"] = {
            "versions": [".".join(map(str, v)) for v in versions],
            "decroissant": versions == sorted(versions, reverse=True) and len(set(versions)) == len(versions),
            "premier_egal_a_la_version": bool(versions) and ".".join(map(str, versions[0])) == g.get("version"),
            "lignes_non_conformes": [l for l, e in zip(lignes, entetes)
                                     if not e and l.strip() and not l.strip().startswith("* ")],
            "lignes_trop_longues": [l for l in lignes if len(l.strip()) > 100],
            "anomalies": sorted({f"{a} : {l.strip()[:60]}" for l in lignes for a in anomalies_texte(l.strip())})}
        fiche["journal"]["conforme"] = (len(versions) >= 1 and fiche["journal"]["decroissant"]
                                        and fiche["journal"]["premier_egal_a_la_version"]
                                        and not fiche["journal"]["lignes_non_conformes"]
                                        and not fiche["journal"]["lignes_trop_longues"]
                                        and not fiche["journal"]["anomalies"])
        fiche["conforme"] = (fiche["about_lignes"] == 4 and fiche["nombre_tags"] == 8
                             and fiche["description_phrases"] == 1 and fiche["description_classement"]
                             and fiche["legende_dans_les_tags"] and fiche["auteur"] == AUTEUR
                             and fiche["sans_registre_ni_manifeste"] and fiche["chiffres_conformes"]
                             and fiche["journal"]["conforme"])
        # Licences (lot B1) : GPL v2 (texte de la FSF) dans LICENSE, notice CC BY 4.0 des symboles, en-tête SPDX
        gpl = z.read(f"{NOM}/LICENSE").decode("utf-8") if f"{NOM}/LICENSE" in noms else ""
        cc = (z.read(f"{NOM}/LICENSE_SYMBOLES.txt").decode("utf-8") if f"{NOM}/LICENSE_SYMBOLES.txt" in noms
              else "")
        py = [n for n in noms if n.endswith(".py")]
        res["licences"] = {"gpl_v2": (gpl.lstrip().startswith("GNU GENERAL PUBLIC LICENSE")
                                      and "Version 2, June 1991" in gpl),
                           "symboles_cc_by": ("CC BY 4.0" in cc and AUTEUR in cc
                                              and "https://creativecommons.org/licenses/by/4.0/" in cc),
                           "spdx_absent": [n for n in py if z.read(n).decode("utf-8").split("\n", 1)[0] != SPDX]}
        res["licences"]["conforme"] = (res["licences"]["gpl_v2"] and res["licences"]["symboles_cc_by"]
                                       and not res["licences"]["spdx_absent"])
        logo = z.read(f"{NOM}/logo.svg") if f"{NOM}/logo.svg" in noms else b""
        res["logo"] = {"dans_le_zip": bool(logo), "svg": b"<svg" in logo[:200]}
        sys.path.insert(0, str(RACINE / "scripts"))
        from construire_extension import version_bibliotheque
        xml = z.read(f"{NOM}/donnees/icones_ao.xml")
        crlf = xml.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        vb = res["version_bibliotheque"] = {"manifeste": manifeste.get("version_bibliotheque"),
                                            "fichier": version_bibliotheque(xml), "copie_crlf": version_bibliotheque(crlf),
                                            "copie_en_crlf": crlf.count(b"\r\n") == crlf.count(b"\n") > 0}
        vb["conforme"] = vb["manifeste"] == vb["fichier"] == vb["copie_crlf"] and vb["copie_en_crlf"]
        png = z.read(f"{NOM}/icon.png") if f"{NOM}/icon.png" in noms else b""
        res["icone"] = {"dans_le_zip": bool(png), "declaree": g.get("icon") == "icon.png",
                        "taille": (int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")) if png else None}
        # Chaînes du code : toutes celles de extension.py et fenetres.py (hors docstrings et noms techniques sans
        # espace), et celles des textes de noyau.py (fonctions texte_*, messages d'ErreurInstallation)
        chaines = []
        for fichier in ("extension.py", "fenetres.py", "noyau.py"):
            if f"{NOM}/{fichier}" not in noms:
                continue
            arbre = ast.parse(z.read(f"{NOM}/{fichier}").decode("utf-8"))
            docstrings = {id(n.body[0].value) for n in ast.walk(arbre)
                          if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body
                          and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
            if fichier == "noyau.py":
                zones = [n for n in ast.walk(arbre) if (isinstance(n, ast.FunctionDef) and n.name.startswith("texte_"))
                         or (isinstance(n, ast.Raise) and "ErreurInstallation" in ast.dump(n))]
            else:
                zones = [arbre]
            for zone in zones:
                for n in ast.walk(zone):
                    if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docstrings \
                            and " " in n.value.strip():
                        chaines.append((fichier, n.lineno, n.value))
        res["chaines_du_code"] = len(chaines)
        res["anomalies_chaines"] = sorted({f"{f}:{l} : {a} : {c[:60]}" for f, l, c in chaines
                                           for a in anomalies_texte(c)})
    return res


def controle_noms(zip_extension, env):
    """Noms des symboles du XML du ZIP : uniques sans tenir compte de la casse, aucun égal à un ancien nom
    (anciens_noms du manifeste), code entre parenthèses ; lignes dans le sélecteur (scripts/mesurer_noms.py : 3 lignes au
    plus sous QGIS 3.44, référence, calibrage vérifié ; 4.0 indicatif) et ordre de la liste du sélecteur (pour chaque
    code et chaque type de symbole, la version en couleur juste avant la mono), sous 3.44 et 4.0."""
    import re, tempfile, zipfile
    import xml.etree.ElementTree as ET
    with zipfile.ZipFile(zip_extension) as z:
        contenu = z.read(f"{NOM}/donnees/icones_ao.xml")
        manifeste = json.loads(z.read(f"{NOM}/donnees/manifeste.json").decode("utf-8"))
    dossier = Path(tempfile.mkdtemp(prefix="noms_", dir=RACINE / "build" / "extension"))
    xml = dossier / "icones_ao.xml"
    xml.write_bytes(contenu)
    motif = re.compile(r"\(([A-Z]{3}-\d{2}(?:-[FI])?)\)")
    symboles = [(s.get("name"), s.get("type"), (s.get("tags") or "").split(","))
                for s in ET.fromstring(contenu).find("symbols")]
    noms = [n for n, _, _ in symboles]
    vus, doublons = set(), []
    for n in noms:
        (doublons.append(n) if n.casefold() in vus else vus.add(n.casefold()))
    anciens = {n.casefold() for n in manifeste["anciens_noms"]}
    res = {"nombre": len(noms), "doublons": doublons, "egaux_a_un_ancien_nom": [n for n in noms if n.casefold() in anciens],
           "sans_code": [n for n in noms if not motif.search(n)]}
    for version, lanceur in QGIS.items():
        p = subprocess.run([lanceur, str(RACINE / "scripts" / "mesurer_noms.py"), "--xml", str(xml)], cwd=RACINE, env=env,
                           capture_output=True)
        ligne = next((l for l in p.stdout.decode("utf-8", "replace").splitlines() if l.startswith("RESULTAT ")), None)
        if ligne is None:
            res[version] = {"echec": p.stderr.decode("utf-8", "replace")[-2000:]}
            continue
        m = json.loads(ligne[len("RESULTAT "):])
        mal_ranges, n_paires = [], 0
        for type_, liste in m["ordre"].items():
            position = {n: i for i, n in enumerate(liste)}
            paires = {}
            for n, t, tags in symboles:
                if t == type_ and motif.search(n):
                    paires.setdefault(motif.search(n).group(1), {})["mono" if "Type : monochrome" in tags else "couleur"] = n
            for code, d in paires.items():
                n_paires += 1
                if position.get(d.get("mono"), -1) != position.get(d.get("couleur"), -2) + 1:
                    mal_ranges.append(f"{code} ({type_})")
        res[version] = {"qgis": m["qgis"], "cellule": m["cellule"], "calibrage_conforme": m["calibrage_conforme"],
                        "calibrage": {k: [v["lignes"], v["visibles"]] for k, v in m["calibrage"].items()},
                        "noms_au_dela_de_3_lignes": sorted(n for n, x in m["noms"].items() if x["lignes"] > m["lignes_max"]),
                        "lignes_max_mesurees": max(x["lignes"] for x in m["noms"].values()),
                        "paires": n_paires, "paires_mal_rangees": mal_ranges,
                        "lignes": {n: x["lignes"] for n, x in m["noms"].items()}}
    shutil.rmtree(dossier, ignore_errors=True)
    ref = res.get("3.44", {})
    res["conforme"] = (not res["doublons"] and not res["egaux_a_un_ancien_nom"] and not res["sans_code"]
                       and bool(ref.get("calibrage_conforme")) and "noms_au_dela_de_3_lignes" in ref
                       and not ref["noms_au_dela_de_3_lignes"]
                       and all("echec" not in res[v] and not res[v]["paires_mal_rangees"] for v in QGIS))
    return res


def captures(serie, zip_extension, xml_ancien, suffixe=""):
    """Captures de revue : chaque fenêtre construite par l'extension, rendue en image sans être affichée
    (ensurePolished, adjustSize, grab), dans un profil séparé ; build/extension/revue/captures/<version>/."""
    sys.path.insert(0, str(RACINE / "scripts"))
    import env_qgis
    env_qgis.isoler_profil(f"extension/{serie}/captures{suffixe}")
    import zipfile
    from qgis.core import Qgis, QgsApplication, QgsStyle
    from qgis.PyQt.QtWidgets import QLabel, QPushButton, QScrollArea
    app = QgsApplication([], True)
    app.initQgis()
    dossier_ext = Path(QgsApplication.qgisSettingsDirPath()) / "python" / "plugins"
    dossier_ext.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_extension) as z:
        z.extractall(dossier_ext)
    sys.path.insert(0, str(dossier_ext))
    fenetres = __import__(f"{NOM}.fenetres").fenetres
    noyau = sys.modules[f"{NOM}.noyau"]
    version = Qgis.version().split("-")[0].rsplit(".", 1)[0]
    sortie = RACINE / "build" / "extension" / "revue" / "captures" / f"{version}{suffixe}"
    sortie.mkdir(parents=True, exist_ok=True)
    from qgis.PyQt.QtGui import QGuiApplication
    res = {"qgis": Qgis.version(), "dossier": sortie.relative_to(RACINE).as_posix(),
           "densite_ecran": QGuiApplication.primaryScreen().devicePixelRatio(),
           "ecran_disponible": [QGuiApplication.primaryScreen().availableGeometry().width(),
                                QGuiApplication.primaryScreen().availableGeometry().height()]}

    def capturer(nom, w):
        w.ensurePolished()
        w.adjustSize()
        app.processEvents()
        assert w.grab().save(str(sortie / f"{nom}.png"), "PNG"), nom
        logos = [x.pixmap() for x in w.findChildren(QLabel, "logo")]
        coupes = [x.text()[:50] for x in w.findChildren(QLabel)
                  if x.wordWrap() and x.text() and x.height() < x.heightForWidth(x.width())]
        retour = [x.text() for x in w.findChildren(QLabel) if x.text().startswith("Pour revenir")]
        contenu = w.layout().totalHeightForWidth(w._largeur)         # hauteur minimale du contenu à sa largeur
        res[nom] = {"largeur": w.width(), "hauteur": w.height(), "zones_de_defilement": len(w.findChildren(QScrollArea)),
                    "textes_coupes": coupes,
                    "phrase_de_retour_complete": (all(x.endswith("sont perdus.") for x in retour) if retour else None),
                    "hauteur_proposee": w.sizeHint().height(), "hauteur_contenu": contenu, "hauteur_min": w.minimumHeight(),
                    "ecart_proposee_contenu": abs(w.sizeHint().height() - contenu),
                    "blanc_sous_les_boutons": w.height() - max(b.mapTo(w, b.rect().bottomLeft()).y() + 1
                                                               for b in w.findChildren(QPushButton) if b.isVisibleTo(w)),
                    "logo": [{"pixels": [x.width(), x.height()], "densite": x.devicePixelRatio(), "vide": x.isNull()}
                             for x in logos]}
        w.deleteLater()

    style = QgsStyle.defaultStyle()
    capturer("a_propos_non_installe", fenetres.a_propos())
    capturer("confirmation_installation", fenetres.confirmation(fenetres.contenu_confirmation(noyau.diagnostiquer())))
    # Ancienne version importée à la main : la même confirmation, avec son bloc d'avertissements
    temp = QgsStyle()
    temp.createMemoryDatabase()
    temp.importXml(str(xml_ancien))
    for n in temp.symbolNames():
        style.addSymbol(n, temp.symbol(n).clone(), True)
        style.tagSymbol(QgsStyle.SymbolEntity, n, temp.tagsOfSymbol(QgsStyle.SymbolEntity, n))
    capturer("confirmation_installation_avertissements",
             fenetres.confirmation(fenetres.contenu_confirmation(noyau.diagnostiquer())))
    rapport = noyau.installer()
    capturer("detail_installation_sauvegarde_creee", fenetres.detail_installation(rapport))
    capturer("a_propos_installe", fenetres.a_propos())
    capturer("confirmation_desinstallation", fenetres.confirmation(fenetres.contenu_desinstallation(
        noyau.lire_registre())))
    capturer("detail_desinstallation", fenetres.detail_desinstallation(noyau.desinstaller()))
    # Réinstallation : la copie existe déjà, aucune nouvelle copie
    capturer("detail_installation_sans_sauvegarde_creee", fenetres.detail_installation(noyau.installer()))
    # Mise à jour depuis une version antérieure : 97 symboles renommés (« … monochrome » devenu « … mono ») et 3 retirés
    registre = noyau.lire_registre()
    anciens = [n[:-len(" mono")] + " monochrome" for n in registre["symboles"] if n.endswith(" mono")]
    registre.update(version="0.1.0", symboles=registre["symboles"] + anciens + [f"Ancien symbole (ZZZ-0{i})" for i in range(3)])
    noyau._ecrire_atomique(noyau.chemin_registre(), json.dumps(registre, ensure_ascii=False))
    capturer("confirmation_mise_a_jour_noms", fenetres.confirmation(fenetres.contenu_confirmation(noyau.diagnostiquer())))
    capturer("detail_mise_a_jour_noms", fenetres.detail_installation(noyau.installer()))
    registre = noyau.lire_registre()
    registre["etat"] = noyau.EN_COURS
    noyau._ecrire_atomique(noyau.chemin_registre(), json.dumps(registre, ensure_ascii=False))
    capturer("confirmation_installation_interrompue",
             fenetres.confirmation(fenetres.contenu_confirmation(noyau.diagnostiquer())))
    # Étiquette vide « icones_ao » (ancien import manuel) annoncée puis rappelée dans le détail, lors d'une mise à jour
    registre = {k: v for k, v in noyau.lire_registre().items() if k != "etat"}
    registre["version_bibliotheque"] = "000000000000"
    noyau._ecrire_atomique(noyau.chemin_registre(), json.dumps(registre, ensure_ascii=False))
    style.addTag("icones_ao")
    capturer("confirmation_etiquette_vide", fenetres.confirmation(fenetres.contenu_confirmation(noyau.diagnostiquer())))
    capturer("detail_etiquette_vide", fenetres.detail_installation(noyau.installer()))
    app.processEvents()
    print("RESULTAT " + json.dumps(res, ensure_ascii=False), flush=True)
    app.exitQgis()


def exec_reel(serie, zip_extension):
    """Vrai exec() des fenêtres de l'extension (sans remplacer confirmer ni ouvrir) : Entrée, Échap ou clic, envoyés
    par un minuteur à QApplication.activeModalWidget() ; un chien de garde referme toute fenêtre restée ouverte."""
    sys.path.insert(0, str(RACINE / "scripts"))
    import env_qgis
    env_qgis.isoler_profil(f"extension/{serie}/exec")
    import zipfile
    from unittest import mock
    from qgis.core import Qgis, QgsApplication
    from qgis.gui import QgisInterface, QgsMessageBar
    from qgis.PyQt.QtCore import Qt, QTimer
    from qgis.PyQt.QtTest import QTest
    from qgis.PyQt.QtWidgets import QApplication, QDialog, QMainWindow, QPushButton
    app = QgsApplication([], True)
    app.initQgis()
    dossier_ext = Path(QgsApplication.qgisSettingsDirPath()) / "python" / "plugins"
    dossier_ext.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_extension) as z:
        z.extractall(dossier_ext)
    sys.path.insert(0, str(dossier_ext))
    module = __import__(NOM)
    fenetres = __import__(f"{NOM}.fenetres").fenetres
    noyau = sys.modules[f"{NOM}.noyau"]
    principale = QMainWindow()
    iface = mock.Mock(spec=QgisInterface)
    iface.mainWindow.return_value = principale
    iface.messageBar.return_value = QgsMessageBar(principale)
    extension = module.classFactory(iface)            # sans initGui : ni menu ni bandeau, seulement les fenêtres
    erreurs = []
    sys.excepthook = lambda t, v, tb: erreurs.append(f"{t.__name__}: {v}")
    res = {"qgis": Qgis.version(), "essais": []}

    def programmer(action, releve, reste=60):
        """Agit sur la fenêtre modale active dès qu'elle est ouverte (nouvel essai toutes les 100 ms)."""
        def agir():
            w = QApplication.activeModalWidget()
            if w is None:
                if reste > 0:
                    programmer(action, releve, reste - 1)
                return
            focus = QApplication.focusWidget()
            releve["focus_a_l_ouverture"] = (focus.text() if isinstance(focus, QPushButton)
                                             else type(focus).__name__ if focus else None)
            releve["bouton_par_defaut"] = next((b.text() for b in w.findChildren(QPushButton) if b.isDefault()), None)
            releve["titre"] = w.windowTitle()
            cible = focus if focus is not None and w.isAncestorOf(focus) else w
            if action == "Entrée":
                QTest.keyClick(cible, Qt.Key.Key_Return)
            elif action == "Échap":
                QTest.keyClick(cible, Qt.Key.Key_Escape)
            else:                                     # clic sur le bouton d'action (ou « Fermer »)
                w.findChild(QPushButton, "accepter").click()
        QTimer.singleShot(100, agir)

    def garde():
        """Chien de garde : referme une fenêtre restée ouverte (l'essai échoue alors, sans bloquer)."""
        for w in QApplication.topLevelWidgets():
            if isinstance(w, QDialog) and w.isVisible():
                res["essais"].append({"chien_de_garde": w.windowTitle()})
                w.reject()

    from qgis.PyQt import sip
    from qgis.PyQt.QtCore import QCoreApplication, QEvent
    crees = []                                        # toutes les fenêtres construites par fenetres._fenetre
    _fenetre_origine = fenetres._fenetre

    def _fenetre_relevee(*a, **k):
        resultat = _fenetre_origine(*a, **k)
        crees.append(resultat[0])
        return resultat
    fenetres._fenetre = _fenetre_relevee

    def essai(nom, action, appel, attendu=None):
        releve = {"fenetre": nom, "action": action}
        n_crees = len(crees)
        programmer(action, releve)
        minuteur = QTimer()
        minuteur.setSingleShot(True)
        minuteur.timeout.connect(garde)
        minuteur.start(10000)
        try:
            resultat = appel()
        except Exception as e:                        # une erreur à l'ouverture ou à la fermeture
            resultat = f"exception {e!r}"
        minuteur.stop()
        releve["resultat"] = resultat
        releve["fenetres_encore_ouvertes"] = sum(1 for w in QApplication.topLevelWidgets()
                                                 if isinstance(w, QDialog) and w.isVisible())
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        releve["liste_vide"] = not extension.fenetres
        releve["fenetres_detruites"] = bool(crees[n_crees:]) and all(sip.isdeleted(w) for w in crees[n_crees:])
        libre = releve["liste_vide"] and releve["fenetres_detruites"]
        if attendu is not None:
            releve["conforme"] = resultat is attendu and releve["fenetres_encore_ouvertes"] == 0 and libre
        else:
            releve["conforme"] = resultat is None and releve["fenetres_encore_ouvertes"] == 0 and libre
        res["essais"].append(releve)

    installation = fenetres.contenu_confirmation(noyau.diagnostiquer())
    desinstallation = fenetres.contenu_desinstallation({"symboles": [""] * len(noyau.diagnostiquer()["voulus"])})
    for action, attendu_inst, attendu_des in (("Entrée", True, False), ("Échap", False, False), ("clic", True, True)):
        essai("confirmation d'installation", action, lambda: extension.confirmer(installation), attendu_inst)
        essai("confirmation de désinstallation", action, lambda: extension.confirmer(desinstallation), attendu_des)
    rapport = noyau.installer()
    fenetres_detail = (("détail d'installation", lambda: fenetres.detail_installation(rapport, principale)),
                       ("« À propos »", lambda: fenetres.a_propos(principale)))
    for nom, fabrique in fenetres_detail:
        for action in ("clic", "Échap"):
            essai(nom, "Fermer" if action == "clic" else action, lambda: extension.ouvrir(fabrique()))
    rapport_des = noyau.desinstaller()
    for action in ("clic", "Échap"):
        essai("détail de désinstallation", "Fermer" if action == "clic" else action,
              lambda: extension.ouvrir(fenetres.detail_desinstallation(rapport_des, principale)))
    res["erreurs_python"] = erreurs
    res["tous_conformes"] = all(e.get("conforme") for e in res["essais"])
    print("RESULTAT " + json.dumps(res, ensure_ascii=False), flush=True)
    for w in extension.fenetres:
        w.deleteLater()
    app.processEvents()
    app.exitQgis()


def controle_consignes(zip_extension):
    """Consignes du testeur : nom du ZIP actuel cité, aucun « installateur » dans le texte."""
    import re
    page = RACINE / "build" / "extension" / "consignes_testeur.html"
    if not page.exists():
        return {"page": False}
    texte = re.sub(r"<[^>]+>", " ", page.read_text(encoding="utf-8"))
    return {"page": True, "nom_du_zip_cite": Path(zip_extension).name in texte,
            "installateur_absent": "installateur" not in texte.lower()}


def gestionnaire(sous_dossier):
    """QGIS sans interface, profil séparé, interface simulée (menus relevés, vraie barre de bandeaux) et gestionnaire
    d'extensions de QGIS (pyplugin_installer) : (app, installateur, iface, plugins, dossier des extensions, style)."""
    sys.path.insert(0, str(RACINE / "scripts"))
    import env_qgis
    env_qgis.isoler_profil(sous_dossier)
    from unittest import mock
    from qgis.core import Qgis, QgsApplication, QgsStyle
    from qgis.gui import QgisInterface, QgsMessageBar
    from qgis.PyQt.QtWidgets import QMainWindow, QMessageBox
    app = QgsApplication([], True)
    app.initQgis()
    fenetre = QMainWindow()
    iface = mock.Mock(spec=QgisInterface)
    iface.mainWindow.return_value = fenetre
    iface.messageBar.return_value = QgsMessageBar(fenetre)
    for nom in ("question", "information", "warning", "critical"):
        setattr(QMessageBox, nom, staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes))
    import qgis.utils
    qgis.utils.iface = iface
    # Ce que QGIS règle lui-même au démarrage de l'interface (QgsPythonUtils) : dossier des extensions du profil
    qgis.utils.HOME_PLUGIN_PATH = str(Path(QgsApplication.qgisSettingsDirPath()) / "python" / "plugins")
    qgis.utils.plugin_paths[:] = [qgis.utils.HOME_PLUGIN_PATH]
    os.makedirs(qgis.utils.HOME_PLUGIN_PATH, exist_ok=True)
    sys.path.insert(0, qgis.utils.HOME_PLUGIN_PATH)
    # Réglages « plugin-manager » : déclarés par l'application QGIS (gestionnaire d'extensions, en C++), absents d'un
    # script ; déclarés ici avec les mêmes clés pour que pyplugin_installer fonctionne
    from qgis.core import (QgsSettingsTree, QgsSettingsEntryBool, QgsSettingsEntryString, QgsSettingsEntryStringList,
                           QgsSettingsEntryVariant)
    noeud = QgsSettingsTree.node("plugin-manager") or QgsSettingsTree.treeRoot().createChildNode("plugin-manager")
    reglages = [QgsSettingsEntryBool("automatically-check-for-updates", noeud, False),
                QgsSettingsEntryBool("allow-experimental", noeud, False),
                QgsSettingsEntryBool("allow-deprecated", noeud, False),
                QgsSettingsEntryString("last-zip-directory", noeud, ""),
                QgsSettingsEntryVariant("check-on-start-last-date", noeud, None),
                QgsSettingsEntryStringList("seen-plugins", noeud, [])]
    from pyplugin_installer.installer_data import repositories, plugins
    repositories.setCheckingOnStart(False)        # aucune recherche réseau des dépôts d'extensions
    from pyplugin_installer.installer import QgsPluginInstaller
    installateur = QgsPluginInstaller()
    installateur.reglages_essai = reglages       # gardés en vie aussi longtemps que l'installateur
    return app, installateur, iface, plugins, Path(qgis.utils.HOME_PLUGIN_PATH), QgsStyle.defaultStyle()


def lire_bandeau_de(barre):
    """Bandeau affiché en dernier : titre, texte, boutons ; None s'il n'y en a pas."""
    from qgis.PyQt.QtWidgets import QPushButton
    item = barre.currentItem()
    if item is None:
        return None
    return {"titre": item.title(), "texte": item.text(),
            "boutons": [x.text() for x in item.findChildren(QPushButton) if x.text()]}


def mise_a_jour(serie, zip_precedent, zip_nouveau):
    """Profil séparé : ZIP précédent puis ZIP actuel, installés par le code de QGIS (pyplugin_installer)."""
    app, installateur, iface, plugins, dossier, style = gestionnaire(f"extension/{serie}/mise_a_jour_"
                                                                     f"{Path(zip_precedent).stem}")
    import qgis.utils
    from qgis.core import Qgis, QgsApplication, QgsSettings, QgsStyle

    def releve():
        plugins.getAllInstalled()
        plugins.rebuild()
        nos = {k: v for k, v in plugins.all().items() if k.startswith("icones_ao")}
        e = nos.get(NOM, {})
        registre = Path(QgsApplication.qgisSettingsDirPath()) / f"{NOM}.json"
        return {"dossiers": sorted(p.name for p in dossier.iterdir() if p.is_dir() and p.name.startswith("icones_ao")),
                "entrees": sorted(nos), "nom": e.get("name"), "icone": Path(e.get("icon") or "").name,
                "version": e.get("version_installed"), "chargee": NOM in qgis.utils.plugins,
                "active": NOM in qgis.utils.active_plugins,
                "registre": registre.read_text(encoding="utf-8") if registre.exists() else None,
                "symboles": sorted((n, tuple(sorted(style.tagsOfSymbol(QgsStyle.SymbolEntity, n))))
                                   for n in style.symbolNames()),
                "preferences": (dossier / NOM / "preferences.json").exists(),
                "preference_reglages": QgsSettings().value("icones_ao/bandeau", None)}

    def sans_fenetre(ext, confirmations):
        """Confirmations relevées et acceptées, fenêtres de détail non ouvertes (exec bloquerait l'essai)."""
        ext.confirmer = lambda contenu: confirmations.append(contenu) or True
        ext.ouvrir = lambda f: f.deleteLater()
        return ext

    res = {"qgis": Qgis.version(), "zip_precedent": Path(zip_precedent).name}
    res["zip_precedent_installe"] = installateur.installFromZipFile(str(zip_precedent))
    # Les symboles sont installés par l'extension précédente, comme le ferait l'utilisateur
    sans_fenetre(qgis.utils.plugins[NOM], []).installer()
    avant = releve()
    iface.messageBar().clearWidgets()
    res["zip_nouveau_installe"] = installateur.installFromZipFile(str(zip_nouveau))
    for _ in range(20):
        app.processEvents()
    res["bandeau_apres_mise_a_jour_de_l_extension"] = lire_bandeau_de(iface.messageBar())
    apres = releve()
    noyau = sys.modules[f"{NOM}.noyau"]
    res.update({"avant": {k: v for k, v in avant.items() if k not in ("registre", "symboles")},
                "apres": {k: v for k, v in apres.items() if k not in ("registre", "symboles")},
                "symboles_avant": len(avant["symboles"]), "symboles_apres": len(apres["symboles"]),
                "un_seul_dossier": apres["dossiers"] == [NOM], "une_seule_entree": apres["entrees"] == [NOM],
                "nom_mis_a_jour": apres["nom"] == NOM_AFFICHE, "icone_mise_a_jour": apres["icone"] == "icon.png",
                "registre_intact": avant["registre"] is not None and avant["registre"] == apres["registre"],
                "symboles_intacts": avant["symboles"] == apres["symboles"],
                "nouvelle_extension_fenetres": hasattr(sys.modules.get(f"{NOM}.fenetres"), "detail_installation")})
    # Installation par la nouvelle extension (menu « Installer ») : mise à jour des symboles
    d = noyau.diagnostiquer()
    copie = Path(json.loads(avant["registre"])["sauvegarde"])
    copie_avant = (empreinte(copie), copie.stat().st_mtime_ns) if copie.is_file() else None
    confirmations = []
    sans_fenetre(qgis.utils.plugins[NOM], confirmations).installer()
    fin = releve()
    registre_fin = json.loads(fin["registre"]) if fin["registre"] else {}
    # Symboles de l'extension (registres avant et après) ; la bibliothèque contient aussi ceux de QGIS
    noms_avant, noms_fin = set(json.loads(avant["registre"])["symboles"]), set(registre_fin.get("symboles", []))
    dans_la_bibliotheque = {n for n, _ in fin["symboles"]}
    texte = "\n".join([c["phrase"]] + c["details"] + c["avertissements"]) if (c := (confirmations or [None])[-1]) else ""
    maj = res["mise_a_jour_des_symboles"] = {
        "version_differente": d["version_differente"], "perimes": len(d["perimes"]), "a_ajouter": len(d["a_ajouter"]),
        "retires": len(noms_avant - noms_fin), "ajoutes": len(noms_fin - noms_avant), "gardes": len(noms_avant & noms_fin),
        "symboles_fin": len(noms_fin), "registre_version": registre_fin.get("version"),
        "retires_absents": not (noms_avant - noms_fin) & dans_la_bibliotheque,
        "nouveaux_presents": noms_fin <= dans_la_bibliotheque,
        "copie_gardee": copie_avant is not None and copie.is_file() and (empreinte(copie), copie.stat().st_mtime_ns) == copie_avant,
        "copie_unique": sorted(f.name for f in copie.parent.glob("*.avant_icones_ao*")),
        "confirmation": texte,
        "phrase_mise_a_jour": (confirmations[-1]["phrase"] if confirmations else None),
        "phrase_remplacees": "sont remplacées" in texte, "phrase_changent_de_nom": "changent de nom" in texte,
        "rien_a_faire_ensuite": noyau.diagnostiquer()["rien_a_faire"]}
    res["preference_lue_apres_mise_a_jour"] = noyau.lire_preference()
    version_avant = json.loads(avant["registre"])["version"]
    version_fin = noyau.manifeste()["version"]
    import zipfile
    with zipfile.ZipFile(zip_precedent) as z:
        vb_precedent = json.loads(z.read(f"{NOM}/donnees/manifeste.json").decode("utf-8")).get("version_bibliotheque")
    maj["meme_bibliotheque"] = vb_precedent == noyau.manifeste().get("version_bibliotheque")
    if maj["meme_bibliotheque"]:
        # Même bibliothèque : aucune invitation, rien à faire, registre et symboles inchangés
        maj["conforme"] = (not maj["version_differente"] and not confirmations and maj["registre_version"] == version_avant
                           and maj["gardes"] == len(noms_avant) == maj["symboles_fin"] and maj["copie_gardee"]
                           and maj["rien_a_faire_ensuite"] and res["bandeau_apres_mise_a_jour_de_l_extension"] is None)
        print("RESULTAT " + json.dumps(res, ensure_ascii=False), flush=True)
        app.exitQgis()
        return
    maj["conforme"] = (maj["version_differente"] and maj["retires"] == maj["perimes"] == maj["ajoutes"] == maj["a_ajouter"]
                       and maj["symboles_fin"] == len(noms_avant) and maj["registre_version"] == version_fin
                       and maj["retires_absents"] and maj["nouveaux_presents"]
                       and maj["copie_gardee"] and maj["phrase_remplacees"]
                       and maj["phrase_changent_de_nom"] == (maj["perimes"] > 0)
                       and maj["phrase_mise_a_jour"] == f"Mettre à jour les symboles, de la version {version_avant} à la "
                                                       f"version {version_fin} ?" and maj["rien_a_faire_ensuite"]
                       and (res["bandeau_apres_mise_a_jour_de_l_extension"] or {}).get("texte")
                       == "Une nouvelle version des symboles est disponible.")
    print("RESULTAT " + json.dumps(res, ensure_ascii=False), flush=True)
    app.exitQgis()


def migration(scenario, serie, zip_precedent, zip_nouveau):
    """Préférences de la 0.1.5 (preferences.json, dans le dossier de l'extension) et version actuelle (réglages du
    profil, icones_ao/), dans un profil réel : ZIP 0.1.5 installé par le gestionnaire d'extensions, symboles installés
    puis désinstallés par la 0.1.5 (preferences.json écrit, registre absent : seule la préférence empêche l'invitation),
    puis selon le scénario :
    - « sur_place » : fichiers de la version actuelle décompressés par-dessus le dossier (preferences.json gardé, comme
      une copie à la main), extension rechargée : la préférence doit être importée, le fichier gardé, aucune invitation ;
    - « gestionnaire » : mise à jour par le gestionnaire d'extensions (installFromZipFile), qui supprime le dossier
      avant de décompresser : preferences.json disparaît, rien à importer ;
    - « reference_0_1_5 » : même chose avec le ZIP 0.1.5 réinstallé sur lui-même (comportement de la 0.1.5)."""
    app, installateur, iface, plugins, dossier, style = gestionnaire(f"extension/{serie}/migration_{scenario}")
    import qgis.utils, zipfile
    from qgis.core import Qgis, QgsSettings
    erreurs = []
    sys.excepthook = lambda t, v, tb: erreurs.append(f"{t.__name__}: {v}")
    barre = iface.messageBar()

    def attendre():
        for _ in range(20):
            app.processEvents()

    def releve():
        noyau = sys.modules.get(f"{NOM}.noyau")
        return {"version": json.loads((dossier / NOM / "donnees" / "manifeste.json").read_text(encoding="utf-8"))["version"],
                "preferences_json": (dossier / NOM / "preferences.json").exists(),
                "reglage_bandeau": QgsSettings().value("icones_ao/bandeau", None),
                "preference_lue": noyau.lire_preference() if noyau else None,
                "bandeau": (lire_bandeau_de(barre) or {}).get("texte")}

    res = {"qgis": Qgis.version(), "scenario": scenario, "zip_precedent": Path(zip_precedent).name}
    res["zip_precedent_installe"] = installateur.installFromZipFile(str(zip_precedent))
    attendre()
    ext = qgis.utils.plugins[NOM]
    ext.confirmer = lambda contenu: True
    ext.ouvrir = lambda f: f.deleteLater()
    ext.installer()
    ext.desinstaller()
    res["avant"] = releve()
    barre.clearWidgets()
    if scenario == "sur_place":
        with zipfile.ZipFile(zip_nouveau) as z:
            z.extractall(dossier)
        qgis.utils.reloadPlugin(NOM)
    else:
        installateur.installFromZipFile(str(zip_nouveau if scenario == "gestionnaire" else zip_precedent))
    attendre()
    res["apres"] = releve()
    a, p = res["avant"], res["apres"]
    attendus = {"sur_place": p["preferences_json"] and p["reglage_bandeau"] == "installation_faite"
                and p["preference_lue"] == "installation_faite" and p["bandeau"] is None,
                "gestionnaire": not p["preferences_json"] and p["reglage_bandeau"] is None and p["preference_lue"] is None
                and p["bandeau"] == "Les symboles ne sont pas encore dans votre bibliothèque.",
                "reference_0_1_5": not p["preferences_json"] and p["preference_lue"] is None
                and p["bandeau"] == "Les symboles ne sont pas encore dans votre bibliothèque."}
    res["erreurs_python"] = erreurs
    res["conforme"] = (a["preferences_json"] and a["preference_lue"] == "installation_faite" and a["version"] == "0.1.5"
                       and attendus[scenario] and not erreurs)
    print("RESULTAT " + json.dumps(res, ensure_ascii=False), flush=True)
    app.exitQgis()


def session(serie, zip_extension):
    """Profil séparé : désinstallation puis réinstallation de l'extension dans la même session, par le gestionnaire
    d'extensions de QGIS, selon l'état du registre. Pour chaque cas : entrées de menu retirées et recréées (une seule
    fois chacune), bandeau d'invitation affiché, erreurs Python."""
    app, installateur, iface, plugins, dossier, style = gestionnaire(f"extension/{serie}/session")
    import qgis.utils
    from qgis.core import Qgis, QgsApplication, QgsSettings
    erreurs, journal = [], []
    sys.excepthook = lambda t, v, tb: erreurs.append(f"{t.__name__}: {v}")
    log = QgsApplication.messageLog()
    signal = getattr(log, "messageReceivedWithFormat", None) or log.messageReceived
    signal.connect(lambda msg, tag, niveau, *_: journal.append((tag, int(getattr(niveau, "value", niveau)), msg)))
    barre = iface.messageBar()
    chemin_reg = Path(QgsApplication.qgisSettingsDirPath()) / f"{NOM}.json"
    INSTALLER = "Les symboles ne sont pas encore dans votre bibliothèque."
    METTRE_A_JOUR = "Une nouvelle version des symboles est disponible."
    BOUTONS_INSTALLER = ["Installer", "Plus tard", "Ne plus proposer"]
    BOUTONS_METTRE_A_JOUR = ["Mettre à jour", "Plus tard", "Ne plus proposer"]
    REPRENDRE = "L’installation des symboles n’est pas terminée."
    BOUTONS_REPRENDRE = ["Reprendre", "Plus tard", "Ne plus proposer"]

    def attendre():
        for _ in range(20):
            app.processEvents()

    def menus():
        return ([c.args[1].text() for c in iface.addPluginToMenu.call_args_list],
                [c.args[1].text() for c in iface.removePluginMenu.call_args_list])

    def extension():
        return qgis.utils.plugins.get(NOM)

    def relancer(entre_les_deux=None, desinstaller=True):
        """Désinstallation (uninstallPlugin) puis installation du ZIP (installFromZipFile) ; relevé des menus et du
        bandeau. entre_les_deux : fonction appelée quand l'extension est désinstallée."""
        ajouts, retraits = menus()
        n_erreurs = len(erreurs)
        if desinstaller and extension() is not None:
            installateur.uninstallPlugin(NOM, quiet=True)
        if entre_les_deux:
            entre_les_deux()
        barre.clearWidgets()
        installateur.installFromZipFile(str(zip_extension))
        attendre()
        ajouts2, retraits2 = menus()
        return {"menus_retires": retraits2[len(retraits):], "menus_ajoutes": ajouts2[len(ajouts):],
                "bandeau": lire_bandeau_de(barre), "active": NOM in qgis.utils.active_plugins,
                "erreurs_python": erreurs[n_erreurs:]}

    def cliquer(texte):
        """Clic sur un bouton du bandeau affiché ; confirmations acceptées et relevées, fenêtres de détail non ouvertes."""
        from qgis.PyQt.QtWidgets import QPushButton
        confirmations = []
        ext = extension()
        ext.confirmer = lambda contenu: confirmations.append(contenu["phrase"]) or True
        ext.ouvrir = lambda f: f.deleteLater()
        next(b for b in barre.currentItem().findChildren(QPushButton) if b.text() == texte).click()
        attendre()
        return confirmations

    def registre(**champs):
        """Registre écrit à la main (symboles : aucun ; version_bibliotheque absente si None)."""
        contenu = {"extension": NOM, "version": "0.1.0", "symboles": [], "etiquettes_creees": []}
        contenu.update({k: v for k, v in champs.items() if v is not None})
        for k, v in champs.items():
            if v is None:
                contenu.pop(k, None)
        chemin_reg.write_text(json.dumps(contenu, ensure_ascii=False), encoding="utf-8")

    MENUS = ["Installer ou mettre à jour les symboles", "Désinstaller les symboles", "À propos"]

    def conforme_menus(c, retires=True):
        return c["menus_ajoutes"] == MENUS and c["menus_retires"] == (MENUS if retires else []) and c["active"]

    def texte(c):
        return (c["bandeau"] or {}).get("texte")

    cas = {}
    # 1. Première installation de l'extension, profil neuf : invitation à installer
    c = cas["installation_profil_neuf"] = relancer(desinstaller=False)
    c["conforme"] = (conforme_menus(c, retires=False) and texte(c) == INSTALLER
                     and c["bandeau"]["boutons"] == BOUTONS_INSTALLER and c["bandeau"]["titre"] == NOM_AFFICHE + "\u00a0:"
                     and not c["erreurs_python"])
    # 2. Registre 0.1.0 (sans version de bibliothèque) laissé par une version précédente : invitation à mettre à jour
    c = cas["registre_0_1_0"] = relancer(lambda: registre(version="0.1.0"))
    c["confirmation"] = cliquer("Mettre à jour") if texte(c) == METTRE_A_JOUR else None
    version = json.loads((dossier / NOM / "donnees" / "manifeste.json").read_text(encoding="utf-8"))
    c["registre_apres"] = {k: v for k, v in json.loads(chemin_reg.read_text(encoding="utf-8")).items()
                           if k in ("version", "version_bibliotheque")} if chemin_reg.exists() else None
    c["conforme"] = (conforme_menus(c) and texte(c) == METTRE_A_JOUR and c["bandeau"]["boutons"] == BOUTONS_METTRE_A_JOUR
                     and c["confirmation"] == [f"Mettre à jour les symboles, de la version 0.1.0 à la version "
                                               f"{version['version']} ?"]
                     and c["registre_apres"] == {"version": version["version"],
                                                 "version_bibliotheque": version["version_bibliotheque"]}
                     and not c["erreurs_python"])
    # 3. Registre à jour : aucun bandeau
    c = cas["registre_a_jour"] = relancer()
    c["conforme"] = conforme_menus(c) and c["bandeau"] is None and not c["erreurs_python"]
    # 3 bis. Registre « en cours » (installation interrompue) : bandeau de reprise, bouton « Reprendre »
    en_cours = {**json.loads(chemin_reg.read_text(encoding="utf-8")), "etat": "en_cours"}
    c = cas["registre_en_cours"] = relancer(
        lambda: chemin_reg.write_text(json.dumps(en_cours, ensure_ascii=False), encoding="utf-8"))
    c["confirmation"] = cliquer("Reprendre") if texte(c) == REPRENDRE else None
    c["registre_apres"] = json.loads(chemin_reg.read_text(encoding="utf-8")).get("etat", "finalisé")
    c["conforme"] = (conforme_menus(c) and texte(c) == REPRENDRE and c["bandeau"]["boutons"] == BOUTONS_REPRENDRE
                     and c["confirmation"] == [f"Reprendre l’installation des {version['nombre_symboles']} symboles ?"]
                     and c["registre_apres"] == "finalisé" and not c["erreurs_python"])
    # 4. Registre 0.1.1 (sans version de bibliothèque) : invitation, mise à jour d'après la version de l'extension
    sans_version = json.loads(chemin_reg.read_text(encoding="utf-8"))
    sans_version.pop("version_bibliotheque")
    registre_011 = {**sans_version, "version": "0.1.1"}
    c = cas["registre_0_1_1_sans_version_de_bibliotheque"] = relancer(
        lambda: chemin_reg.write_text(json.dumps(registre_011, ensure_ascii=False), encoding="utf-8"))
    c["confirmation"] = cliquer("Mettre à jour") if texte(c) == METTRE_A_JOUR else None
    c["conforme"] = (conforme_menus(c) and texte(c) == METTRE_A_JOUR
                     and c["confirmation"] == [f"Mettre à jour les symboles, de la version 0.1.1 à la version "
                                               f"{version['version']} ?"] and not c["erreurs_python"])
    # 4 bis. Registre de la version actuelle de l'extension, sans version de bibliothèque : invitation ; rien à
    #        réinstaller (même extension) ; le registre reçoit la version de bibliothèque ; plus d'invitation ensuite
    c = cas["registre_meme_version_sans_version_de_bibliotheque"] = relancer(
        lambda: chemin_reg.write_text(json.dumps(sans_version, ensure_ascii=False), encoding="utf-8"))
    c["confirmation"] = cliquer("Mettre à jour") if texte(c) == METTRE_A_JOUR else None
    c["bandeau_apres"] = texte({"bandeau": lire_bandeau_de(barre)})
    c["registre_apres"] = json.loads(chemin_reg.read_text(encoding="utf-8")).get("version_bibliotheque")
    c["redemarrage"] = relancer()
    c["conforme"] = (conforme_menus(c) and texte(c) == METTRE_A_JOUR and c["confirmation"] == []
                     and c["bandeau_apres"] == f"Les symboles (version {version['version']}) sont déjà installés."
                     and c["registre_apres"] == version["version_bibliotheque"]
                     and c["redemarrage"]["bandeau"] is None and not c["erreurs_python"])
    # 5. « Ne plus proposer », lié à la version de la bibliothèque
    c = cas["ne_plus_proposer"] = relancer(
        lambda: chemin_reg.write_text(json.dumps(sans_version, ensure_ascii=False), encoding="utf-8"))
    c["bandeau_avant"] = texte(c)
    cliquer("Ne plus proposer")
    c["reglage"] = QgsSettings().value("icones_ao_installateur/ne_plus_proposer", "")
    c["apres_reinstallation"] = relancer()
    # Bibliothèque d'une version plus récente (manifeste de l'extension installée modifié), extension rechargée
    manifeste = dossier / NOM / "donnees" / "manifeste.json"
    m = json.loads(manifeste.read_text(encoding="utf-8"))
    m["version_bibliotheque"] = "f" * 12
    manifeste.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
    ajouts, retraits = menus()
    barre.clearWidgets()
    qgis.utils.reloadPlugin(NOM)
    attendre()
    ajouts2, retraits2 = menus()
    c["version_plus_recente"] = {"menus_retires": retraits2[len(retraits):], "menus_ajoutes": ajouts2[len(ajouts):],
                                 "bandeau": lire_bandeau_de(barre), "active": NOM in qgis.utils.active_plugins,
                                 "erreurs_python": []}
    c["conforme"] = (c["bandeau_avant"] == METTRE_A_JOUR and c["reglage"] == version["version_bibliotheque"]
                     and c["apres_reinstallation"]["bandeau"] is None and conforme_menus(c["apres_reinstallation"])
                     and texte(c["version_plus_recente"]) == METTRE_A_JOUR and conforme_menus(c["version_plus_recente"])
                     and not c["erreurs_python"])
    QgsSettings().remove("icones_ao_installateur/ne_plus_proposer")
    # 6. Registre illisible (tronqué) : mis de côté, aucune erreur ; aucune invitation, car la trace d'une installation
    #    (réglages du profil, 0.1.6) survit à la réinstallation de l'extension
    def tronquer():
        octets = chemin_reg.read_bytes()
        chemin_reg.write_bytes(octets[:len(octets) // 2])
    c = cas["registre_illisible"] = relancer(tronquer)
    c["corrompu"] = len(list(chemin_reg.parent.glob(chemin_reg.name + ".*.corrompu"))) >= 1
    c["conforme"] = (conforme_menus(c) and c["bandeau"] is None and c["corrompu"] and not chemin_reg.exists()
                     and not c["erreurs_python"])
    # 7. Manifeste absent, illisible, sans version de bibliothèque (extension rechargée) : aucune invitation, menus
    #    créés, aucune erreur, une ligne au journal
    original = manifeste.read_bytes()
    sans_vb = json.loads(original.decode("utf-8"))
    sans_vb.pop("version_bibliotheque")
    defauts = (("absent", lambda: manifeste.unlink()),
               ("illisible", lambda: manifeste.write_text('{"version": "0.1', encoding="utf-8")),
               ("sans_version_de_bibliotheque",
                lambda: manifeste.write_text(json.dumps(sans_vb, ensure_ascii=False), encoding="utf-8")))
    for nom_defaut, abimer in defauts:
        manifeste.write_bytes(original)
        abimer()
        ajouts, retraits = menus()
        n_erreurs, n_journal = len(erreurs), len(journal)
        barre.clearWidgets()
        qgis.utils.reloadPlugin(NOM)
        attendre()
        ajouts2, retraits2 = menus()
        c = cas[f"manifeste_{nom_defaut}"] = {
            "menus_retires": retraits2[len(retraits):], "menus_ajoutes": ajouts2[len(ajouts):],
            "bandeau": lire_bandeau_de(barre), "active": NOM in qgis.utils.active_plugins,
            "erreurs_python": erreurs[n_erreurs:],
            "journal": [m for _, _, m in journal[n_journal:] if "Invitation au démarrage non évaluée" in m]}
        # « À propos » avec ce manifeste : construit sans exception, version de repli si le manifeste est illisible
        from qgis.PyQt.QtWidgets import QLabel
        try:
            fenetre_ap = sys.modules[f"{NOM}.fenetres"].a_propos()
            c["a_propos_version"] = next((x.text() for x in fenetre_ap.findChildren(QLabel)
                                          if x.text().startswith("Version")), None)
            fenetre_ap.deleteLater()
        except Exception as e:
            c["a_propos_version"] = f"exception : {e!r}"
        attendu = "Version inconnue" if nom_defaut in ("absent", "illisible") else f"Version {version['version']}"
        c["conforme"] = (conforme_menus(c) and c["bandeau"] is None and not c["erreurs_python"]
                         and len(c["journal"]) == 1 and c["a_propos_version"] == attendu)
    manifeste.write_bytes(original)
    # 8. noyau.invitation() n'appelle pas diagnostiquer() : remplacé par une fonction qui lève une erreur ; registre
    #    absent et trace d'une installation présente (0.1.6) : aucune invitation
    module_noyau = sys.modules[f"{NOM}.noyau"]
    appels = []

    def interdit(*a, **k):
        appels.append(1)
        raise RuntimeError("diagnostiquer() appelé au démarrage")
    diagnostiquer_original = module_noyau.diagnostiquer
    module_noyau.diagnostiquer = interdit
    try:
        n_erreurs, n_journal = len(erreurs), len(journal)
        try:
            etat, levee = module_noyau.invitation(), None
        except Exception as e:
            etat, levee = None, repr(e)
        barre.clearWidgets()
        extension().inviter()                     # même module noyau que l'extension chargée
        attendre()
    finally:
        module_noyau.diagnostiquer = diagnostiquer_original
    c = cas["invitation_sans_diagnostic"] = {
        "etat": etat, "exception": levee, "appels_a_diagnostiquer": len(appels), "bandeau": lire_bandeau_de(barre),
        "erreurs_python": erreurs[n_erreurs:], "journal": [[tag, m] for tag, _, m in journal[n_journal:]]}
    # Le journal reçoit aussi la copie du bandeau (QgsMessageBar) : seule une ligne « non évaluée » serait un échec
    c["conforme"] = (levee is None and not appels and etat is None
                     and c["bandeau"] is None and not c["erreurs_python"]
                     and not any("Invitation au démarrage non évaluée" in m for _, m in c["journal"]))
    res = {"qgis": Qgis.version(), "cas": cas, "erreurs_python": erreurs,
           "conforme": all(x["conforme"] for x in cas.values())}
    print("RESULTAT " + json.dumps(res, ensure_ascii=False), flush=True)
    app.exitQgis()


def equivalence(serie, zip_extension, fichier_noyau_avant):
    """Profil séparé : la même suite d'actions avec le cœur de la version précédente (fichier_noyau_avant) et celui
    de la version actuelle, chacun sur une bibliothèque neuve (fichier SQLite) ; relevé après chaque étape des
    symboles et de leurs étiquettes, des étiquettes, des chemins SVG et du registre (hors date et chemin de la copie)."""
    sys.path.insert(0, str(RACINE / "scripts"))
    import env_qgis, importlib, zipfile
    profil = env_qgis.isoler_profil(f"extension/{serie}/equivalence")
    from qgis.core import Qgis, QgsApplication, QgsSettings, QgsStyle
    app = QgsApplication([], True)
    app.initQgis()
    dossier_ext = Path(QgsApplication.qgisSettingsDirPath()) / "python" / "plugins"
    dossier_ext.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_extension) as z:
        z.extractall(dossier_ext)
    shutil.copyfile(fichier_noyau_avant, dossier_ext / NOM / "noyau_avant.py")
    sys.path.insert(0, str(dossier_ext))
    cores = {"avant": importlib.import_module(f"{NOM}.noyau_avant"), "apres": importlib.import_module(f"{NOM}.noyau")}

    def releve(style, noyau):
        reg = noyau.lire_registre()
        return {"symboles": sorted([n, sorted(style.tagsOfSymbol(QgsStyle.SymbolEntity, n))] for n in style.symbolNames()),
                "etiquettes": sorted(style.tags()), "chemins_svg": noyau.chemins_svg(),
                "registre": {k: v for k, v in reg.items() if k not in ("date", "sauvegarde")} if reg else None}

    res = {"qgis": Qgis.version(), "etapes": {}, "durees": {}}
    for cle, noyau in cores.items():
        QgsSettings().remove(noyau.CLE_SVG)
        noyau.chemin_registre().unlink(missing_ok=True)
        base = Path(profil) / f"equivalence_{cle}.db"
        style = QgsStyle()
        assert style.createDatabase(str(base)) and style.load(str(base)), base
        etapes, durees = {}, {}

        def etape(nom, action):
            debut = time.perf_counter()
            action()
            durees[nom] = round(time.perf_counter() - debut, 3)
            etapes[nom] = releve(style, noyau)

        etape("installation", lambda: noyau.installer(style))
        etape("seconde_installation", lambda: noyau.installer(style))

        def registre_010():
            reg = noyau.lire_registre()
            reg.pop("version_bibliotheque", None)
            noyau._ecrire_atomique(noyau.chemin_registre(), json.dumps({**reg, "version": "0.1.0"}, ensure_ascii=False))
        registre_010()
        etape("mise_a_jour_depuis_0_1_0", lambda: noyau.installer(style))
        etape("desinstallation", lambda: noyau.desinstaller(style))
        res["etapes"][cle], res["durees"][cle] = etapes, durees
    avant, apres = res["etapes"]["avant"], res["etapes"]["apres"]
    res["identiques"] = {nom: avant[nom] == apres[nom] for nom in avant}
    res["differences"] = {nom: [k for k in avant[nom] if avant[nom][k] != apres[nom][k]] for nom in avant
                          if avant[nom] != apres[nom]}
    res["symboles_installes"] = len(apres["installation"]["symboles"])
    res["conforme"] = all(res["identiques"].values()) and res["symboles_installes"] > 0
    del res["etapes"]                                  # relevés volumineux : seules les comparaisons sont gardées
    print("RESULTAT " + json.dumps(res, ensure_ascii=False), flush=True)
    app.exitQgis()


def restaurer(nom_essai, serie, fichier_depart):
    """Restauration manuelle de la sauvegarde, comme la décrit le message de fin d'installation : QGIS fermé (ce
    processus ne l'a pas encore lancé), copie remplacée sur le fichier de la bibliothèque, puis QGIS ouvert et
    bibliothèque comparée à l'état de départ de l'essai (avant installation)."""
    sys.path.insert(0, str(RACINE / "scripts"))
    import env_qgis
    profil = env_qgis.isoler_profil(f"extension/{serie}/{nom_essai}")
    base = profil / "profiles" / "default" / "symbology-style.db"
    copie = base.with_name(base.name + ".avant_icones_ao.bak")
    res = {"essai": nom_essai, "copie": str(copie), "copie_existe": copie.is_file()}
    shutil.copy2(copie, base)
    from qgis.core import Qgis, QgsApplication, QgsStyle
    app = QgsApplication([], True)
    app.initQgis()
    style = QgsStyle.defaultStyle()
    depart = json.loads(Path(fichier_depart).read_text(encoding="utf-8"))
    symboles, etiquettes = sorted(style.symbolNames()), sorted(style.tags())
    res.update({"qgis": Qgis.version(), "symboles": len(symboles), "etiquettes": len(etiquettes),
                "symboles_identiques_au_depart": symboles == depart["symboles"],
                "etiquettes_identiques_au_depart": etiquettes == depart["etiquettes"],
                "copie_gardee": copie.is_file()})
    print("RESULTAT " + json.dumps(res, ensure_ascii=False), flush=True)
    app.exitQgis()


# ---------------------------------------------------------------------------------------------------------------
# Partie lancée dans le Python du venv : tous les essais, sous les deux versions, puis le rapport
# ---------------------------------------------------------------------------------------------------------------
def tout(essais=True):
    serie = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    sortie = RACINE / "build" / "extension" / "tests" / serie
    sortie.mkdir(parents=True, exist_ok=True)
    from construire_extension import NOM_ZIP
    zips = sorted((RACINE / "build" / "extension").glob(f"{NOM_ZIP}-*.zip"))
    if not zips:
        sys.exit("ZIP absent : lancer d'abord python scripts/construire_extension.py")
    zip_extension = zips[-1]
    sys.path.insert(0, str(RACINE / "scripts"))
    from construire_extension import ANCIEN_XML      # ancienne bibliothèque, copie versionnée dans le dépôt
    xml_ancien = sortie / "ancienne_icones_ao.xml"
    shutil.copyfile(RACINE / ANCIEN_XML, xml_ancien)
    env = {k: v for k, v in os.environ.items() if k not in ("QT_QPA_PLATFORM", "QGIS_CUSTOM_CONFIG_PATH",
                                                             "PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV")}
    resultats = [{"essai": "controles_statiques", **controles_statiques(zip_extension),
                  "noms": controle_noms(zip_extension, env), "consignes": controle_consignes(zip_extension)}]
    print("contrôles statiques : faits", flush=True)
    # Versions précédentes (ZIP de référence, optionnels, non versionnés) : la plus récente de precedent/ (0.1.0) et
    # celles de archives/ ; les ZIP de la version courante sont exclus. Sans ZIP de référence, les essais de mise à
    # jour sont marqués ignorés, sans échec
    import re
    courante = re.compile(rf"{re.escape(NOM_ZIP)}-{re.escape(VERSION)}(?:[_.]|$)")
    precedents = [z for z in sorted(PRECEDENT.glob(f"{NOM_ZIP}-*.zip"))[-1:] + sorted(ARCHIVES.glob(f"{NOM_ZIP}-*.zip"))
                  if not courante.match(z.stem)]
    for version, lanceur in QGIS.items():
        if not precedents:
            resultats.append({"essai": "mise_a_jour", "qgis": version, "ignore": "ZIP de référence absent"})
            print(f"{version} mise_a_jour : ignoré (ZIP de référence absent)", flush=True)
            continue
        for zip_precedent in precedents:
            p = subprocess.run([lanceur, str(Path(__file__).resolve()), "--mise-a-jour", serie, str(zip_precedent),
                                str(zip_extension)], cwd=RACINE, env=env, capture_output=True)
            ligne = next((l for l in p.stdout.decode("utf-8", "replace").splitlines() if l.startswith("RESULTAT ")),
                         None)
            resultats.append({"essai": "mise_a_jour", "qgis": version, **json.loads(ligne[len("RESULTAT "):])} if ligne
                             else {"essai": "mise_a_jour", "qgis": version, "zip_precedent": zip_precedent.name,
                                   "echec": p.stderr.decode("utf-8", "replace")[-2000:]})
            print(f"{version} mise_a_jour depuis {zip_precedent.name} : {'échec' if ligne is None else 'fait'}",
                  flush=True)
    noyau_avant = sortie / "noyau_avant.py"
    reference = json.loads(REFERENCES.read_text(encoding="utf-8"))["noyau_precedent"]
    octets = (RACINE / reference["fichier"]).read_bytes()
    if hashlib.sha256(octets).hexdigest() != reference["sha256"]:
        sys.exit(f"Empreinte inattendue pour {reference['fichier']} (références : {REFERENCES.name})")
    noyau_avant.write_bytes(octets)
    for version, lanceur in QGIS.items():
        p = subprocess.run([lanceur, str(Path(__file__).resolve()), "--equivalence", serie, str(zip_extension),
                            str(noyau_avant)], cwd=RACINE, env=env, capture_output=True)
        ligne = next((l for l in p.stdout.decode("utf-8", "replace").splitlines() if l.startswith("RESULTAT ")), None)
        resultats.append({"essai": "equivalence", "qgis": version, **json.loads(ligne[len("RESULTAT "):])} if ligne
                         else {"essai": "equivalence", "qgis": version, "echec": p.stderr.decode("utf-8", "replace")[-2000:]})
        print(f"{version} equivalence : {'échec' if ligne is None else 'fait'}", flush=True)
    zip_0_1_5 = next(iter(sorted(ARCHIVES.glob(f"{NOM_ZIP}-0.1.5_*.zip"))), None)
    for version, lanceur in QGIS.items():
        for scenario in ("sur_place", "gestionnaire", "reference_0_1_5"):
            if zip_0_1_5 is None:
                resultats.append({"essai": "migration", "qgis": version, "scenario": scenario,
                                  "ignore": "ZIP de référence absent"})
                print(f"{version} migration {scenario} : ignoré (ZIP de référence absent)", flush=True)
                continue
            p = subprocess.run([lanceur, str(Path(__file__).resolve()), "--migration", scenario, serie, str(zip_0_1_5),
                                str(zip_extension)], cwd=RACINE, env=env, capture_output=True)
            ligne = next((l for l in p.stdout.decode("utf-8", "replace").splitlines() if l.startswith("RESULTAT ")),
                         None)
            resultats.append({"essai": "migration", "qgis": version, **json.loads(ligne[len("RESULTAT "):])} if ligne
                             else {"essai": "migration", "qgis": version, "scenario": scenario,
                                   "echec": p.stderr.decode("utf-8", "replace")[-2000:]})
            print(f"{version} migration {scenario} : {'échec' if ligne is None else 'fait'}", flush=True)
    for version, lanceur in QGIS.items():
        p = subprocess.run([lanceur, str(Path(__file__).resolve()), "--session", serie, str(zip_extension)], cwd=RACINE,
                           env=env, capture_output=True)
        ligne = next((l for l in p.stdout.decode("utf-8", "replace").splitlines() if l.startswith("RESULTAT ")), None)
        resultats.append({"essai": "session", "qgis": version, **json.loads(ligne[len("RESULTAT "):])} if ligne
                         else {"essai": "session", "qgis": version, "echec": p.stderr.decode("utf-8", "replace")[-2000:]})
        print(f"{version} session : {'échec' if ligne is None else 'fait'}", flush=True)
    for version, lanceur in QGIS.items():
        for nom, options, env_essai in (("captures", ["--captures", serie, str(zip_extension), str(xml_ancien)], env),
                                        ("captures_200", ["--captures", serie, str(zip_extension), str(xml_ancien),
                                                          "-200"], {**env, "QT_SCALE_FACTOR": "2"}),
                                        ("captures_150", ["--captures", serie, str(zip_extension), str(xml_ancien),
                                                          "-150"], {**env, "QT_SCALE_FACTOR": "1.5"}),
                                        ("exec", ["--exec", serie, str(zip_extension)], env)):
            p = subprocess.run([lanceur, str(Path(__file__).resolve()), *options], cwd=RACINE, env=env_essai,
                               capture_output=True)
            ligne = next((l for l in p.stdout.decode("utf-8", "replace").splitlines() if l.startswith("RESULTAT ")),
                         None)
            resultats.append({"essai": nom, "qgis": version, **json.loads(ligne[len("RESULTAT "):])} if ligne
                             else {"essai": nom, "qgis": version, "echec": p.stderr.decode("utf-8", "replace")[-2000:]})
            print(f"{version} {nom} : {'échec' if ligne is None else 'fait'}", flush=True)
    for version, lanceur in QGIS.items():
        for nom_essai in (ESSAIS if essais else ()):
            p = subprocess.run([lanceur, str(Path(__file__).resolve()), "--essai", nom_essai,
                                serie, str(zip_extension), str(xml_ancien)],
                               cwd=RACINE, env=env, capture_output=True)
            texte = p.stdout.decode("utf-8", "replace")
            ligne = next((l for l in texte.splitlines() if l.startswith("RESULTAT ")), None)
            if ligne is None:
                resultats.append({"essai": nom_essai, "qgis": version, "echec": texte[-2000:] +
                                  p.stderr.decode("utf-8", "replace")[-2000:]})
            else:
                r = json.loads(ligne[len("RESULTAT "):])
                r["stderr"] = [l for l in p.stderr.decode("utf-8", "replace").splitlines() if l.strip()][-20:]
                if nom_essai in RESTAURES and "depart_detail" in r:
                    fichier = sortie / f"depart_{version}_{nom_essai}.json"
                    fichier.write_text(json.dumps(r.pop("depart_detail"), ensure_ascii=False), encoding="utf-8")
                    q = subprocess.run([lanceur, str(Path(__file__).resolve()), "--restaurer", nom_essai, serie,
                                        str(fichier)], cwd=RACINE, env=env, capture_output=True)
                    lr = next((l for l in q.stdout.decode("utf-8", "replace").splitlines()
                               if l.startswith("RESULTAT ")), None)
                    r["restauration"] = json.loads(lr[len("RESULTAT "):]) if lr else {
                        "echec": q.stderr.decode("utf-8", "replace")[-1500:]}
                resultats.append(r)
            print(f"{version} {nom_essai} : {'échec' if ligne is None else 'fait'}")
    (sortie / "resultats.json").write_text(json.dumps(resultats, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Résultats : {(sortie / 'resultats.json').relative_to(RACINE).as_posix()}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--sans-essais" in sys.argv:              # contrôles statiques et mise à jour seulement
        tout(essais=False)
    elif "--essai" in sys.argv:
        i = sys.argv.index("--essai")
        essai(*sys.argv[i + 1:i + 5])
    elif "--captures" in sys.argv:
        i = sys.argv.index("--captures")
        captures(*sys.argv[i + 1:i + 5])
    elif "--exec" in sys.argv:
        i = sys.argv.index("--exec")
        exec_reel(*sys.argv[i + 1:i + 3])
    elif "--mise-a-jour" in sys.argv:
        i = sys.argv.index("--mise-a-jour")
        mise_a_jour(*sys.argv[i + 1:i + 4])
    elif "--equivalence" in sys.argv:
        i = sys.argv.index("--equivalence")
        equivalence(*sys.argv[i + 1:i + 4])
    elif "--migration" in sys.argv:
        i = sys.argv.index("--migration")
        migration(*sys.argv[i + 1:i + 5])
    elif "--session" in sys.argv:
        i = sys.argv.index("--session")
        session(*sys.argv[i + 1:i + 3])
    elif "--restaurer" in sys.argv:
        i = sys.argv.index("--restaurer")
        restaurer(*sys.argv[i + 1:i + 4])
    else:
        tout()
