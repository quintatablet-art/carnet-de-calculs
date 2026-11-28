"""Dessine l'icône de l'app et les écrans de démarrage, sans aucune bibliothèque.

    python outils/dessiner-icone.py

Crée dans assets/ :
- icon-only.png   1024×1024, fond bleu, une bande de calcul (deux nombres, un trait, un résultat bleu)
- splash.png      2732×2732, fond clair, l'icône au centre
- splash-dark.png 2732×2732, fond sombre, l'icône au centre
"""
import struct
import zlib
from pathlib import Path

BLEU = (0x2F, 0x55, 0xE0)
ENCRE = (0x18, 0x20, 0x2E)
BLANC = (0xFF, 0xFF, 0xFF)
TRAIT_CLAIR = (0xD9, 0xDF, 0xEA)
FOND_CLAIR = (0xEE, 0xF1, 0xF6)
FOND_SOMBRE = (0x0F, 0x14, 0x20)


class Toile:
    def __init__(self, w, h, fond):
        self.w, self.h = w, h
        ligne = bytes(fond) * w
        self.lignes = [bytearray(ligne) for _ in range(h)]

    def rect(self, x0, y0, x1, y1, couleur, rayon=0):
        x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
        rayon = int(round(rayon))
        c = bytes(couleur)
        for y in range(max(0, y0), min(self.h, y1)):
            dx = 0
            if rayon:
                # retrait horizontal dans les coins arrondis
                if y < y0 + rayon:
                    d = y0 + rayon - y - 0.5
                elif y >= y1 - rayon:
                    d = y - (y1 - rayon) + 0.5
                else:
                    d = 0
                if d > 0:
                    dx = rayon - int((max(0.0, rayon * rayon - d * d)) ** 0.5)
            a, b = max(0, x0 + dx), min(self.w, x1 - dx)
            if b > a:
                self.lignes[y][a * 3:b * 3] = c * (b - a)

    def png(self, chemin):
        brut = b"".join(b"\x00" + bytes(l) for l in self.lignes)
        def bloc(t, d):
            return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
        donnees = (b"\x89PNG\r\n\x1a\n"
                   + bloc(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
                   + bloc(b"IDAT", zlib.compress(brut, 9))
                   + bloc(b"IEND", b""))
        Path(chemin).write_bytes(donnees)


def motif(t, ox, oy, k):
    """La bande de calcul, dessinée dans un carré de 1024 × k placé en (ox, oy)."""
    R = lambda x0, y0, x1, y1, c, r=0: t.rect(ox + x0 * k, oy + y0 * k, ox + x1 * k, oy + y1 * k, c, r * k)
    R(232, 150, 792, 874, BLANC, 56)          # papier
    R(472, 250, 712, 296, ENCRE, 10)          # 1er nombre
    R(312, 357, 360, 369, ENCRE, 4)           # signe +
    R(330, 339, 342, 387, ENCRE, 4)
    R(392, 340, 712, 386, ENCRE, 10)          # 2e nombre
    R(312, 446, 712, 462, ENCRE, 6)           # trait
    R(432, 500, 712, 556, BLEU, 12)           # résultat
    R(312, 640, 712, 660, TRAIT_CLAIR, 10)    # suite du ruban
    R(432, 710, 712, 730, TRAIT_CLAIR, 10)


dossier = Path(__file__).resolve().parent.parent / "assets"
dossier.mkdir(exist_ok=True)

icone = Toile(1024, 1024, BLEU)
motif(icone, 0, 0, 1)
icone.png(dossier / "icon-only.png")

for nom, fond in (("splash.png", FOND_CLAIR), ("splash-dark.png", FOND_SOMBRE)):
    s = Toile(2732, 2732, fond)
    taille = 560
    ox = oy = (2732 - taille) / 2
    s.rect(ox, oy, ox + taille, oy + taille, BLEU, 126)
    motif(s, ox, oy, taille / 1024)
    s.png(dossier / nom)

print("Images écrites dans", dossier)
