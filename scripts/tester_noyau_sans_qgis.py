"""Essais de noyau.py sans QGIS (Python ordinaire, aucune dépendance) : écriture atomique, registre tronqué ou de
structure inattendue, sauvegarde interrompue ou incomplète, préférence non inscriptible et migration
des préférences (preferences.json vers les réglages du profil, 0.1.6), fichiers mis de côté
horodatés (deux corruptions successives, deux fichiers gardés), comparaison des versions (version_differente),
règle de l'étiquette vide « icones_ao » (etiquette_vide_a_retirer).

QGIS est remplacé par un faux module qgis.core minimal ; les fichiers SQLite et le système de fichiers sont réels,
dans un dossier temporaire jeté à la fin. Ces essais complètent scripts/tester_extension.py (qui tourne sous QGIS 3.44
et 4.0) : ils couvrent les pannes (coupure de courant, disque plein) qu'un essai sous QGIS ne simule pas.

Usage, depuis la racine du dépôt :  python scripts/tester_noyau_sans_qgis.py
Code de sortie 0 si tous les contrôles passent.
"""
import importlib.util, json, os, shutil, sqlite3, sys, tempfile, time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
NOYAU = RACINE / "qgis" / "plugin" / "icones_ao_installateur" / "noyau.py"

TEMP = Path(tempfile.mkdtemp(prefix="essai_noyau_"))
PROFIL = TEMP / "profil"
PROFIL.mkdir()
(TEMP / "stub" / "qgis").mkdir(parents=True)
(TEMP / "stub" / "qgis" / "__init__.py").write_text("", encoding="utf-8")
(TEMP / "stub" / "qgis" / "core.py").write_text(f'''
PROFIL = {str(PROFIL)!r}
class QgsApplication:
    @staticmethod
    def qgisSettingsDirPath(): return PROFIL + "/"
    @staticmethod
    def userStylePath(): return PROFIL + "/symbology-style.db"
class QgsSettings:
    """Réglages du profil, en mémoire ; « panne » fait lever toutes les méthodes."""
    valeurs, panne = dict(), False
    def _verifier(self):
        if QgsSettings.panne: raise RuntimeError("réglages indisponibles")
    def contains(self, cle): self._verifier(); return cle in QgsSettings.valeurs
    def value(self, cle, defaut=None): self._verifier(); return QgsSettings.valeurs.get(cle, defaut)
    def setValue(self, cle, valeur): self._verifier(); QgsSettings.valeurs[cle] = valeur
    def remove(self, cle): self._verifier(); QgsSettings.valeurs.pop(cle, None)
class QgsMessageLog:
    journal = []
    @staticmethod
    def logMessage(texte, tag="", *a, **k): QgsMessageLog.journal.append((tag, texte))
class QgsStyle:
    SymbolEntity = 0
class Qgis:
    class MessageLevel:
        Info, Warning, Critical = 0, 1, 2
''', encoding="utf-8")
sys.path.insert(0, str(TEMP / "stub"))
spec = importlib.util.spec_from_file_location("noyau_essai", NOYAU)
noyau = importlib.util.module_from_spec(spec)
spec.loader.exec_module(noyau)
from qgis.core import QgsMessageLog, QgsSettings  # noqa: E402

BASE = PROFIL / "symbology-style.db"
RESULTATS = []


def verifier(nom, condition):
    RESULTATS.append(bool(condition))
    print(("OK     " if condition else "ECHEC  ") + nom)


def faire_base(n):
    if BASE.exists():
        BASE.unlink()
    c = sqlite3.connect(BASE)
    c.execute("CREATE TABLE symbol (id INTEGER, name TEXT)")
    c.executemany("INSERT INTO symbol VALUES (?, ?)", [(i, f"s{i}") for i in range(n)])
    c.commit()
    c.close()


class Style:
    """Double minimal de QgsStyle : nom du fichier et nombre de symboles."""
    def __init__(self, n):
        self.n = n
    def fileName(self):
        return str(BASE)
    def symbolCount(self):
        return self.n


def avec(objet, nom, remplacement):
    """Remplace temporairement objet.nom ; renvoie une fonction qui restaure."""
    ancien = getattr(objet, nom)
    setattr(objet, nom, remplacement)
    return lambda: setattr(objet, nom, ancien)


def essais():
    # 1. Écriture atomique
    cible = PROFIL / "t.json"
    noyau._ecrire_atomique(cible, '{"a": 1}')
    verifier("écriture atomique : contenu écrit, aucun .tmp", json.loads(cible.read_text(encoding="utf-8")) == {"a": 1}
             and not (PROFIL / "t.json.tmp").exists())
    noyau._ecrire_atomique(cible, '{"a": 2}')
    verifier("écriture atomique : remplace un fichier existant", json.loads(cible.read_text(encoding="utf-8")) == {"a": 2})

    def echec(*a, **k):
        raise OSError("coupure simulée")
    restaurer = avec(os, "replace", echec)
    try:
        try:
            noyau._ecrire_atomique(cible, '{"a": 3}')
        except OSError:
            pass
    finally:
        restaurer()
    verifier("coupure avant renommage : ancien fichier intact, .tmp nettoyé",
             json.loads(cible.read_text(encoding="utf-8")) == {"a": 2} and not (PROFIL / "t.json.tmp").exists())

    # 2. Registre : absent, valide, tronqué, mauvaise structure
    reg = noyau.chemin_registre()
    verifier("registre absent : None", noyau.lire_registre() is None)
    noyau._ecrire_atomique(reg, json.dumps({"symboles": ["a"], "version": "0.1.0"}))
    verifier("registre valide : lu", noyau.lire_registre()["symboles"] == ["a"])
    reg.write_text('{"symboles": ["a", "b"', encoding="utf-8")                  # tronqué par une coupure de courant
    QgsMessageLog.journal.clear()
    verifier("registre tronqué : None, sans exception", noyau.lire_registre() is None)
    verifier("registre tronqué : mis de côté (.corrompu horodaté) et signalé au journal",
             len(list(PROFIL.glob(reg.name + ".*.corrompu"))) == 1 and not reg.exists()
             and len(QgsMessageLog.journal) == 1)
    reg.write_text('{"symboles": ["a"', encoding="utf-8")                     # seconde corruption, même seconde
    noyau.lire_registre()
    corrompus = sorted(f.name for f in PROFIL.glob(reg.name + ".*.corrompu"))
    verifier(f"deux corruptions successives : deux fichiers .corrompu gardés ({', '.join(corrompus)})",
             len(corrompus) == 2 and not reg.exists())
    reg.write_text('["pas", "un", "dict"]', encoding="utf-8")
    verifier("registre de mauvaise structure : None", noyau.lire_registre() is None)
    reg.write_text('{"symboles": "pas une liste"}', encoding="utf-8")
    verifier("registre dont « symboles » n'est pas une liste : None", noyau.lire_registre() is None)
    for contenu, nom in (("{}", "registre vide « {} »"), ('{"version": "0.1.0"}', "registre sans « symboles »"),
                         ('{"symboles": [1, 2]}', "registre dont les symboles ne sont pas des noms"),
                         ('{"symboles": [], "etiquettes_creees": "x"}', "registre dont les étiquettes ne sont pas une liste")):
        reg.write_text(contenu, encoding="utf-8")
        verifier(f"{nom} : None (l'interface lit « symboles » sans précaution)", noyau.lire_registre() is None)
    reg.write_text('{"symboles": [], "version": "0.1.0"}', encoding="utf-8")
    verifier("registre valide sans symbole : accepté", noyau.lire_registre() is not None)
    reg.unlink()

    # 3. Sauvegarde
    faire_base(10)
    ancienne = time.time() - 40 * 86400
    os.utime(BASE, (ancienne, ancienne))                                        # bibliothèque modifiée il y a 40 jours
    copie = noyau.chemin_sauvegarde(Style(10))
    partiel = PROFIL / (copie.name + ".partiel")
    def invalides():
        return sorted(PROFIL.glob(copie.name + ".*.invalide"))
    c, creee = noyau.sauvegarder(Style(10))
    verifier("sauvegarde : créée, intègre, 10 symboles, aucun .partiel",
             creee and noyau._verifier_copie(c) == (True, 10) and not partiel.exists())
    verifier("sauvegarde : porte sa propre date, pas celle de la bibliothèque",
             abs(c.stat().st_mtime - time.time()) < 60)
    c2, creee2 = noyau.sauvegarder(Style(10))
    verifier("sauvegarde existante intègre : gardée telle quelle", (not creee2) and c2.read_bytes() == c.read_bytes())
    donnees = c.read_bytes()
    c.write_bytes(donnees[: len(donnees) // 3])                                 # copie interrompue d'une ancienne version
    c3, creee3 = noyau.sauvegarder(Style(10))
    verifier("sauvegarde existante tronquée : refaite, l'ancienne mise de côté (.invalide horodaté)",
             creee3 and noyau._verifier_copie(c3) == (True, 10) and len(invalides()) == 1)
    c3.write_bytes(c3.read_bytes()[:100])                                       # seconde copie illisible
    c4, creee4 = noyau.sauvegarder(Style(10))
    verifier("deux copies illisibles successives : deux fichiers .invalide gardés",
             creee4 and noyau._verifier_copie(c4) == (True, 10) and len(invalides()) == 2)
    c3 = c4
    c3.unlink()
    try:
        noyau.sauvegarder(Style(99))
        levee = False
    except noyau.ErreurInstallation as e:
        levee = "incomplète" in str(e)
    verifier("nombre de symboles différent : ErreurInstallation, ni copie ni .partiel",
             levee and not copie.exists() and not partiel.exists())

    def copie_qui_echoue(src, dst, *a, **k):
        Path(dst).write_bytes(b"debut")
        raise OSError("disque plein")
    restaurer = avec(shutil, "copyfile", copie_qui_echoue)
    try:
        try:
            noyau.sauvegarder(Style(10))
            levee = False
        except noyau.ErreurInstallation as e:
            levee = "espace disque" in str(e)
    finally:
        restaurer()
    verifier("disque plein : ErreurInstallation claire, aucune sauvegarde fantôme",
             levee and not copie.exists() and not partiel.exists())

    phrase = noyau.texte_retour(PROFIL / "symbology-style.db.avant_icones_ao.bak")
    verifier("phrase de retour : nomme le fichier et prévient de la perte des changements ultérieurs",
             "symbology-style.db" in phrase and "sont perdus" in phrase and phrase.startswith("Pour revenir à votre"))

    # 4. Comparaison des versions : version de bibliothèque si le registre en a une, sinon version de l'extension
    m = {"version": "0.1.3", "version_bibliotheque": "abc"}
    for registre, attendu, nom in (
            ({"version": "0.1.2", "version_bibliotheque": "abc"}, False, "bibliothèque égale, extension différente"),
            ({"version": "0.1.3", "version_bibliotheque": "abc"}, False, "bibliothèque et extension égales"),
            ({"version": "0.1.3", "version_bibliotheque": "def"}, True, "extension identique, bibliothèque différente"),
            ({"version": "0.1.1"}, True, "registre sans version de bibliothèque, extension différente (0.1.1)"),
            ({"version": "0.1.3"}, False, "registre sans version de bibliothèque, extension égale"),
            ({}, False, "pas de registre")):
        verifier(f"version_differente : {nom} : {attendu}", noyau.version_differente(registre, m) is attendu)

    # 5. Étiquette vide « icones_ao » : retirée seulement si elle existe, ne porte rien, n'est ni voulue ni créée
    for args, attendu, nom in (
            ((True, [], {"Domaine : Santé"}, []), "icones_ao", "présente et vide : retirée"),
            ((True, [(0, "Symbole")], {"Domaine : Santé"}, []), None, "présente et portant un symbole : gardée"),
            ((False, [], {"Domaine : Santé"}, []), None, "absente : rien"),
            ((True, [], {"icones_ao"}, []), None, "étiquette de la bibliothèque : gardée"),
            ((True, [], {"Domaine : Santé"}, ["icones_ao"]), None, "créée par l'extension : hors de cette règle")):
        verifier(f"étiquette vide : {nom}", noyau.etiquette_vide_a_retirer(*args) == attendu)

    # 6. Préférences dans les réglages du profil (0.1.6) : écriture et lecture ; comme « Ne plus proposer », elles
    #    survivent à la désinstallation et à la réinstallation de l'extension (dossier supprimé puis recréé)
    ext = TEMP / "extension"
    ext.mkdir()
    noyau.PREFERENCES = ext / "preferences.json"
    QgsSettings.valeurs.clear()
    verifier("préférence : absente sans réglage ni fichier", noyau.lire_preference() is None)
    noyau.ecrire_preference(noyau.INSTALLATION_FAITE)
    verifier("préférence : écrite dans les réglages, relue",
             QgsSettings.valeurs.get("icones_ao/bandeau") == noyau.INSTALLATION_FAITE
             and noyau.lire_preference() == noyau.INSTALLATION_FAITE and not noyau.PREFERENCES.exists())
    shutil.rmtree(ext)
    ext.mkdir()
    verifier("préférence : conservée après réinstallation de l'extension (dossier remplacé)",
             noyau.lire_preference() == noyau.INSTALLATION_FAITE)

    # 7. Migration depuis preferences.json (0.1.5) : importée à la première lecture, fichier gardé
    QgsSettings.valeurs.clear()
    noyau.PREFERENCES.write_text(json.dumps({"bandeau": noyau.INSTALLATION_FAITE}), encoding="utf-8")
    lue = noyau.lire_preference()
    verifier("migration : valeur importée et lue", lue == noyau.INSTALLATION_FAITE
             and QgsSettings.valeurs.get("icones_ao/bandeau") == noyau.INSTALLATION_FAITE)
    verifier("migration : preferences.json gardé", noyau.PREFERENCES.exists())
    noyau.PREFERENCES.write_text(json.dumps({"bandeau": "autre"}), encoding="utf-8")
    verifier("migration : clé présente, fichier non relu", noyau.lire_preference() == noyau.INSTALLATION_FAITE)
    for contenu, nom in (('{"bandeau": "install', "tronqué"), ("[1, 2]", "structure inattendue"),
                         ('{"bandeau": null}', "valeur vide")):
        QgsSettings.valeurs.clear()
        noyau.PREFERENCES.write_text(contenu, encoding="utf-8")
        try:
            lue, levee = noyau.lire_preference(), False
        except Exception:
            lue, levee = None, True
        verifier(f"migration : fichier {nom}, aucune exception, rien importé",
                 not levee and lue is None and "icones_ao/bandeau" not in QgsSettings.valeurs)
    noyau.PREFERENCES.unlink()

    # 8. Réglages indisponibles : aucune exception (préférence sans importance)
    for panne_ecriture, nom in ((True, "réglages indisponibles"), (False, "réglages indisponibles à la lecture")):
        QgsSettings.valeurs.clear()
        QgsSettings.panne = panne_ecriture
        try:
            noyau.ecrire_preference(noyau.INSTALLATION_FAITE)
            QgsSettings.panne = True
            lue, levee = noyau.lire_preference(), False
        except Exception:
            lue, levee = None, True
        QgsSettings.panne = False
        verifier(f"préférence : {nom}, aucune exception", not levee and lue is None)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        essais()
    finally:
        shutil.rmtree(TEMP, ignore_errors=True)
    print(f"\nRésultat : {sum(RESULTATS)} / {len(RESULTATS)}")
    sys.exit(0 if all(RESULTATS) else 1)
