# Charte graphique et cartographique

Les symboles combinent deux variables visuelles : la forme du fond dit le statut de l'objet, la couleur du fond dit
son domaine. Les raisons de chaque choix sont dans `docs/decisions.md`, les normes et sources dans `docs/sources.md`.

## Forme du fond = statut de l'objet

| Forme | Statut | Appui |
|---|---|---|
| Carré arrondi | Formel, officiel | ISO 3864 (information), Convention de Vienne (indication), OCHA, usage du CCT pour les chefs-lieux |
| Cercle | Coutumier | Aucun conflit identifié en contexte cartographique |
| Losange | Informel, spontané | Garde-fou SGH : jamais de losange blanc à bordure rouge |
| Triangle | Risque, nuisance | ISO 3864 (avertissement) |

Règle éthique : l'informel n'est jamais représenté comme un danger. Le triangle est réservé aux risques réels.

## Couleur du fond = domaine

| Domaine | Hex | Familles | Justification |
|---|---|---|---|
| Santé | `#C22000` | SAN | Convention santé |
| Éducation, culte et culture | `#8B4A8C` | EDU, CUL | Pas de convention forte |
| Eau potable | `#0072B2` | EAU | Hydrographie (topographie), eau potable (NF P 98-332) |
| Assainissement et déchets | `#7B4B2A` | DEC | Assainissement en marron (NF P 98-332) |
| Environnement, agriculture, élevage, pêche | `#2E7D4F` | ENV, AGR | Végétation (topographie) |
| Commerce et services marchands | `#B5306E` | COM | Proche du rouge commercial, décalé pour rester distinct de la santé |
| Constructions humaines | `#4A4A48` | TRA, ENE, ADM, FON | Noir des constructions humaines (topographie) |
| Risque (prioritaire sur le domaine) | `#F9A800` | tous | Triangle ISO 3864 : jaune, bordure et pictogramme noirs |

La couleur de chaque symbole est lue dans la colonne « Domaine (couleur) » de la nomenclature, pas dans le préfixe
du code : la colonne « Familles » ci-dessus indique le cas courant, avec des exceptions (EAU-06 latrine publique,
famille EAU, domaine « Assainissement et déchets »).

Exception retenue pour les surfaces liées à l'eau (lignes et trames) : la mare (EAU-08) et la zone inondable (ENV-01)
sont dessinées dans le bleu de l'hydrologie (`#0072B2`), quel que soit leur domaine dans la nomenclature, qui n'est pas
modifié (ENV-01 reste « Environnement, agriculture, élevage, pêche »). La mare est en aplat, la zone inondable en
hachures sur fond transparent avec un contour en tirets.

## Règles de palette

- Toute modification de couleur doit passer `python scripts/verifier_palette.py` : contraste d'au moins 4,5:1, écart
  d'au moins 10 entre couleurs en vision normale et en vision daltonienne simulée.
- Les règles « couleurs chaudes = valeurs fortes » et les camaïeux concernent les données ordonnées, pas les symboles
  (catégories).

## Géométrie

- Grille 24 × 24, `viewBox="0 0 24 24"`. Pictogramme dans la zone x 5,5 à 18,5 et y 5,5 à 18,5 pour le carré et le
  cercle.
- Trait unique de 1,5 px, extrémités et angles arrondis. Aucun détail plus fin que 1,5 px. Exception retenue : les
  lettres (H de l'hôpital SAN-02, convention routière ; WC de la latrine publique EAU-06) sont en capitales épaisses,
  traits d'au moins 2,5 px.
- Pictogramme blanc sur fond coloré ; noir sur le jaune de risque. Liseré blanc autour de chaque fond coloré :
  2 unités de blanc visibles autour de la couleur, entièrement à l'extérieur de celle-ci. Pour le losange, cette bande
  est coupée au cadre de 24 aux quatre pointes (limite de la grille). Le triangle de risque garde un liseré blanc de 1
  et une bordure noire.
- Le triangle de risque réduit et abaisse le pictogramme : le pictogramme est dessiné pour la zone carrée, la
  réduction est automatique.
- Deux versions : `avec-fond` et `monochrome` (pictogramme noir et halo blanc).
- Halo du monochrome : 1,5 unité de la grille 24, dessiné sous le pictogramme par une copie de chaque élément (aplats
  bordés d'un trait de 3,0, traits de 1,5 portés à 4,5, lettres de 2,5 à 5,5). Blanc, réglable dans QGIS par
  `param(outline)`. Contrôle : `python scripts/verifier_svg_monochrome.py`.
- QGIS : marqueur de 6 mm avec fond (7 mm pour les risques) ; 8,77 mm en monochrome (6 mm × 1,46, même emprise visible
  que le fond coloré).
- Tailles minimales d'usage : 16 px à l'écran (20 px pour les risques), 4 mm à l'impression.

## Règles de dessin

- Silhouettes simples, lisibles à 16 px. Si un pictogramme demande plus de 4 ou 5 éléments, il est simplifié.
- Pas de croix seule pour la santé (emblème protégé, drapeau suisse) : elle est placée dans un bâtiment.
- Les paires formel/informel partagent le même pictogramme (station-service / vente informelle de carburant, centre
  de transit / point de précollecte, pharmacie / vente informelle de médicaments) : seule la forme change. Exception
  retenue : la gare de gbaka (TRA-02) reprend le minibus de la gare routière (TRA-01) avec des bagages sur le toit ;
  cette paire se distingue par la forme et par les bagages.
- Aucune reproduction d'icônes d'autres bibliothèques sous licence restrictive, ni de logos, marques ou personnages.
  Les icônes OCHA (domaine public) peuvent servir d'inspiration, mentionnée dans `docs/sources.md`.
- Les symboles visent les usagers de toute l'Afrique de l'Ouest, pas seulement de la Côte d'Ivoire ; tout symbole
  propre à une seule culture est signalé (exemple : tabouret akan pour la chefferie).
