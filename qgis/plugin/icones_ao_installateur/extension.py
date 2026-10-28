# SPDX-License-Identifier: GPL-2.0-or-later
"""Interface de l'extension : menu Extensions > Icônes Afrique de l’Ouest, bandeaux, fenêtres de confirmation.
Le travail est fait par noyau.py, les fenêtres de détail et « À propos » par fenetres.py.
Compatible QGIS 3.44 (Qt5) et QGIS 4 (Qt6) : imports par qgis.PyQt, énumérations écrites sous leur forme complète.
"""
from qgis.core import Qgis, QgsMessageLog
from qgis.PyQt.QtCore import Qt, QTimer
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction, QApplication, QPushButton

from . import fenetres, noyau
from .fenetres import NOM

NIVEAU = Qgis.MessageLevel
DUREE_BANDEAU = 15                    # secondes, bandeaux de fin d'installation et de désinstallation
ERREUR = (f"L’opération n’a pas abouti. Le détail technique est dans le journal des messages, onglet « {NOM} ».")
# Titre des bandeaux : QGIS ajoute « : » sans espace après un titre, sauf si le titre finit déjà par « : »
# (QgsMessageBarItem, QGIS 3.44 et 4.0) ; espace insécable avant les deux-points
TITRE_BANDEAU = NOM + "\u00a0:"
# Bandeaux d'invitation (noyau.invitation()) : texte et libellé du bouton d'action
INVITATIONS = {noyau.INVITER_INSTALLATION: ("Les symboles ne sont pas encore dans votre bibliothèque.", "Installer"),
               noyau.INVITER_MISE_A_JOUR: ("Une nouvelle version des symboles est disponible.", "Mettre à jour"),
               noyau.INVITER_REPRISE: ("L’installation des symboles n’est pas terminée.", "Reprendre")}


class ExtensionIconesAO:
    def __init__(self, iface):
        self.iface = iface
        self.actions = {}
        self.bandeau = None
        self.fenetres = []            # fenêtres ouvertes, gardées le temps de leur exec(), puis libérées

    def initGui(self):
        icone = QIcon(str(fenetres.ICONE))
        for cle, texte, fonction in (("installer", "Installer ou mettre à jour les symboles", self.installer),
                                     ("desinstaller", "Désinstaller les symboles", self.desinstaller),
                                     ("a_propos", "À propos", self.a_propos)):
            action = QAction(icone, texte, self.iface.mainWindow())
            action.triggered.connect(fonction)
            self.iface.addPluginToMenu(NOM, action)
            self.actions[cle] = action
        self.actualiser_menu()
        # Après le chargement de QGIS : invitation à installer ou à mettre à jour les symboles (noyau.invitation())
        QTimer.singleShot(0, self.inviter)

    def unload(self):
        for action in self.actions.values():
            self.iface.removePluginMenu(NOM, action)
        self.actions = {}
        self.fermer_bandeau()

    def actualiser_menu(self):
        """« Désinstaller les symboles » grisé tant que rien n'est installé."""
        if "desinstaller" in self.actions:
            self.actions["desinstaller"].setEnabled(noyau.lire_registre() is not None)

    def _executer(self, fenetre):
        """exec() d'une fenêtre modale, gardée dans self.fenetres le temps de son exécution, puis retirée et libérée
        (deleteLater) : les fenêtres fermées ne s'accumulent pas pendant la session. Renvoie le résultat d'exec()."""
        self.fenetres.append(fenetre)
        try:
            return fenetre.exec()
        finally:
            self.fenetres.remove(fenetre)
            fenetre.deleteLater()

    def ouvrir(self, fenetre):
        """Ouvre une fenêtre modale (remplacée dans les essais automatiques, pour ne pas bloquer)."""
        self._executer(fenetre)

    def confirmer(self, contenu):
        """Fenêtre de confirmation (fenetres.confirmation) ; True si l'utilisateur choisit l'action.
        Remplacée dans les essais automatiques, pour répondre sans fenêtre et relever les textes."""
        return bool(self._executer(fenetres.confirmation(contenu, self.iface.mainWindow())))   # 1 si acceptée

    def fermer_bandeau(self):
        if self.bandeau is not None:
            try:
                self.iface.messageBar().popWidget(self.bandeau)
            except RuntimeError:          # bandeau déjà fermé par l'utilisateur
                pass
            self.bandeau = None

    def pousser_bandeau(self, texte, niveau, boutons=(), duree=0):
        """Bandeau d'une ligne, titré du nom d'affichage, avec ses boutons ; jamais de chemin de fichier."""
        barre = self.iface.messageBar()
        message = barre.createMessage(TITRE_BANDEAU, texte)
        for libelle, fonction in boutons:
            bouton = QPushButton(libelle)
            bouton.clicked.connect(fonction)
            message.layout().addWidget(bouton)
        return barre.pushWidget(message, niveau, duree)

    def inviter(self):
        """Bandeau d'invitation à installer ou à mettre à jour les symboles, selon noyau.invitation(). Sans durée : il
        reste affiché jusqu'à un choix. « Plus tard » le ferme pour la session."""
        try:
            etat = noyau.invitation()            # ne lève pas d'exception ; garde-fou pour le chargement de QGIS
        except Exception as e:
            self.journal(f"Invitation au démarrage non évaluée : {e!r}", NIVEAU.Warning)
            return
        if etat is None:
            return
        texte, action = INVITATIONS[etat]
        self.bandeau = self.pousser_bandeau(
            texte, NIVEAU.Info,
            ((action, self.installer), ("Plus tard", self.fermer_bandeau), ("Ne plus proposer", self.ne_plus_proposer)))

    def ne_plus_proposer(self):
        noyau.ne_plus_proposer()
        self.fermer_bandeau()

    def journal(self, texte, niveau=NIVEAU.Info):
        QgsMessageLog.logMessage(texte, NOM, niveau)

    def erreur(self, operation, e):
        """Message d'erreur : celui de noyau s'il s'adresse à l'utilisateur, sinon un message général."""
        self.journal(f"{operation} : {e!r}", NIVEAU.Critical)
        texte = str(e) if isinstance(e, noyau.ErreurInstallation) else ERREUR
        self.ouvrir(fenetres.message(texte, erreur=True, parent=self.iface.mainWindow()))

    def installer(self):
        try:
            source = noyau.source_xml()             # bibliothèque de l'extension, lue une seule fois par opération
            d = noyau.diagnostiquer(source=source)
        except Exception as e:                       # données de l'extension illisibles
            self.erreur("Diagnostic", e)
            return
        if d["rien_a_faire"]:
            try:
                noyau.installer(source=source)     # complète au besoin le registre (version de bibliothèque)
            except Exception as e:
                self.journal(f"Version de la bibliothèque installée non notée : {e!r}", NIVEAU.Warning)
            self.fermer_bandeau()
            self.bandeau = self.pousser_bandeau(f"Les symboles (version {d['version']}) sont déjà installés.",
                                                NIVEAU.Info, duree=DUREE_BANDEAU)
            return
        if not self.confirmer(fenetres.contenu_confirmation(d)):
            return
        try:
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                rapport = noyau.installer(source=source)
            finally:
                QApplication.restoreOverrideCursor()    # rétabli dans tous les cas, avant une fenêtre d'erreur
        except Exception as e:
            self.erreur("Installation", e)
            self.actualiser_menu()
            return
        self.fermer_bandeau()
        self.actualiser_menu()
        n = rapport["resume"]["installes"]
        self.journal(f"Installation : {n} symboles, version {rapport['registre']['version']}.")
        self.bandeau = self.pousser_bandeau(
            f"{n} symboles installés dans votre bibliothèque. {fenetres._insecables(fenetres.TROUVER)}", NIVEAU.Success,
            (("Voir le détail", lambda: self.ouvrir(fenetres.detail_installation(rapport, self.iface.mainWindow()))),),
            DUREE_BANDEAU)

    def desinstaller(self):
        registre = noyau.lire_registre()
        if registre is None:
            self.ouvrir(fenetres.message("Les symboles ne sont pas installés.", parent=self.iface.mainWindow()))
            self.actualiser_menu()
            return
        if not self.confirmer(fenetres.contenu_desinstallation(registre)):
            return
        try:
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                rapport = noyau.desinstaller()
            finally:
                QApplication.restoreOverrideCursor()    # rétabli dans tous les cas, avant une fenêtre d'erreur
        except Exception as e:
            self.erreur("Désinstallation", e)
            self.actualiser_menu()
            return
        self.actualiser_menu()
        n = rapport["retires"]["symboles"]
        self.journal(f"Désinstallation : {n} symboles retirés.")
        self.bandeau = self.pousser_bandeau(
            f"{n} symboles retirés de votre bibliothèque.", NIVEAU.Success,
            (("Voir le détail", lambda: self.ouvrir(fenetres.detail_desinstallation(rapport,
                                                                                     self.iface.mainWindow()))),),
            DUREE_BANDEAU)

    def a_propos(self):
        self.ouvrir(fenetres.a_propos(self.iface.mainWindow()))
