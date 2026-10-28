# Sources et normes

- ISO 3864-1 : couleurs et signaux de sécurité (triangle d'avertissement, carré d'information).
- ISO 9186-1:2014 : méthode de test de compréhension des symboles graphiques (seuil de 66,7 %).
- Convention de Vienne sur la signalisation routière (1968).
- Panneaux routiers signalant un hôpital par un H blanc (usage international répandu, texte de référence à préciser) :
  pictogramme SAN-02.
- SGH (Système général harmonisé, ONU) : pictogrammes de danger en losange à bordure rouge.
- NF P 98-332 : code couleur des réseaux enterrés (eau potable bleu, assainissement marron).
- OCHA, Humanitarian Icons (domaine public) : référence pour les fonds carrés et les objets humanitaires.
- Symbole universel du recyclage (Gary Anderson, 1970, pour la Container Corporation of America) : domaine public,
  la demande de marque ayant été abandonnée ; utilisable et modifiable sans redevance. Version simplifiée pour DEC-06.
  Source : https://en.wikipedia.org/wiki/Recycling_symbol (consulté le 2026-10-02).
- ISO 19117:2012 : séparation entre données et représentation (catalogue de représentation).
- CEA (2007), Determination of Fundamental Datasets for Africa : 10 thèmes fondamentaux, approuvés par le CODIST-Géo.
- BNETD/CCT (2012), Rapport pays sur l'état de la production cartographique en Côte d'Ivoire.
- Bertin, J. (1967), Sémiologie graphique : variables visuelles (teinte pour les catégories).
- Okabe, M. et Ito, K. : palette adaptée au daltonisme (base de la palette, foncée pour le contraste).
- Machado, G. M. et al. (2009) : simulation de la vision daltonienne (matrices du script de contrôle).

## Originalité des SVG

Constat du 2026-10-28 (lot B1), limité à ce qui est documenté dans le dépôt ; il ne conclut pas à l'originalité des tracés.

- Les SVG de la collection (`qgis/collections/icones_ao/svg/` : 81 avec fond, 81 monochromes, 11 motifs) sont générés par du code : `scripts/gen.py` (pictogrammes, dictionnaire `PICTOS`) et `scripts/lignes_trames.py` (motifs des lignes et des surfaces).
- Aucun de ces SVG ne contient d'image, de police ou de texte, de métadonnée d'un autre outil (Inkscape, Dublin Core) ni de lien externe.
- Sources tierces citées dans ce fichier :
  - DEC06 : symbole universel du recyclage (domaine public, source citée plus haut) ;
  - SAN02 : H blanc des panneaux routiers signalant un hôpital (texte de référence à préciser) ; source primaire et licence à vérifier avant publication ;
  - OCHA, Humanitarian Icons (domaine public) : référence pour les fonds carrés et les objets humanitaires, sans indication des SVG concernés ; source primaire et licence à vérifier avant publication.
- Les autres SVG n'ont pas d'origine propre documentée : `docs/decisions.md` décrit les choix de dessin, sans citer de source.
