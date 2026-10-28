r"""Planches de contrôle visuel : chaque icône à 64, 24 et 16 px + monochrome, et test sur fonds clair/sombre.

Usage : .venv\Scripts\python.exe scripts/planche.py   -> build/planches/planche.png, build/planches/test_fonds.png
        .venv\Scripts\python.exe scripts/planche.py --famille SAN   -> build/planches/planche_SAN.png,
        build/planches/test_fonds_SAN.png
        (lot de dessin : toute la famille, toutes priorités ; lancer d'abord gen.py --famille SAN)
Rendu SVG -> PNG : cairosvg s'il fonctionne, sinon Inkscape en ligne de commande (cherché dans le PATH, puis dans
C:\Program Files\Inkscape\bin\inkscape.exe). En mode Inkscape, toutes les icônes d'une même taille sont exportées
en un seul appel (par lots de LOT fichiers, pour rester sous la limite de longueur des commandes Windows).
Dépendances : pillow >= 10, et cairosvg >= 2.7 OU Inkscape >= 1.0
"""
import argparse, io, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent)); from gen import ICONES, RACINE, NOMENCLATURE, lire_nomenclature, fichier_svg

INKSCAPE_WINDOWS = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
LOT = 40  # nombre maximal de SVG par appel Inkscape

def cairosvg_disponible():
    # cairosvg peut s'importer sans que la bibliothèque Cairo soit présente : on teste un vrai rendu
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=b'<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>')
        return True
    except (ImportError, OSError):
        return False

def trouver_inkscape():
    inkscape = shutil.which("inkscape") or (str(INKSCAPE_WINDOWS) if INKSCAPE_WINDOWS.exists() else None)
    if not inkscape:
        sys.exit("Ni cairosvg ni Inkscape disponibles : installer l'un des deux (voir README).")
    return inkscape

def rendre_tout(demandes):
    """demandes : ensemble de (chemin SVG, taille en px). Renvoie {(chemin, px): Image RGBA}."""
    if cairosvg_disponible():
        import cairosvg
        return {(svg, px): Image.open(io.BytesIO(cairosvg.svg2png(url=str(svg), output_width=px, output_height=px))).convert("RGBA")
                for svg, px in demandes}
    inkscape, rendus = trouver_inkscape(), {}
    with tempfile.TemporaryDirectory() as t:
        for px in sorted({px for _, px in demandes}):
            # Avec plusieurs SVG en entrée, Inkscape écrit chaque PNG à côté de son SVG : on travaille donc sur
            # des copies dans un dossier temporaire par taille, préfixées par le sous-dossier (avec-fond, monochrome)
            dossier = Path(t) / str(px); dossier.mkdir()
            copies = {}
            for svg, _ in (dm for dm in demandes if dm[1] == px):
                copie = dossier / f"{svg.parent.name}__{svg.name}"
                shutil.copyfile(svg, copie); copies[svg] = copie
            liste = list(copies.values())
            for i in range(0, len(liste), LOT):
                r = subprocess.run([inkscape, *map(str, liste[i:i + LOT]), "--export-type=png", f"--export-width={px}"],
                                   capture_output=True, text=True, errors="replace")
                if r.returncode != 0:
                    sys.exit(f"Échec d'Inkscape ({px} px, fichiers {i + 1} à {i + len(liste[i:i + LOT])}), "
                             f"code {r.returncode} :\n{r.stderr.strip() or r.stdout.strip()}")
            for svg, copie in copies.items():
                png = copie.with_suffix(".png")
                if not png.exists():
                    sys.exit(f"Inkscape n'a pas produit {png.name} ({px} px).")
                with Image.open(png) as im:
                    rendus[(svg, px)] = im.convert("RGBA")
    return rendus

def police(taille, gras=False):
    for nom in (("arialbd.ttf", "DejaVuSans-Bold.ttf") if gras else ("arial.ttf", "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(nom, taille)
        except OSError:
            pass
    return ImageFont.load_default()

def main(icones=ICONES, suffixe=""):
    debut = time.perf_counter()
    build = RACINE / "build" / "planches"; build.mkdir(parents=True, exist_ok=True)
    f, fb, ft = police(13), police(13, True), police(18, True)
    ordre = {"formel": 0, "coutumier": 1, "informel": 2, "risque": 3}
    # Noyau : par bloc de test puis par statut ; lot de famille : ordre des codes de la nomenclature
    ic = sorted(icones, key=lambda x: x[0] if suffixe else (str(x[4]), ordre[x[3]]))
    fond = lambda code, nom: RACINE / "svg" / "avec-fond" / fichier_svg(code)
    mono = lambda code, nom: RACINE / "svg" / "monochrome" / fichier_svg(code)
    # Tous les rendus d'abord (un appel Inkscape par taille), l'assemblage ensuite
    r = rendre_tout({(fond(c, n), px) for c, _, n, _, _ in ic for px in (64, 24, 16)} | {(mono(c, n), 32) for c, _, n, _, _ in ic})
    cols, cw, ch = 4, 300, 120
    img = Image.new("RGB", (cols * cw + 20, ((len(ic) + cols - 1) // cols) * ch + 60), "white"); d = ImageDraw.Draw(img)
    d.text((20, 15), f"{len(ic)} icônes : 64, 24 et 16 px, monochrome 32 px", fill="#1F4E5A", font=ft)
    for k, (code, obj, nom, st, bloc) in enumerate(ic):
        x, y = 20 + (k % cols) * cw, 55 + (k // cols) * ch
        p, m = fond(code, nom), mono(code, nom)
        for im, (dx, dy) in ((r[(p, 64)], (0, 0)), (r[(p, 24)], (72, 40)), (r[(p, 16)], (102, 44)), (r[(m, 32)], (124, 32))):
            img.paste(im, (x + dx, y + dy), im)
        d.text((x, y + 72), obj if len(obj) <= 32 else obj[:30] + "…", fill="#222", font=fb)
        d.text((x, y + 90), f"{code} · {st}", fill="#666", font=f)
    img.save(build / f"planche{suffixe}.png")
    bg = Image.new("RGB", (len(ic) * 34 + 20, 90), "white"); dd = ImageDraw.Draw(bg)
    dd.rectangle((0, 0, bg.width, 45), fill="#F2EFE6"); dd.rectangle((0, 45, bg.width, 90), fill="#2B2B2B")
    for k, (code, obj, nom, st, bloc) in enumerate(ic):
        im = r[(fond(code, nom), 24)]
        for yy in (10, 55):
            bg.paste(im, (14 + 34 * k, yy), im)
    bg.resize((bg.width * 2, bg.height * 2), Image.NEAREST).save(build / f"test_fonds{suffixe}.png")
    print(f"build/planches/planche{suffixe}.png et build/planches/test_fonds{suffixe}.png écrits en {time.perf_counter() - debut:.1f} s")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Planches de contrôle visuel")
    ap.add_argument("--famille", help="toute une famille, toutes priorités (ex. SAN), pour un lot de dessin")
    a = ap.parse_args()
    if a.famille:
        main(lire_nomenclature(NOMENCLATURE, famille=a.famille), f"_{a.famille}")
    else:
        main()
