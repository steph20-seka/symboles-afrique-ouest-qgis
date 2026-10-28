# Variantes à tester

Pictogrammes conservés hors des sorties (`svg/`, `qgis/`) pour le test de reconnaissance auprès d'usagers, où ils sont
comparés à la version retenue. Fichiers générés par `python scripts/gen.py --variantes` (liste `VARIANTES` de
`scripts/gen.py`) : ne pas les modifier à la main. Une variante porte le code de l'objet suivi d'un suffixe
(`FON05_face.svg`), pour ne pas prendre le nom de l'icône retenue (`FON05.svg`).

| Fichier | Objet | Version retenue comparée | Raison |
|---|---|---|---|
| `FON05_face.svg` | Borne de lotissement / géodésique | `FON05.svg` (vue de trois quarts) | La vue de face est la plus nette à 16 px, mais peut se lire comme une stèle, un cadenas ou une poubelle ; la vue de trois quarts se lit comme une boîte ou un dé à 24 et 16 px |

Voir `docs/decisions.md` (FON-05).
