# SPDX-License-Identifier: GPL-2.0-or-later
"""Extension QGIS « Icônes Afrique de l’Ouest » (identifiant technique : icones_ao_installateur) : installe les
symboles cartographiques Afrique de l'Ouest dans la bibliothèque de symboles du profil (symboles étiquetés, dossier SVG)
et les retire à la demande. Usage local et tests d'ergonomie ; ZIP construit par scripts/construire_extension.py.
"""


def classFactory(iface):
    from .extension import ExtensionIconesAO
    return ExtensionIconesAO(iface)
