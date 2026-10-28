"""Contrôle de la palette : contraste pictogramme/fond et distinction des couleurs en vision daltonienne simulée.

Usage : python scripts/verifier_palette.py      (code de sortie 1 si un seuil n'est pas respecté)
Seuils : contraste >= 4.5:1 ; écart CIELAB (Delta E 76) >= 10 entre toutes les paires, en vision normale
et en deutéranopie, protanopie, tritanopie (matrices de Machado et al. 2009, sévérité 1.0).
"""
import itertools, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from gen import DOMAINES
JAUNE_RISQUE = "#F9A800"; SEUIL_CONTRASTE, SEUIL_DE = 4.5, 10.0
M = {"deutéranopie": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
     "protanopie": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
     "tritanopie": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]}
def lin(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
def lum(rgb): return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
def lab(rgb):
    r, g, b = rgb; X = 0.4124 * r + 0.3576 * g + 0.1805 * b; Y = lum(rgb); Z = 0.0193 * r + 0.1192 * g + 0.9505 * b
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return (116 * f(Y) - 16, 500 * (f(X / 0.9505) - f(Y)), 200 * (f(Y) - f(Z / 1.089)))
def sim(rgb, m): return [max(0, min(1, sum(m[i][j] * rgb[j] for j in range(3)))) for i in range(3)]

couleurs = sorted(set(DOMAINES.values())) + [JAUNE_RISQUE]
ok = True
for h in couleurs:
    picto = (0.0103 if h == JAUNE_RISQUE else 1.0)          # pictogramme noir (#1A1A1A) sur jaune, blanc ailleurs
    c = (max(lum(lin(h)), picto) + 0.05) / (min(lum(lin(h)), picto) + 0.05)
    flag = "" if c >= SEUIL_CONTRASTE else "  <-- contraste insuffisant"
    ok &= c >= SEUIL_CONTRASTE
    print(f"{h}  contraste {c:4.1f}:1{flag}")
for vis, mat in [("normale", None)] + list(M.items()):
    pires = min((math.dist(lab(lin(a) if mat is None else sim(lin(a), mat)), lab(lin(b) if mat is None else sim(lin(b), mat))), a, b)
                for a, b in itertools.combinations(couleurs, 2))
    flag = "" if pires[0] >= SEUIL_DE else "  <-- couleurs trop proches"
    ok &= pires[0] >= SEUIL_DE
    print(f"vision {vis:13s} écart minimal {pires[0]:5.1f} ({pires[1]} / {pires[2]}){flag}")
print("Palette conforme." if ok else "Palette NON conforme.")
sys.exit(0 if ok else 1)
