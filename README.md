# Symboles cartographiques pour l'Afrique de l'Ouest (extension QGIS)

> **English summary.** A QGIS plugin that installs 194 cartographic symbols for West Africa (162 point, 10 line and
> 22 polygon symbols), sorted by domain, status and type. The background shape shows the status (formal, customary,
> informal, risk) and the colour shows the domain. Code under GPL-2.0-or-later, symbols under CC BY 4.0.

L'extension « Icônes Afrique de l’Ouest » installe dans QGIS **194 symboles** pour cartographier les objets du
quotidien en Afrique de l'Ouest (gare de gbaka, taxi-moto, mobile money, chefferie, point de précollecte…) :
**162 symboles de points, 10 de lignes et 22 de surfaces**. La forme du fond indique le statut de l'objet (formel,
coutumier, informel, risque), la couleur indique son domaine (santé, eau potable, déchets, commerce…).

![Aperçu des symboles](docs/apercu.png)

L'extension est **expérimentale**. Un premier groupe de quatre testeurs a fait ses retours sur l'installation et la
recherche des symboles. Les symboles sont des prototypes : ils ne sont pas encore validés par un test de
reconnaissance auprès d'usagers.

## Installation

1. Télécharger le fichier `icones-afrique-ouest-<version>.zip` sur la page **Releases** de ce dépôt.
2. Dans QGIS : menu Extensions > Installer/Gérer les extensions > Installer depuis un ZIP, puis choisir le fichier.
3. Menu Extensions > Icônes Afrique de l’Ouest > Installer ou mettre à jour les symboles. Au démarrage de QGIS, un
   bandeau propose aussi l'installation.

Avant toute modification, l'extension copie la bibliothèque de symboles du profil QGIS
(`symbology-style.db.avant_icones_ao.bak`, dans le dossier du profil). Pour retirer les symboles : menu Extensions >
Icônes Afrique de l’Ouest > Désinstaller les symboles.

Versions de QGIS : version minimale déclarée : 3.44 ; testée sur QGIS 3.44 (LTR) ; essais sur QGIS 4.0 à titre
indicatif. QGIS 3.20 n'est pas pris en charge : les symboles ne s'y installent pas.

## Trouver les symboles

Ouvrir le choix d'un symbole (par exemple Propriétés de la couche > Symbologie), puis choisir une étiquette dans la
liste au-dessus des symboles :

- « Domaine : … » (par exemple « Domaine : Santé », « Domaine : Eau potable ») ;
- « Statut : … » (Formel, Coutumier, Informel, Risque) ;
- « Type : … » (avec fond, couleur, monochrome).

Le nom de chaque symbole contient son code, par exemple « Centre de santé (SAN-01) » ; les versions monochromes
finissent par « mono ».

## Charte

Forme du fond = statut (carré formel, cercle coutumier, losange informel, triangle risque) ; couleur du fond =
domaine. La charte complète (palette, géométrie, règles de dessin) est dans [`docs/charte.md`](docs/charte.md),
l'historique des décisions dans `docs/decisions.md`, les normes et sources dans `docs/sources.md`.

## Contenu du dépôt

```
qgis/plugin/icones_ao_installateur/   code de l'extension (Python), métadonnées, licences, icône et logo
qgis/collections/icones_ao/           bibliothèque de symboles (XML), SVG paramétrables, styles QML, aperçu
qgis/anciennes_versions/              références versionnées : ancienne bibliothèque et cœur 0.1.5 (migration, tests)
qgis/essai_*.gpkg                     couches d'essai des styles (géométries calculées, sans donnée externe)
svg/                                  SVG générés (avec-fond, monochrome), un fichier par code (SAN01.svg…)
docs/                                 charte, décisions, sources, aperçu, variantes à tester
data/                                 nomenclature des objets (source de vérité, tableur)
scripts/                              génération, construction du ZIP, tests, contrôles
```

## Construire le ZIP

```
python scripts/construire_extension.py [commit]
```

Le ZIP est écrit dans `build/extension/icones-afrique-ouest-<version>.zip`. Il est construit depuis `git archive`
du commit indiqué (HEAD par défaut) : le script refuse de construire si l'arbre de travail n'est pas propre (fichiers
non suivis compris). La construction est reproductible : entrées triées, dates fixées à celle du commit, permissions
fixes ; deux constructions du même commit donnent le même SHA-256 (avec la même version de zlib). Le commit est noté
dans le manifeste du ZIP.

## Tests

- Sans QGIS (Python seul, aucune dépendance) : `python scripts/tester_noyau_sans_qgis.py`.
- Avec QGIS : `python scripts/tester_extension.py`, après la construction du ZIP. Le script lance lui-même le Python
  de QGIS 3.44 et de QGIS 4.0 (les deux doivent être installés), chaque essai dans un profil QGIS neuf sous `build/`.

Variables d'environnement (lanceurs Python de QGIS ; valeurs par défaut : installations Windows standard) :

| Variable | Valeur par défaut |
|---|---|
| `QGIS_PYTHON_3_44` | `C:\Program Files\QGIS 3.44.12\bin\python-qgis-ltr.bat` |
| `QGIS_PYTHON_4_0` | `C:\Program Files\QGIS 4.0.1\bin\python-qgis.bat` |

Les ZIP des versions précédentes (essais de mise à jour et de migration) ne sont pas versionnés et sont optionnels :
placés dans `build/extension/precedent/` et `build/extension/archives/`, ils sont utilisés ; absents, les essais
correspondants sont marqués « ignoré : ZIP de référence absent ». Les résultats sont écrits dans
`build/extension/tests/<série>/resultats.json`.

## Régénérer la bibliothèque depuis la nomenclature

La nomenclature (`data/nomenclature_icones_afrique_ouest.xlsx`) décrit chaque objet : code, noms, statut, domaine,
priorité. Après une modification, depuis la racine du dépôt (Python 3.9 ou plus récent,
`pip install -r requirements.txt`) :

```
python scripts/gen.py                 # svg/ depuis la nomenclature (priorité 1 ; options --priorite N, --famille SAN)
python scripts/gen.py --qgis          # SVG paramétrables de qgis/collections/
python scripts/qml.py                 # styles QML catégorisés (champ code_icone)
python scripts/bibliotheque_qgis.py   # bibliothèque de symboles (icones_ao.xml)
python scripts/verifier_palette.py    # contraste et daltonisme
python scripts/verifier_svg_monochrome.py   # SVG monochromes : halo, attributs, fins de ligne
python scripts/planche.py             # planches de contrôle PNG dans build/planches/
```

Les styles d'étiquettes se génèrent avec le Python de QGIS (`scripts/etiquettes.py`). Les fichiers régénérés doivent
être commités avant la construction du ZIP.

## Limites connues

- Prototypes : plusieurs symboles restent fragiles à petite taille ; aucun test de reconnaissance auprès d'usagers
  n'est encore conclu.
- QGIS 3.20 n'est pas pris en charge : la copie de sauvegarde de la bibliothèque y échoue et les symboles ne s'y
  installent pas.
- QGIS 4.0 : essais indicatifs seulement.
- Les essais automatiques avec QGIS sont écrits pour Windows (chemins par défaut des lanceurs de QGIS).

## Licences

- Code (extension et scripts) : GNU GPL version 2 ou ultérieure, voir `LICENSE`
  (`SPDX-License-Identifier: GPL-2.0-or-later`).
- Symboles (SVG, bibliothèque, styles, nomenclature, aperçus) : Creative Commons Attribution 4.0 International
  (CC BY 4.0), voir `LICENSE-SYMBOLES-CC-BY-4.0.txt`. Attribution : « STEPHANE K. SEKA ».

## Contact et signalement

Pour signaler un problème ou proposer une amélioration, ouvrir une Issue sur ce dépôt. Contact : STEPHANE K. SEKA,
Stephenseka33@gmail.com.
