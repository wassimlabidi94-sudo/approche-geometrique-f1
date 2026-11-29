# -*- coding: utf-8 -*-
# La classe Circuit : charge un circuit et repond aux questions dessus.
# C'est la brique de base, tout le reste s'appuie dessus.

import os
import numpy as np
import pandas as pd

import reglages as R

DOSSIER_CIRCUITS = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "..", "..", "Installation", "assetto_corsa_gym", "assetto_corsa_gym",
    "AssettoCorsaConfigs", "tracks")

# les circuits dispo, pour pouvoir boucler dessus
TOUS = ["monza", "imola", "monaco", "china-gp", "ks_laguna_seca",
        "ks_silverstone-gp", "ks_barcelona-layout_gp",
        "ks_red_bull_ring-layout_gp", "indianapolis_sp",
        "thunderhill_raceway_park-twomilewest"]


class Circuit:

    def __init__(self, nom, pas=R.PAS_CIRCUIT, lissage=R.LISSAGE_CIRCUIT):
        self.nom = nom
        self.pas = pas
        self.lissage = lissage
        self._charger()

    def _charger(self):
        chemin = os.path.join(DOSSIER_CIRCUITS, self.nom + ".csv")
        t = pd.read_csv(chemin)
        gx, gy = t.left_border_x.values, t.left_border_y.values
        dx, dy = t.right_border_x.values, t.right_border_y.values

        # l'axe = le milieu des deux bords, la largeur = leur distance
        ax, ay = (gx + dx) / 2, (gy + dy) / 2
        larg = np.hypot(gx - dx, gy - dy)

        # certains fichiers ont des points corrompus (largeur de 1 m ou de 70 m).
        # on les repere par rapport a la largeur mediane et on les remplace
        # en interpolant entre les points valides.
        mediane = np.median(larg)
        bon = (larg > 0.5 * mediane) & (larg < 2.0 * mediane)
        self.points_repares = int((~bon).sum())
        if self.points_repares and bon.sum() > 10:
            i = np.arange(len(larg))
            ax = np.interp(i, i[bon], ax[bon])
            ay = np.interp(i, i[bon], ay[bon])
            larg = np.interp(i, i[bon], larg[bon])

        # on remet un pas regulier d'un point par metre
        s_brut = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ax), np.diff(ay)))])
        self.longueur = s_brut[-1]
        self.s = np.arange(0, self.longueur, self.pas)
        self.x = self._lisser(np.interp(self.s, s_brut, ax))
        self.y = self._lisser(np.interp(self.s, s_brut, ay))
        self.w = np.interp(self.s, s_brut, larg)

        # la courbure
        dx1, dy1 = np.gradient(self.x), np.gradient(self.y)
        dx2, dy2 = np.gradient(dx1), np.gradient(dy1)
        self.k = (dx1 * dy2 - dy1 * dx2) / (dx1**2 + dy1**2)**1.5
        # quelques points resistent au nettoyage et donnent des rayons de 1 m,
        # ce qui n'existe pas sur un circuit (l'epingle de Monaco fait ~6 m).
        # on borne a 5 m de rayon et on compte combien de points sont concernes.
        K_MAX = 1.0 / R.RAYON_MINI_PLAUSIBLE
        self.points_bornes = int((np.abs(self.k) > K_MAX).sum())
        self.k = np.clip(self.k, -K_MAX, K_MAX)
        # le cap = la direction de la piste a cet endroit
        self.cap = np.arctan2(dy1, dx1)

    def _lisser(self, v):
        n = self.lissage
        noyau = np.ones(n) / n
        rallonge = np.concatenate([v[-n:], v, v[:n]])   # le circuit est une boucle
        return np.convolve(rallonge, noyau, mode="same")[n:-n]

    def _case(self, s, devant=0.0):
        """numero de case pour une position + une distance devant"""
        return int((s + devant) / self.pas) % len(self.s)

    # --- ce qu'on demandera au circuit pendant l'entrainement ---

    def courbure(self, s, devant=0.0):
        return self.k[self._case(s, devant)]

    def courbure_max(self, s, de, a):
        """le virage le plus serre entre 'de' et 'a' metres devant.
        On prend le maximum sur l'intervalle, pas la valeur a un point precis :
        sinon un virage court tombe entre deux echantillons et passe inapercu."""
        i = self._case(s, de)
        j = self._case(s, a)
        if j > i:
            bout = self.k[i:j]
        else:                      # on repasse par la ligne de depart
            bout = np.concatenate([self.k[i:], self.k[:j]])
        if len(bout) == 0:
            return self.k[i]
        return bout[int(np.argmax(np.abs(bout)))]

    def largeur(self, s, devant=0.0):
        return self.w[self._case(s, devant)]

    def point(self, s, devant=0.0):
        i = self._case(s, devant)
        return self.x[i], self.y[i]

    def direction(self, s, devant=0.0):
        return self.cap[self._case(s, devant)]

    def rayon_mini(self):
        return 1.0 / np.abs(self.k).max()

    def __repr__(self):
        return "Circuit(%s, %.0f m, rayon mini %.0f m)" % (
            self.nom, self.longueur, self.rayon_mini())


# --- test : on verifie que les 10 circuits se chargent ---
if __name__ == "__main__":
    print("%-38s %8s %9s %13s %8s %6s" % (
        "circuit", "longueur", "rayon min", "largeur", "repares", "bornes"))
    print("-" * 80)
    for nom in TOUS:
        c = Circuit(nom)
        print("%-38s %6.0f m %7.0f m   %4.1f a %4.1f m %6d %6d" % (
            nom, c.longueur, c.rayon_mini(), c.w.min(), c.w.max(),
            c.points_repares, c.points_bornes))
