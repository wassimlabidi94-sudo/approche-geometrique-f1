# -*- coding: utf-8 -*-
# Generateur de circuits au hasard.
#
# POURQUOI CE FICHIER EXISTE
#
# Tant qu'on entraine l'agent sur de vrais circuits, il apprend CES
# circuits. On l'a mesure : entraine sur Indianapolis, il fait 100 % chez
# lui et 0 % sur les neuf autres. Il n'avait pas appris a piloter, il
# avait appris un trace.
#
# Avec des circuits tires au hasard, il n'y a plus rien a memoriser : a
# chaque essai le trace est different. Le seul moyen de s'en sortir est
# d'apprendre a LIRE un virage. C'est ce qui permet d'arriver sur une
# piste inconnue et de rouler tout de suite, sans tour de reconnaissance.
#
# Comment un trace est fabrique :
#   1. on part d'un cercle
#   2. on le deforme avec quelques ondulations de tailles differentes
#      (une grande = la forme generale, des petites = les virages)
#   3. on verifie qu'il reste pilotable (pas de virage impossible,
#      pas de boucle qui se recoupe)

import numpy as np

import reglages as R


# =====================================================================
#  REGLAGES DU GENERATEUR
# =====================================================================

LONGUEUR_MINI = 1500.0      # m, un circuit plus court n'a pas d'interet
LONGUEUR_MAXI = 6000.0
LARGEUR_MINI = 9.0          # m, comme un vrai circuit
LARGEUR_MAXI = 16.0
# On impose une fenetre DES DEUX COTES pour le virage le plus serre.
# Le plancher evite les traces injouables. Le plafond est aussi important :
# sans lui, le generateur sort surtout des ovales (rayon mini median mesure
# a 226 m), et on reproduirait exactement l'erreur d'Indianapolis - un agent
# qui n'a jamais vu de virage lent.
RAYON_MINI_VOULU = 12.0     # m, en dessous c'est injouable
RAYON_MINI_MAXI = 100.0     # m, au dessus le trace est trop facile
ONDULATIONS = (2, 7)        # combien de bosses : peu = circuit rapide,
                            # beaucoup = circuit tortueux


class CircuitGenere:
    """un circuit tire au hasard, utilisable comme la classe Circuit.

    On fournit les memes attributs (s, x, y, w, k, cap, longueur) et les
    memes methodes, pour que tout le reste du code ne voie pas la
    difference entre un vrai circuit et un trace invente.
    """

    def __init__(self, graine=None, pas=R.PAS_CIRCUIT,
                 lissage=R.LISSAGE_CIRCUIT):
        self.nom = "aleatoire_%s" % (graine if graine is not None else "?")
        self.pas = pas
        self.lissage = lissage
        self.graine = graine
        self._fabriquer()

    # ---------------------------------------------------------------
    def _un_essai(self, rng):
        """une tentative de trace ; peut sortir quelque chose d'injouable"""
        # le rayon moyen fixe la taille du circuit
        rayon_moyen = rng.uniform(LONGUEUR_MINI, LONGUEUR_MAXI) / (2 * np.pi)

        # on echantillonne le tour en angles
        n = 2000
        theta = np.linspace(0, 2 * np.pi, n, endpoint=False)

        # on deforme le cercle : chaque ondulation est une sinusoide qui
        # fait un nombre entier de tours, sinon le circuit ne se refermerait
        # pas sur lui-meme
        rayon = np.ones(n) * rayon_moyen
        combien = rng.integers(ONDULATIONS[0], ONDULATIONS[1] + 1)
        for _ in range(combien):
            tours = int(rng.integers(1, 8))          # 1 a 7 bosses
            # on divise par la racine du nombre de bosses et non par le
            # nombre lui-meme : sinon les ondulations rapides deviennent
            # minuscules et il ne sort que des courbes douces.
            ampleur = rng.uniform(0.05, 0.45) / np.sqrt(tours)
            phase = rng.uniform(0, 2 * np.pi)
            rayon += rayon_moyen * ampleur * np.sin(tours * theta + phase)

        x = rayon * np.cos(theta)
        y = rayon * np.sin(theta)

        # la largeur varie lentement le long du tour, comme en vrai
        larg = np.ones(n) * rng.uniform(LARGEUR_MINI, LARGEUR_MAXI)
        for _ in range(2):
            tours = int(rng.integers(1, 4))
            larg += rng.uniform(-1.5, 1.5) * np.sin(tours * theta
                                                    + rng.uniform(0, 6.28))
        larg = np.clip(larg, LARGEUR_MINI, LARGEUR_MAXI)
        return x, y, larg

    # ---------------------------------------------------------------
    def _fabriquer(self):
        rng = np.random.default_rng(self.graine)

        for tentative in range(200):
            x, y, larg = self._un_essai(rng)

            # meme traitement que pour un vrai circuit : pas regulier d'un
            # metre, puis lissage
            d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x),
                                                        np.diff(y)))])
            # on referme la boucle
            d = np.append(d, d[-1] + np.hypot(x[0] - x[-1], y[0] - y[-1]))
            xf = np.append(x, x[0])
            yf = np.append(y, y[0])
            lf = np.append(larg, larg[0])

            longueur = d[-1]
            if not (LONGUEUR_MINI <= longueur <= LONGUEUR_MAXI):
                continue

            s = np.arange(0, longueur, self.pas)
            xs = self._lisser(np.interp(s, d, xf))
            ys = self._lisser(np.interp(s, d, yf))
            ws = np.interp(s, d, lf)

            k, cap = self._courbure(xs, ys)

            # trop serre = injouable ; trop ouvert = un ovale, inutile
            rayon_mini = 1.0 / max(np.abs(k).max(), 1e-9)
            if not (RAYON_MINI_VOULU <= rayon_mini <= RAYON_MINI_MAXI):
                continue

            # un trace qui se recoupe n'a pas de sens : on verifie qu'aucun
            # point n'est trop proche d'un point eloigne le long du tour
            if self._se_recoupe(xs, ys, ws):
                continue

            self.longueur = longueur
            self.s, self.x, self.y, self.w = s, xs, ys, ws
            self.k, self.cap = k, cap
            self.points_repares = 0
            self.points_bornes = 0
            self.tentatives = tentative + 1
            return

        raise RuntimeError("aucun trace jouable trouve en 200 tentatives")

    # ---------------------------------------------------------------
    def _courbure(self, x, y):
        dx1, dy1 = np.gradient(x), np.gradient(y)
        dx2, dy2 = np.gradient(dx1), np.gradient(dy1)
        k = (dx1 * dy2 - dy1 * dx2) / (dx1**2 + dy1**2)**1.5
        K_MAX = 1.0 / R.RAYON_MINI_PLAUSIBLE
        return np.clip(k, -K_MAX, K_MAX), np.arctan2(dy1, dx1)

    def _se_recoupe(self, x, y, w):
        """deux portions eloignees du tour qui se touchent = trace invalide"""
        pas = 10                                  # on teste un point sur 10
        px, py = x[::pas], y[::pas]
        n = len(px)
        # distance de chaque point a tous les autres
        dx = px[:, None] - px[None, :]
        dy = py[:, None] - py[None, :]
        dist = np.hypot(dx, dy)
        # on ignore les voisins le long du tour (et on gere le bouclage)
        i = np.arange(n)
        ecart_le_long = np.abs(i[:, None] - i[None, :])
        ecart_le_long = np.minimum(ecart_le_long, n - ecart_le_long)
        loin = ecart_le_long > (n // 8)
        if not loin.any():
            return False
        return bool((dist[loin] < w.max() * 1.5).any())

    def _lisser(self, v):
        n = self.lissage
        if n <= 1:
            return v
        noyau = np.ones(n) / n
        # le circuit est une boucle : on lisse en circulaire
        return np.convolve(np.concatenate([v[-n:], v, v[:n]]),
                           noyau, mode="same")[n:-n]

    # --- les memes methodes que Circuit, pour que rien d'autre ne change ---
    def _case(self, s, devant=0.0):
        return int(((s + devant) % self.longueur) / self.pas) % len(self.s)

    def courbure(self, s, devant=0.0):
        return self.k[self._case(s, devant)]

    def courbure_max(self, s, de, a):
        i, j = self._case(s, de), self._case(s, a)
        bout = self.k[i:j] if j > i else np.concatenate([self.k[i:], self.k[:j]])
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
        return 1.0 / max(np.abs(self.k).max(), 1e-9)

    def __repr__(self):
        return ("<CircuitGenere %s : %.0f m, largeur %.1f a %.1f m, "
                "rayon mini %.0f m>"
                % (self.nom, self.longueur, self.w.min(), self.w.max(),
                   self.rayon_mini()))


# --- verification : on en fabrique quelques-uns et on regarde ce que ca donne ---
if __name__ == "__main__":
    import time

    print("  On fabrique 200 circuits au hasard.\n")
    debut = time.time()
    faits = [CircuitGenere(graine=i) for i in range(200)]
    duree = time.time() - debut

    L = np.array([c.longueur for c in faits])
    Rm = np.array([c.rayon_mini() for c in faits])
    W = np.array([c.w.mean() for c in faits])
    T = np.array([c.tentatives for c in faits])

    print("  %-24s %6.0f  %6.0f  %6.0f" % ("", 0, 50, 100))
    print("  %-24s %6s  %6s  %6s" % ("", "mini", "median", "maxi"))
    print("  " + "-" * 48)
    for nom, v, u in [("longueur", L, "m"), ("rayon mini", Rm, "m"),
                      ("largeur moyenne", W, "m")]:
        print("  %-24s %6.0f  %6.0f  %6.0f  %s"
              % (nom, v.min(), np.median(v), v.max(), u))
    print()
    print("  tentatives par circuit : %.1f en moyenne (max %d)"
          % (T.mean(), T.max()))
    print("  %.0f ms par circuit" % (1000 * duree / len(faits)))
    print()

    # comparaison avec les vrais circuits
    print("  Pour comparer, nos vrais circuits :")
    print("    Indianapolis  4065 m, rayon mini 180 m  (aucun virage lent)")
    print("    Monza         5788 m, rayon mini  10 m")
    print("    Monaco        3379 m, rayon mini   5 m")
    print()
    serres = (Rm < 60).sum()
    print("  Parmi nos 200 traces, %d ont un virage de moins de 60 m de rayon"
          % serres)
    print("  -> l'agent rencontrera des virages lents a chaque essai,")
    print("     ce qui n'arrivait jamais a Indianapolis.")
