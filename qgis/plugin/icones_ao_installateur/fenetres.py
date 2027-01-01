# SPDX-License-Identifier: GPL-2.0-or-later
"""Fenêtres de l'extension : confirmations, détail de l'installation, détail de la désinstallation, « À propos ».

Règles des textes affichés : nom d'affichage NOM partout, apostrophe typographique, vocabulaire « symboles », phrases de
25 mots au plus, à l'indicatif présent ; aucun chemin de fichier hors du champ en lecture seule des fenêtres de détail
et « À propos ». Mise en page : marges de 20 px, 12 px entre sections, titres de section en gras par la police (jamais
de HTML), couleurs de la palette de Qt (QPalette) seulement, pour rester lisible avec un thème sombre. La couleur
secondaire (PlaceholderText) est réservée à « Version … » dans l'en-tête et à la phrase de retour en arrière de la
sauvegarde ; tout le reste est en couleur normale (WindowText). Le logo est lu dans logo.svg, à la densité de l'écran
(net à 125, 150 et 200 %) ; icon.png reste l'icône de metadata.txt et du menu.
Compatible QGIS 3.44 (Qt5) et QGIS 4 (Qt6) : imports par qgis.PyQt, énumérations sous leur forme complète.
"""
import xml.etree.ElementTree as ET  # nosec B405 : ne lit que la bibliothèque livrée avec l'extension
from pathlib import Path

from qgis.core import QgsMessageLog, QgsStyle
from qgis.PyQt.QtCore import QSize, Qt, QUrl
from qgis.PyQt.QtGui import QDesktopServices, QFontDatabase, QGuiApplication, QIcon, QPalette
from qgis.PyQt.QtWidgets import (QApplication, QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                                 QMessageBox, QPushButton, QVBoxLayout)

from . import noyau

NOM = "Icônes Afrique de l’Ouest"               # nom d'affichage, identique au champ name de metadata.txt
ICONE = Path(__file__).resolve().parent / "icon.png"     # icône de metadata.txt et du menu
LOGO = Path(__file__).resolve().parent / "logo.svg"     # logo des fenêtres (vectoriel)
LARGEUR = 560                                   # fenêtres de détail et « À propos »
LARGEUR_CONFIRMATION = 520
MARGE, ESPACE, ESPACE_SECTION, TAILLE_LOGO = 20, 12, 6, 48
# Chemin du menu de l'extension, dans les deux langues de QGIS (« À propos ») ; espaces insécables avant « > »
CHEMIN_MENU = ("Menu Extensions (Plugins en anglais)\u00a0> Icônes Afrique de l’Ouest\u00a0> Installer ou mettre "
               "à jour les symboles.")
ETAPES = ("Ouvrir le choix d’un symbole, par exemple dans Propriétés de la couche > Symbologie.",
          "Ouvrir la liste au-dessus des symboles.",
          "Choisir « Domaine : … », « Statut : … » ou « Type : … ».")
# Phrase ajoutée à la fin du bandeau de réussite d'une installation ou d'une mise à jour, jamais sur le chemin « rien
# à faire », ni après une désinstallation, ni dans les fenêtres (0.1.6)
TROUVER = ("Pour trouver un symbole, ouvrez le choix d’un symbole et filtrez par étiquette : « Domaine : … », "
           "« Statut : … » ou « Type : … ».")


# --- Éléments de mise en page -------------------------------------------------------------------------------------
def _insecables(texte):
    """Espaces insécables avant « : », « ? », « » » et après « « » : pas de « » » ni de « : » seul en début de ligne."""
    for a, b in (("« ", "«\u00a0"), (" »", "\u00a0»"), (" :", "\u00a0:"), (" ?", "\u00a0?")):
        texte = texte.replace(a, b)
    return texte


def _etiquette(texte, gras=False, echelle=1.0, secondaire=False, retour=True):
    """Texte brut (jamais interprété comme HTML) ; gras et taille par la police, couleur secondaire par la palette ;
    espaces insécables de la ponctuation double."""
    e = QLabel(_insecables(texte))
    e.setTextFormat(Qt.TextFormat.PlainText)
    e.setWordWrap(retour)
    if gras or echelle != 1.0:
        police = e.font()
        police.setBold(gras)
        if echelle != 1.0:
            police.setPointSizeF(police.pointSizeF() * echelle)
        e.setFont(police)
    if secondaire:
        palette = e.palette()
        palette.setColor(QPalette.ColorRole.WindowText, palette.color(QPalette.ColorRole.PlaceholderText))
        e.setPalette(palette)
    return e


def _pixmap_logo(taille):
    """Logo rendu depuis logo.svg à taille x densité de l'écran, marqué de cette densité : net à 125, 150, 200 %.
    Qt 6 (QGIS 4) applique déjà la densité dans QIcon.pixmap() ; Qt 5 (QGIS 3.44) ne le fait pas toujours : la densité
    n'est alors appliquée ici que si elle manque (sinon le logo serait affiché deux fois trop grand)."""
    ecran = QGuiApplication.primaryScreen()
    densite = ecran.devicePixelRatio() if ecran else 1.0
    cote = max(1, round(taille * densite))
    icone = QIcon(str(LOGO))
    image = icone.pixmap(QSize(taille, taille))
    if image.width() != cote:                       # densité non appliquée par Qt : rendu explicite à taille x densité
        image = icone.pixmap(QSize(cote, cote))
        image.setDevicePixelRatio(densite)
    return image


def _logo(taille=TAILLE_LOGO):
    e = QLabel()
    e.setObjectName("logo")
    e.setPixmap(_pixmap_logo(taille))
    e.setAlignment(Qt.AlignmentFlag.AlignTop)
    return e


class _Fenetre(QDialog):
    """Fenêtre dont la taille proposée est calculée à sa largeur : sans cela, Qt mesure la hauteur des textes à la
    ligne pour une largeur plus étroite et laisse un blanc sous les boutons, à l'ouverture comme à la capture."""

    def __init__(self, parent, largeur):
        super().__init__(parent)
        self._largeur = largeur
        self.bouton_par_defaut = None

    def showEvent(self, evenement):
        """À l'ouverture, le focus va au bouton par défaut (et non au premier champ, celui du chemin)."""
        super().showEvent(evenement)
        if self.bouton_par_defaut is not None:
            self.bouton_par_defaut.setFocus()

    def sizeHint(self):
        largeur = max(self._largeur, self.width() if self.isVisible() else 0)
        layout = self.layout()
        hauteur = layout.totalHeightForWidth(largeur)       # hauteur du contenu à cette largeur
        if hauteur <= 0:                                    # layout sans hauteur dépendant de la largeur
            hauteur = layout.sizeHint().height()
        return QSize(largeur, hauteur)


def _fenetre(parent, largeur=LARGEUR):
    """Fenêtre modale, redimensionnable, titrée du nom d'affichage, avec l'icône de l'extension."""
    d = _Fenetre(parent, largeur)
    d.setWindowTitle(NOM)
    d.setWindowIcon(QIcon(str(LOGO)))
    d.setModal(True)
    d.setSizeGripEnabled(True)
    d.setMinimumWidth(largeur)
    d.resize(largeur, d.height())
    layout = QVBoxLayout(d)
    layout.setContentsMargins(MARGE, MARGE, MARGE, MARGE)
    layout.setSpacing(ESPACE)
    return d, layout


def _version_affichee():
    """« Version 0.1.3 », lue dans le manifeste ; « Version inconnue » s'il est absent ou illisible (journalisé)."""
    try:
        return f"Version {noyau.manifeste()['version']}"
    except Exception as e:                       # une fenêtre ne doit pas échouer pour un manifeste abîmé
        QgsMessageLog.logMessage(f"Version de l’extension illisible pour l’en-tête : {e!r}", NOM)
        return "Version inconnue"


def message(texte, erreur=False, parent=None):
    """Boîte de message titrée du nom d'affichage, en texte brut (jamais interprété comme HTML, le texte pouvant
    venir d'une erreur) ; à ouvrir par ExtensionIconesAO.ouvrir()."""
    boite = QMessageBox(parent)
    boite.setWindowTitle(NOM)
    boite.setIcon(QMessageBox.Icon.Critical if erreur else QMessageBox.Icon.Information)
    boite.setTextFormat(Qt.TextFormat.PlainText)
    boite.setText(texte)
    boite.setStandardButtons(QMessageBox.StandardButton.Ok)
    return boite


def _entete(layout):
    """Logo, nom en plus grand et en gras, version en texte secondaire, filet de séparation."""
    ligne = QHBoxLayout()
    ligne.setSpacing(ESPACE)
    ligne.addWidget(_logo())
    textes = QVBoxLayout()
    textes.setSpacing(2)
    textes.addWidget(_etiquette(NOM, gras=True, echelle=1.4))
    textes.addWidget(_etiquette(_version_affichee(), secondaire=True))
    textes.addStretch(1)
    ligne.addLayout(textes, 1)
    layout.addLayout(ligne)
    filet = QFrame()
    filet.setFrameShape(QFrame.Shape.HLine)
    filet.setFrameShadow(QFrame.Shadow.Sunken)
    layout.addWidget(filet)


def _section(layout, titre):
    """Section : titre en gras, puis son contenu (renvoyé) ; 12 px entre sections."""
    bloc = QVBoxLayout()
    bloc.setSpacing(ESPACE_SECTION)
    bloc.addWidget(_etiquette(titre, gras=True))
    layout.addLayout(bloc)
    return bloc


def _tableau(bloc, lignes):
    """Tableau à deux colonnes : libellé à gauche, valeur alignée à droite."""
    grille = QGridLayout()
    grille.setHorizontalSpacing(ESPACE)
    grille.setVerticalSpacing(4)
    for i, (libelle, valeur) in enumerate(lignes):
        grille.addWidget(_etiquette(libelle), i, 0)
        v = _etiquette(str(valeur), retour=False)
        v.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        grille.addWidget(v, i, 1)
    grille.setColumnStretch(0, 1)
    bloc.addLayout(grille)


def _etapes(layout):
    bloc = _section(layout, "Où trouver les symboles")
    grille = QGridLayout()
    grille.setHorizontalSpacing(8)
    grille.setVerticalSpacing(4)
    for i, etape in enumerate(ETAPES):
        numero = _etiquette(str(i + 1), retour=False)
        numero.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        grille.addWidget(numero, i, 0)
        grille.addWidget(_etiquette(etape), i, 1)
    grille.setColumnStretch(1, 1)
    bloc.addLayout(grille)


def _chemin(bloc, chemin):
    """Chemin en police à chasse fixe, dans un champ en lecture seule ; boutons secondaires."""
    champ = QLineEdit(str(chemin))
    champ.setReadOnly(True)
    champ.setObjectName("chemin_sauvegarde")
    champ.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
    champ.setCursorPosition(0)
    bloc.addWidget(champ)
    boutons = QHBoxLayout()
    copier = QPushButton("Copier le chemin")
    copier.clicked.connect(lambda: QApplication.clipboard().setText(str(chemin)))
    ouvrir = QPushButton("Ouvrir le dossier")
    ouvrir.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(chemin).parent))))
    for b in (copier, ouvrir):
        b.setAutoDefault(False)
        boutons.addWidget(b)
    boutons.addStretch(1)
    bloc.addLayout(boutons)


def _sauvegarde(layout, chemin, intro):
    """Section « Sauvegarde de votre bibliothèque » : phrase, date, chemin, retour en arrière (texte secondaire)."""
    bloc = _section(layout, "Sauvegarde de votre bibliothèque")
    date = noyau.date_sauvegarde(chemin)
    bloc.addWidget(_etiquette(f"{intro} Copie du {date}." if date else intro))
    _chemin(bloc, chemin)
    bloc.addWidget(_etiquette(noyau.texte_retour(chemin), secondaire=True))


def _pied(d, layout, boutons=(("Fermer", "accepter", True),)):
    """Boutons alignés à droite ; le bouton marqué True est le bouton par défaut."""
    ligne = QHBoxLayout()
    ligne.addStretch(1)
    for texte, role, defaut in boutons:
        b = QPushButton(texte)
        b.setObjectName(role)
        b.setAutoDefault(defaut)
        b.setDefault(defaut)
        if defaut:
            d.bouton_par_defaut = b
        b.clicked.connect(d.accept if role == "accepter" else d.reject)
        ligne.addWidget(b)
    layout.addLayout(ligne)
    # Hauteur minimale = hauteur du contenu à la largeur de la fenêtre : adjustSize() limite une fenêtre aux 2/3 de la
    # hauteur de l'écran, ce qui coupait la dernière phrase à 200 % sur un écran de 1080 lignes (540 en unités Qt)
    d.setMinimumHeight(max(d.minimumHeight(), d.layout().totalHeightForWidth(d._largeur)))


# --- Confirmations ------------------------------------------------------------------------------------------------
def contenu_confirmation(d):
    """Textes de la confirmation d'installation, de mise à jour ou de remise en état, d'après noyau.diagnostiquer()."""
    nb_symboles = len(d["voulus"])
    if d.get("interrompue"):
        phrase = f"Reprendre l’installation des {nb_symboles} symboles ?"
        bouton, details = "Reprendre", ["L’installation précédente a été interrompue avant la fin."]
    elif d["version_differente"] and d["version_installee"] == d["version"]:
        # Même version de l'extension, autre bibliothèque (registre d'avant la version de bibliothèque)
        phrase = f"Mettre à jour les {nb_symboles} symboles de votre bibliothèque ?"
        bouton, details = "Mettre à jour", []
    elif d["version_differente"]:
        phrase = f"Mettre à jour les symboles, de la version {d['version_installee']} à la version {d['version']} ?"
        bouton, details = "Mettre à jour", []
    elif d["installee"]:
        phrase = f"Remettre en état les {nb_symboles} symboles de votre bibliothèque ?"
        bouton, details = "Remettre en état", ["Des éléments installés manquent ou ont changé."]
    else:
        phrase = f"Installer {nb_symboles} symboles dans votre bibliothèque ?"
        bouton, details = "Installer", []
    details += ["Ces symboles couvrent points, lignes et surfaces, en couleur et en monochrome, classés par « Domaine : "
                "… », « Statut : … » et « Type : … ».",
                "L’extension ajoute aussi son dossier de SVG. Vos autres symboles ne changent pas."]
    if d["modifie_bibliotheque"]:
        details.append("La copie de votre bibliothèque faite lors d’une installation précédente est conservée."
                       if d["sauvegarde_existante"]
                       else "Une copie de votre bibliothèque est faite avant toute modification.")
    if d.get("etiquette_vide_a_retirer"):
        details.append(f"L’étiquette vide « {d['etiquette_vide_a_retirer']} » (laissée par un ancien import manuel) "
                       f"est retirée.")
    if len(d["a_ecrire"]) - len(d["a_ajouter"]) > 0:      # symboles déjà présents, réécrits
        details.append("Les modifications faites à ces symboles sont remplacées.")
    avertissements = []
    if d["anciens"]:
        avertissements.append(f"{len(d['anciens'])} symboles d’une ancienne version, importés à la main, sont retirés "
                              f"avec leurs étiquettes devenues vides. Exemples : {', '.join(d['anciens'][:3])}.")
    if d["anciens_sans_marque"]:
        avertissements.append(f"{len(d['anciens_sans_marque'])} symboles portent un ancien nom sans en avoir les "
                              f"étiquettes : ils restent en place.")
    if d["import_manuel"]:
        avertissements.append(f"{len(d['import_manuel'])} symboles du même nom, importés à la main, sont remplacés, "
                              f"puis retirés à la désinstallation.")
    nb_renommes = len(d["renommes"])
    if nb_renommes == 1:
        avertissements.append("1 symbole change de nom : l’ancien est retiré, le nouveau ajouté. Les favoris et les "
                              "étiquettes ajoutés à la main sur l’ancien sont perdus.")
    elif nb_renommes:
        avertissements.append(f"{nb_renommes} symboles changent de nom : les anciens sont retirés, les nouveaux "
                              f"ajoutés. Les favoris et les étiquettes ajoutés à la main sur les anciens sont perdus.")
    nb_retires = len(d["retires"])
    if nb_retires == 1:
        avertissements.append("1 symbole de la version précédente est retiré : il ne fait plus partie de la "
                              "bibliothèque. Les favoris et les étiquettes ajoutés à la main sur ce symbole sont "
                              "perdus.")
    elif nb_retires:
        avertissements.append(f"{nb_retires} symboles de la version précédente sont retirés : ils ne font plus partie "
                              f"de la bibliothèque. Les favoris et les étiquettes ajoutés à la main sur ces symboles "
                              f"sont perdus.")
    if d["resource_sharing"]:
        avertissements.append(f"{len(d['resource_sharing'])} symboles installés par Resource Sharing restent en "
                              f"place : ces symboles sont donc en double.")
    return {"action": bouton, "phrase": phrase, "details": details, "avertissements": avertissements,
            "defaut_annuler": False}


def contenu_desinstallation(registre):
    """Textes de la confirmation de désinstallation, d'après le registre de l'installation."""
    return {"action": "Désinstaller",
            "phrase": f"Désinstaller les {len(registre['symboles'])} symboles de votre bibliothèque ?",
            "details": ["L’extension retire les symboles et le dossier de SVG qu’elle a ajoutés. Vos autres symboles "
                        "ne changent pas.",
                        "Les symboles déjà utilisés dans vos cartes gardent leur dessin. Une couche qui pointe vers un "
                        "fichier SVG de l’extension peut perdre son image.",
                        "Les modifications faites à ces symboles sont perdues.",
                        "La copie de sauvegarde de votre bibliothèque est conservée."],
            "avertissements": [], "defaut_annuler": True}


def confirmation(contenu, parent=None):
    """Fenêtre de confirmation : logo à gauche ; phrase principale en gras ; détails en couleur normale ;
    avertissements en bloc distinct ; boutons nommés par l'action et « Annuler »."""
    d, layout = _fenetre(parent, LARGEUR_CONFIRMATION)
    corps = QHBoxLayout()
    corps.setSpacing(16)
    corps.addWidget(_logo())
    textes = QVBoxLayout()
    textes.setSpacing(8)
    textes.addWidget(_etiquette(contenu["phrase"], gras=True))
    for x in contenu["details"]:
        textes.addWidget(_etiquette(x))
    if contenu["avertissements"]:
        cadre = QFrame()
        cadre.setObjectName("avertissements")
        cadre.setFrameShape(QFrame.Shape.StyledPanel)
        bloc = QVBoxLayout(cadre)
        bloc.setContentsMargins(10, 8, 10, 8)
        bloc.setSpacing(6)
        for x in contenu["avertissements"]:
            bloc.addWidget(_etiquette(x))
        textes.addWidget(cadre)
    corps.addLayout(textes, 1)
    layout.addLayout(corps)
    annuler_defaut = contenu["defaut_annuler"]
    _pied(d, layout, ((contenu["action"], "accepter", not annuler_defaut), ("Annuler", "annuler", annuler_defaut)))
    return d


# --- Fenêtres de détail et « À propos » ---------------------------------------------------------------------------
def detail_installation(rapport, parent=None):
    """Fenêtre de détail après une installation, d'après le retour de noyau.installer()."""
    d, layout = _fenetre(parent)
    _entete(layout)
    r, registre = rapport["resume"], rapport["registre"]
    lignes = [("Symboles installés", r["installes"]), ("Ajoutés", r["ajoutes"]), ("Remplacés", r["remplaces"]),
              ("Ignorés (déjà à jour)", r["ignores"])]
    if r["anciens_retires"]:
        lignes.append(("Anciens symboles importés à la main, retirés", r["anciens_retires"]))
    if r.get("renommes"):
        lignes.append(("Symboles renommés", r["renommes"]))
    if r.get("retires"):
        lignes.append(("Symboles de la version précédente retirés", r["retires"]))
    if r["resource_sharing"]:
        lignes.append(("Symboles de Resource Sharing laissés en place", r["resource_sharing"]))
    if r.get("etiquette_vide_retiree"):
        lignes.append((f"Étiquette vide « {noyau.ETIQUETTE_IMPORT} » retirée", 1))
    _tableau(_section(layout, "Résumé"), lignes)
    _etapes(layout)
    chemin = registre.get("sauvegarde")
    if rapport.get("sauvegarde_creee") and chemin:
        _sauvegarde(layout, chemin, "L’extension copie votre bibliothèque avant de la modifier.")
    else:
        bloc = _section(layout, "Sauvegarde de votre bibliothèque")
        bloc.addWidget(_etiquette(
            "Aucune nouvelle copie : la copie faite lors d’une installation précédente est conservée. Son emplacement "
            "figure dans « À propos »." if chemin else "Votre bibliothèque ne change pas : aucune copie n’est nécessaire."))
    _pied(d, layout)
    return d


def detail_desinstallation(rapport, parent=None):
    """Fenêtre de détail après une désinstallation, d'après le retour de noyau.desinstaller()."""
    d, layout = _fenetre(parent)
    _entete(layout)
    r = rapport["retires"]
    _tableau(_section(layout, "Résumé"), [("Symboles retirés", r["symboles"]), ("Étiquettes retirées", r["etiquettes"]),
                                         ("Dossier de SVG retiré", "oui" if r["chemin_svg"] else "non")])
    chemin = rapport.get("sauvegarde")
    if chemin and Path(chemin).exists():
        _sauvegarde(layout, chemin, "La copie faite avant l’installation est conservée. Elle se supprime à la main si "
                                    "elle ne sert plus.")
    else:
        _section(layout, "Sauvegarde de votre bibliothèque").addWidget(
            _etiquette("Aucune copie de votre bibliothèque n’est enregistrée."))
    _section(layout, "Supprimer l’extension").addWidget(_etiquette(
        "Les symboles sont retirés. L’extension se supprime dans Extensions > Installer/Gérer les extensions, onglet "
        "Installées."))
    _pied(d, layout)
    return d


def _nombre_disponible():
    """Nombre de symboles fournis avec l'extension (lu dans sa bibliothèque)."""
    try:
        return len(ET.parse(noyau.XML).getroot().find("symbols").findall("symbol"))  # nosec B314 : fichier livré
    except (OSError, ET.ParseError, AttributeError):
        return None


def a_propos(parent=None):
    """Fenêtre « À propos » : nom, version, nombre de symboles, sauvegarde si elle existe."""
    d, layout = _fenetre(parent)
    _entete(layout)
    bloc = _section(layout, "Symboles")
    bloc.addWidget(_etiquette("Symboles cartographiques classés par domaine, statut et type."))
    registre = noyau.lire_registre()
    if registre:
        bloc.addWidget(_etiquette(f"{len(registre['symboles'])} symboles installés dans votre bibliothèque."))
    else:
        n = _nombre_disponible()
        bloc.addWidget(_etiquette(f"{n} symboles disponibles, pas encore installés." if n
                                  else "Symboles pas encore installés."))
    bloc.addWidget(_etiquette(CHEMIN_MENU))
    _etapes(layout)
    chemin = (registre or {}).get("sauvegarde") or str(noyau.chemin_sauvegarde(QgsStyle.defaultStyle()))
    if Path(chemin).exists():
        _sauvegarde(layout, chemin, "Cette copie de votre bibliothèque date d’avant la première installation.")
    _pied(d, layout)
    return d
