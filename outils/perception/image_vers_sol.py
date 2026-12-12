# -*- coding: utf-8 -*-
# Passer d'un pixel de l'image a un point au sol, en metres.
#
# POURQUOI CE FICHIER
#
# L'agent de trajectoire sort ses points en coordonnees image. Impossible
# d'en tirer un rayon de virage, donc impossible d'en tirer une vitesse :
# le meme virage parait plus serre quand il est loin. C'est pour ca que la
# vitesse cible est aujourd'hui desactivee avec la mention
# "non_estimee_sans_calibration".
#
# Le calage de camera fait pour les masques donne exactement ce qui
# manquait. On inverse la projection : un pixel, suppose etre au sol,
# redevient une distance en avant et un ecart lateral, en metres.

import json, os
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))


class SolCamera:
    def __init__(self, fichier=None):
        cfg = json.load(open(fichier or os.path.join(ICI, "camera_capot_abarth.json"),
                             encoding="utf-8"))
        v = cfg["vecteur"]
        (self.avance, self.hauteur, self.tangage, self.foc,
         self.cx, self.cy, self.kt, self.kr) = v[:8]
        self.largeur, self.hauteur_image = cfg["largeur"], cfg["hauteur_image"]

    # ---------------------------------------------------------------
    def sol_vers_image(self, avant, gauche, tangage=0.0, roulis=0.0):
        """(metres devant, metres a gauche) -> (colonne, ligne)"""
        avant = np.asarray(avant, float) - self.avance
        gauche = np.asarray(gauche, float)
        haut = -self.hauteur
        r = self.kr * roulis
        g1 = gauche * np.cos(r) - haut * np.sin(r)
        h1 = gauche * np.sin(r) + haut * np.cos(r)
        t = self.tangage + self.kt * tangage
        prof = avant * np.cos(t) + h1 * np.sin(t)
        h2 = -avant * np.sin(t) + h1 * np.cos(t)
        prof = np.where(np.abs(prof) < 1e-3, 1e-3, prof)
        return self.cx - self.foc * g1 / prof, self.cy - self.foc * h2 / prof

    def image_vers_sol(self, u, v, tangage=0.0, roulis=0.0):
        """(colonne, ligne) -> (metres devant, metres a gauche).

        On suppose que le pixel regarde le sol, c'est-a-dire un plan
        horizontal a la hauteur de la camera en dessous d'elle. Un pixel
        au-dessus de l'horizon ne touche jamais ce plan : on renvoie
        l'infini.
        """
        u = np.asarray(u, float); v = np.asarray(v, float)
        # direction du rayon dans le repere camera
        dg = (self.cx - u) / self.foc
        dh = (self.cy - v) / self.foc
        da = np.ones_like(dg)
        # on defait le tangage
        t = self.tangage + self.kt * tangage
        ct, st = np.cos(t), np.sin(t)
        avant = da * ct - dh * st
        h1 = da * st + dh * ct
        # puis le roulis
        r = self.kr * roulis
        cr, sr = np.cos(r), np.sin(r)
        gauche = dg * cr + h1 * sr
        haut = -dg * sr + h1 * cr
        # ou ce rayon croise-t-il le plan du sol ?
        k = np.where(haut < -1e-6, -self.hauteur / haut, np.inf)
        return avant * k + self.avance, gauche * k

    # ---------------------------------------------------------------
    def rayon_et_vitesse(self, pts_image, adherence, tangage=0.0, roulis=0.0):
        """une trajectoire en pixels -> rayon de courbure et vitesse tenable

        pts_image : (n,2), du plus proche au plus eloigne
        adherence : m/s2 tenables lateralement, mesures sur la voiture
        renvoie (avance, gauche, rayon, vitesse_kmh) pour chaque point
        """
        p = np.asarray(pts_image, float)
        F, G = self.image_vers_sol(p[:, 0], p[:, 1], tangage, roulis)
        bon = np.isfinite(F) & np.isfinite(G)
        F, G = F[bon], G[bon]
        rayon = np.full(len(F), np.inf)
        for i in range(1, len(F) - 1):
            rayon[i] = _rayon_par_trois(F[i-1], G[i-1], F[i], G[i], F[i+1], G[i+1])
        if len(rayon) > 2:
            rayon[0], rayon[-1] = rayon[1], rayon[-2]
        v = np.sqrt(adherence * np.minimum(rayon, 1e5))
        return F, G, rayon, 3.6 * v


def _rayon_par_trois(x1, y1, x2, y2, x3, y3):
    """rayon du cercle passant par trois points ; infini s'ils sont alignes"""
    a = np.hypot(x2 - x1, y2 - y1)
    b = np.hypot(x3 - x2, y3 - y2)
    c = np.hypot(x3 - x1, y3 - y1)
    surface2 = abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1))
    if surface2 < 1e-9:
        return np.inf
    return a * b * c / (2 * surface2)


if __name__ == "__main__":
    s = SolCamera()
    print("Verification : on part de points au sol connus, on les projette")
    print("dans l'image, puis on revient en arriere.\n")
    print("  %-22s %-18s %s" % ("point de depart", "pixel", "retour"))
    ok = True
    for F, G in [(8, 0), (20, 0), (50, 0), (15, 4), (15, -4), (35, 6)]:
        u, v = s.sol_vers_image(F, G)
        F2, G2 = s.image_vers_sol(u, v)
        e = np.hypot(F2 - F, G2 - G)
        ok &= e < 0.01
        print("  %5.0f m / %+3.0f m      (%6.1f, %6.1f)   %5.1f m / %+4.1f m   ecart %.3f m"
              % (F, G, u, v, F2, G2, e))
    print("\n  aller-retour exact :", "oui" if ok else "NON")

    print("\nExemple : une trajectoire qui tourne a gauche, adherence 9 m/s2")
    pts = np.array([[320, 300], [318, 270], [310, 250], [296, 236],
                    [276, 226], [252, 219], [226, 214]], float)
    F, G, R, V = s.rayon_et_vitesse(pts, 9.0)
    for f, g, r, v in zip(F, G, R, V):
        print("   a %5.1f m devant, %+5.1f m de cote : rayon %7s m -> %5.0f km/h"
              % (f, g, ("%.0f" % r) if np.isfinite(r) and r < 1e4 else "droit", v))
