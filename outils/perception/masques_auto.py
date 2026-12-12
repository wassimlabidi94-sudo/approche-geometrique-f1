# -*- coding: utf-8 -*-
# Fabriquer automatiquement les masques de piste a partir de la geometrie.
#
# POURQUOI
#
# Pour entrainer un reseau de perception, il faut lui montrer des images
# avec la bonne reponse : ces pixels-la sont de la piste. Cette reponse est
# aujourd'hui faite a la main, au polygone, image par image. C'est ce qui
# limite le nombre de circuits sur lesquels on peut valider.
#
# Ici on la calcule. On connait la position et le cap de la voiture a chaque
# image (telemetrie) et les bordures du circuit en coordonnees monde
# (fichiers du gym). Il suffit donc de projeter ces bordures dans l'image.
#
# Le fichier du circuit ne sert qu'a fabriquer les reponses, une fois, a
# l'entrainement. Le reseau entraine, lui, ne recoit qu'une image.

import numpy as np
import cv2


class Camera:
    """modele de camera embarquee : ou tombe un point du monde dans l'image"""

    def __init__(self, avance, hauteur, tangage, foc, cx, cy,
                 coef_tangage=1.0, coef_roulis=1.0, bas_capot=None,
                 portee_max=140.0):
        self.avance = avance          # m, decalage vers l'avant
        self.hauteur = hauteur        # m, au-dessus du repere voiture
        self.tangage = tangage        # rad, inclinaison de montage
        self.foc = foc                # px
        self.cx, self.cy = cx, cy     # px, centre optique
        self.coef_tangage = coef_tangage
        self.coef_roulis = coef_roulis
        # Le capot cache le bas de l'image, et son bord est courbe : on
        # garde donc une ligne limite PAR COLONNE et non une seule valeur.
        # Avec une simple ligne droite, le masque debordait sur le capot et
        # c'etait la premiere source d'erreur.
        self.bas_capot = bas_capot
        # Au-dela, la piste passe derriere une bosse ou se perd dans le
        # decor : on ne la dessine plus.
        self.portee_max = portee_max

    def vecteur(self):
        return np.array([self.avance, self.hauteur, self.tangage, self.foc,
                         self.cx, self.cy, self.coef_tangage, self.coef_roulis])

    @staticmethod
    def depuis_vecteur(v, bas_capot=None):
        return Camera(*v, bas_capot=bas_capot)

    def projeter(self, pts, pos, yaw, tangage_voiture=0.0, roulis_voiture=0.0):
        """pts (n,3) en coordonnees monde -> pixels (n,2) et profondeur (n,)"""
        c, s = np.cos(yaw), np.sin(yaw)
        cam = pos + np.array([c * self.avance, s * self.avance, self.hauteur])
        d = pts - cam
        avant = d[:, 0] * c + d[:, 1] * s
        gauche = -d[:, 0] * s + d[:, 1] * c
        haut = d[:, 2]

        r = self.coef_roulis * roulis_voiture
        cr, sr = np.cos(r), np.sin(r)
        g1 = gauche * cr - haut * sr
        h1 = gauche * sr + haut * cr

        t = self.tangage + self.coef_tangage * tangage_voiture
        ct, st = np.cos(t), np.sin(t)
        prof = avant * ct + h1 * st
        h2 = -avant * st + h1 * ct

        sur = np.where(np.abs(prof) < 1e-3, 1e-3, prof)
        u = self.cx - self.foc * g1 / sur
        v = self.cy - self.foc * h2 / sur
        return np.stack([u, v], 1), prof


class Circuit:
    """les bordures du circuit, et de quoi retrouver ou on est dessus"""

    def __init__(self, csv, altitudes=None):
        import pandas as pd
        d = pd.read_csv(csv)
        self.gauche = np.stack([d.left_border_x.values, d.left_border_y.values], 1)
        self.droite = np.stack([d.right_border_x.values, d.right_border_y.values], 1)
        self.axe = np.stack([d.pos_x.values, d.pos_y.values], 1)
        self.n = len(self.axe)
        self.altitudes = (np.zeros(self.n) if altitudes is None
                          else np.asarray(altitudes, float))

    def plus_proche(self, x, y):
        """l'indice du point de l'axe le plus proche de la voiture.

        On cherche par la distance et non par la position sur le tour : le
        fichier du circuit n'a pas forcement ses points repartis
        regulierement, et son origine n'est pas forcement la ligne de
        depart. Chercher par la position donnait des decalages de plus de
        cent metres sur certaines images.
        """
        d = self.axe - np.array([x, y])
        return int(np.argmin(d[:, 0] ** 2 + d[:, 1] ** 2))

    def altitudes_depuis_tour(self, xs, ys, zs):
        """releve l'altitude du sol en recollant un tour enregistre sur l'axe"""
        alt = np.full(self.n, np.nan)
        for x, y, z in zip(xs, ys, zs):
            alt[self.plus_proche(x, y)] = z
        bons = ~np.isnan(alt)
        if bons.sum() < 2:
            raise ValueError("pas assez de points pour relever l'altitude")
        idx = np.arange(self.n)
        # interpolation circulaire
        iv, av = idx[bons], alt[bons]
        alt = np.interp(idx, iv, av, period=self.n)
        self.altitudes = alt
        return alt

    def devant(self, i0, portee=400, elargir=1.0, decaler=0.0):
        """les deux bordures devant la voiture.

        elargir et decaler rattrapent le petit ecart entre les bordures du
        fichier et la limite peinte que l'oeil annote : le fichier donne la
        surface roulante telle que le jeu la connait, qui ne tombe pas
        toujours pile sur la ligne blanche.
        """
        k = (i0 + np.arange(-10, portee)) % self.n
        axe = self.axe[k]
        g2 = axe + (self.gauche[k] - axe) * elargir
        d2 = axe + (self.droite[k] - axe) * elargir
        if decaler:
            n = g2 - d2
            n = n / np.maximum(np.hypot(n[:, 0], n[:, 1])[:, None], 1e-6)
            g2 = g2 + n * decaler
            d2 = d2 + n * decaler
        g = np.column_stack([g2, self.altitudes[k]])
        d = np.column_stack([d2, self.altitudes[k]])
        return g, d


def masque_piste(circuit, camera, pos, yaw, tangage=0.0, roulis=0.0,
                 taille=(640, 360), portee=400, elargir=1.0, decaler=0.0):
    """le masque de la piste vue depuis cette position (1 = piste)"""
    W, H = taille
    g, d = circuit.devant(circuit.plus_proche(pos[0], pos[1]), portee,
                          elargir, decaler)
    g, d = _couper_au_plan_proche(g, d, camera, pos, yaw, tangage, roulis)
    if len(g) < 2:
        return np.zeros((H, W), np.uint8)
    pg, fg = camera.projeter(g, pos, yaw, tangage, roulis)
    pd_, fd = camera.projeter(d, pos, yaw, tangage, roulis)
    # On garde une tranche de piste des que l'un de ses deux bords est
    # visible et a portee. Exiger les DEUX coupait le polygone en biais a
    # l'exterieur des virages, ou le bord exterieur est bien plus loin que
    # l'interieur.
    bon = np.minimum(fg, fd) < camera.portee_max
    if bon.sum() < 3:
        return np.zeros((H, W), np.uint8)
    poly = np.concatenate([pg[bon], pd_[bon][::-1]])
    poly = np.clip(poly, -4 * W, 4 * W).astype(np.int32)
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [poly], 1)
    if camera.bas_capot is not None:
        limite = np.asarray(camera.bas_capot)
        if limite.ndim == 0:
            m[int(limite):, :] = 0
        else:
            lignes = np.arange(H)[:, None]
            m[lignes >= limite[None, :]] = 0
    return m


def _couper_au_plan_proche(g, d, camera, pos, yaw, tangage, roulis, mini=1.5):
    """coupe les bordures juste devant la camera, au lieu de jeter les points.

    Le point de bordure qui se trouve pile a cote de la voiture a une
    profondeur nulle : il est a 90 degres, ni devant ni derriere. En le
    jetant simplement, le masque ne commencait qu'a huit metres et il
    manquait tout le premier plan. On coupe donc le contour a 1,5 m
    devant la camera, en interpolant entre le dernier point derriere et
    le premier devant, comme le fait n'importe quel moteur 3D.
    """
    _, fg = camera.projeter(g, pos, yaw, tangage, roulis)
    _, fd = camera.projeter(d, pos, yaw, tangage, roulis)
    devant = (fg > mini) & (fd > mini)
    ou = np.flatnonzero(devant)
    if len(ou) < 2:
        return g[:0], d[:0]
    i, j = ou[0], ou[-1] + 1
    g2, d2 = g[i:j].copy(), d[i:j].copy()
    if i > 0:                      # on prolonge vers l'arriere jusqu'au plan
        for bord, prof, sortie in ((g, fg, g2), (d, fd, d2)):
            a, b = prof[i - 1], prof[i]
            if b > a:
                t = (mini - a) / (b - a)
                sortie[0] = bord[i - 1] + t * (bord[i] - bord[i - 1])
    return g2, d2


def recouvrement(a, b):
    u = np.logical_or(a, b).sum()
    return float(np.logical_and(a, b).sum()) / u if u else 0.0
