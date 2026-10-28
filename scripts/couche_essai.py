"""Couche de points d'essai pour les styles QGIS (qgis/essai_bouake.gpkg).

Un point par objet dessiné de la nomenclature, sur une grille autour de Bouaké (environ 1,1 km entre deux
points), plus deux cas pièges pour la catégorie « Code inconnu ou vide » : un code absent de la nomenclature
(XXX-99) et un code non renseigné (NULL). Champs : code_icone, objet, cas. Système : WGS 84 (EPSG:4326).
Le GeoPackage est écrit avec sqlite3 (bibliothèque standard), sans GDAL.

Usage : python scripts/couche_essai.py [--priorite N]
Par défaut, toutes les icônes dessinées sont incluses, quelle que soit leur priorité.
Dépendance : openpyxl >= 3.1 (Python >= 3.9), via gen.py.
"""
import argparse, sqlite3, struct
from gen import RACINE, NOMENCLATURE, lire_nomenclature, libelle
from qml import identifiants, identifiant

SORTIE = RACINE / "qgis" / "essai_bouake.gpkg"
CENTRE = (-5.03, 7.69)   # Bouaké (longitude, latitude)
PAS, COLONNES = 0.01, 6  # degrés entre deux points, points par ligne
WGS84 = ('GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563]],PRIMEM["Greenwich",0],'
         'UNIT["degree",0.0174532925199433],AUTHORITY["EPSG","4326"]]')

def point(x, y, srs=4326):
    """Géométrie GeoPackage : en-tête GP (version 0, petit-boutiste, sans emprise) puis point WKB."""
    return b"GP" + struct.pack("<BBi", 0, 1, srs) + struct.pack("<BIdd", 1, 1, x, y)

def entites(priorite=None):
    """[(code_icone, objet, cas)] : les objets dessinés dans l'ordre de la nomenclature, puis les cas pièges."""
    ids = identifiants()
    out = [(identifiant(code, ids), libelle(objet, code), "nomenclature")
           for code, objet, nom, statut, bloc in lire_nomenclature(NOMENCLATURE, priorite)]
    return out + [("XXX-99", "Code absent de la nomenclature", "code inconnu"), (None, "Code non renseigné", "code vide")]

def ecrire(lignes, chemin=SORTIE):
    chemin.unlink(missing_ok=True)
    n = len(lignes)
    lignes_grille = (n + COLONNES - 1) // COLONNES
    x0 = CENTRE[0] - PAS * (COLONNES - 1) / 2
    y0 = CENTRE[1] + PAS * (lignes_grille - 1) / 2
    xy = [(round(x0 + PAS * (i % COLONNES), 6), round(y0 - PAS * (i // COLONNES), 6)) for i in range(n)]
    xs, ys = [p[0] for p in xy], [p[1] for p in xy]
    with sqlite3.connect(chemin) as db:
        db.execute("PRAGMA application_id = 1196444487")  # « GPKG »
        db.execute("PRAGMA user_version = 10200")         # GeoPackage 1.2
        db.executescript("""
            CREATE TABLE gpkg_spatial_ref_sys (srs_name TEXT NOT NULL, srs_id INTEGER PRIMARY KEY,
              organization TEXT NOT NULL, organization_coordsys_id INTEGER NOT NULL, definition TEXT NOT NULL,
              description TEXT);
            CREATE TABLE gpkg_contents (table_name TEXT NOT NULL PRIMARY KEY, data_type TEXT NOT NULL,
              identifier TEXT UNIQUE, description TEXT DEFAULT '',
              last_change DATETIME NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
              min_x DOUBLE, min_y DOUBLE, max_x DOUBLE, max_y DOUBLE,
              srs_id INTEGER, CONSTRAINT fk_gc_r_srs_id FOREIGN KEY (srs_id) REFERENCES gpkg_spatial_ref_sys(srs_id));
            CREATE TABLE gpkg_geometry_columns (table_name TEXT NOT NULL, column_name TEXT NOT NULL,
              geometry_type_name TEXT NOT NULL, srs_id INTEGER NOT NULL, z TINYINT NOT NULL, m TINYINT NOT NULL,
              CONSTRAINT pk_geom_cols PRIMARY KEY (table_name, column_name));
            CREATE TABLE essai_bouake (fid INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, geom POINT,
              code_icone TEXT, objet TEXT, cas TEXT);
        """)
        db.executemany("INSERT INTO gpkg_spatial_ref_sys VALUES (?,?,?,?,?,?)", [
            ("Undefined cartesian SRS", -1, "NONE", -1, "undefined", "undefined cartesian coordinate reference system"),
            ("Undefined geographic SRS", 0, "NONE", 0, "undefined", "undefined geographic coordinate reference system"),
            ("WGS 84 geodetic", 4326, "EPSG", 4326, WGS84, "longitude/latitude coordinates in decimal degrees on the WGS 84 spheroid")])
        db.execute("INSERT INTO gpkg_contents (table_name, data_type, identifier, description, min_x, min_y, max_x, max_y, srs_id) "
                   "VALUES ('essai_bouake', 'features', 'essai_bouake', 'Points d''essai des styles QGIS', ?, ?, ?, ?, 4326)",
                   (min(xs), min(ys), max(xs), max(ys)))
        db.execute("INSERT INTO gpkg_geometry_columns VALUES ('essai_bouake', 'geom', 'POINT', 4326, 0, 0)")
        db.executemany("INSERT INTO essai_bouake (geom, code_icone, objet, cas) VALUES (?,?,?,?)",
                       [(point(x, y), *l) for (x, y), l in zip(xy, lignes)])
    return n

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Écrit la couche de points d'essai des styles QGIS")
    ap.add_argument("--priorite", type=int, help="défaut : toutes les icônes dessinées")
    a = ap.parse_args()
    n = ecrire(entites(a.priorite))
    print(f"{n} points écrits dans {SORTIE.relative_to(RACINE).as_posix()}")
