# -*- coding: utf-8 -*-
# Les capteurs de distance : les "yeux" de la voiture.
#
# POURQUOI CE FICHIER EXISTE
#
# Avant, l'agent recevait la courbure et la largeur du circuit lues a
# l'avance dans le fichier du trace. Ca marchait, mais ca lui donnait la
# carte : le moyen le plus simple de gagner des points etait d'apprendre
# un trace par coeur. Mesure : 100 % sur le circuit d'entrainement, 0 %
# sur les neuf autres.
#
# Ici on ne lui donne plus que ce qu'il pourrait VOIR depuis la voiture :
# 11 distances jusqu'au bord de la piste, en eventail devant lui. Rien
# ne dit ou il est ni sur quel circuit, donc il n'y a plus rien a
# memoriser - la seule chose qui rapporte est d'apprendre a lire ce
# qu'il y a devant.
#
# On copie exactement la convention du gym Assetto
# (assetto_corsa_gym/AssettoCorsaEnv/sensors_ray_casting.py) : 11 rayons
# etales sur 180 degres, portee 200 m. Comme ca l'agent entraine ici
# retrouve le meme format dans le jeu, sans rien reapprendre.

import numpy as np

import reglages as R


class Capteurs:
    """lance des rayons depuis la voiture et renvoie les distances aux bords"""

    def __init__(self, circuit, nombre=R.CAPTEURS_NOMBRE,
                 portee=R.CAPTEURS_PORTEE, pas_bord=R.CAPTEURS_PAS_BORD):
        # un nombre impair, pour qu'il y ait un rayon pile dans l'axe de la
        # voiture - c'est le plus informatif des onze.
        assert nombre % 2 == 1, "il faut un nombre impair de rayons"
        self.circuit = circuit
        self.nombre = nombre
        self.portee = portee
        self.pas_bord = pas_bord

        # les angles des rayons PAR RAPPORT au nez de la voiture :
        # de -90 a +90 degres, un tous les 18 degres.
        self.angles_relatifs = np.linspace(-np.pi / 2, np.pi / 2, nombre)

        self._fabriquer_bords()

    # ---------------------------------------------------------------
    def _fabriquer_bords(self):
        """les deux bords de piste, en petits segments droits.

        Notre Circuit ne garde que l'axe et la largeur. Les bords sont
        donc a une demi-largeur de part et d'autre de l'axe, le long de
        la normale (perpendiculaire a la piste).
        """
        c = self.circuit
        # on prend un point tous les pas_bord metres et pas tous les
        # metres : ca divise le nombre de segments par autant, pour une
        # erreur de quelques centimetres. Ca compte, la fonction est
        # appelee des millions de fois pendant un entrainement.
        saut = max(1, int(round(self.pas_bord / c.pas)))
        i = np.arange(0, len(c.s), saut)

        x, y, w, cap = c.x[i], c.y[i], c.w[i], c.cap[i]
        # la normale : a 90 degres a gauche de la direction de la piste
        nx, ny = -np.sin(cap), np.cos(cap)

        gx, gy = x + nx * w / 2, y + ny * w / 2      # bord gauche
        dx, dy = x - nx * w / 2, y - ny * w / 2      # bord droit

        # le circuit est une boucle : on referme en recollant le premier
        # point a la fin, sinon il reste un trou par lequel un rayon
        # s'echapperait.
        self.bord_s = c.s[i]
        self.gauche = self._en_segments(np.append(gx, gx[0]),
                                       np.append(gy, gy[0]))
        self.droite = self._en_segments(np.append(dx, dx[0]),
                                        np.append(dy, dy[0]))

    @staticmethod
    def _en_segments(x, y):
        """une suite de points -> une suite de segments [x1, y1, x2, y2]"""
        return np.vstack((x[:-1], y[:-1], x[1:], y[1:])).T

    # ---------------------------------------------------------------
    def _murs_autour(self, s):
        """les segments situes le long du tour autour de la position s.

        Tester les 11 000 segments du circuit a chaque fois serait trop
        lent. Un rayon ne va pas plus loin que 200 m, donc on ne garde
        qu'une fenetre de +/- 250 m le long du tour. Les rayons qui
        partent sur les cotes tapent le bord en quelques metres, et ceux
        qui filent loin suivent la piste, donc ils restent dans la
        fenetre.
        """
        marge = self.portee + 50.0
        n = len(self.bord_s)
        centre = int((s % self.circuit.longueur) / self.circuit.pas
                     / max(1, int(round(self.pas_bord / self.circuit.pas))))
        demi = int(marge / self.pas_bord)
        k = (np.arange(centre - demi, centre + demi) % n)
        return np.vstack((self.gauche[k], self.droite[k]))

    # ---------------------------------------------------------------
    def mesurer(self, s, ecart, angle):
        """les 11 distances, en metres.

        s     : ou on est le long de l'axe
        ecart : decalage par rapport a l'axe (+ a gauche)
        angle : angle entre le nez de la voiture et l'axe de la piste
        """
        c = self.circuit
        # ou est la voiture dans le monde, et vers ou elle regarde
        ax, ay = c.point(s)
        cap = c.direction(s)
        px = ax - np.sin(cap) * ecart
        py = ay + np.cos(cap) * ecart
        vers = cap + angle

        murs = self._murs_autour(s)
        x1, y1, x2, y2 = murs.T
        dx, dy = x2 - x1, y2 - y1

        cosa = np.cos(vers + self.angles_relatifs)[:, None]
        sina = np.sin(vers + self.angles_relatifs)[:, None]

        # un rayon parallele a un segment ne le croise jamais : on met une
        # valeur minuscule au lieu de zero pour ne pas diviser par zero.
        det = cosa * dy - sina * dx
        det[det == 0] = 1e-8

        ox, oy = x1 - px, y1 - py
        # t = a quelle distance le long du rayon
        # u = ou sur le segment (0 = debut, 1 = fin)
        t = (ox * dy - oy * dx) / det
        u = (ox * sina - oy * cosa) / det

        # devant la voiture (t >= 0) ET sur le segment (0 <= u <= 1)
        touche = (t >= 0) & (u >= 0) & (u <= 1)
        t = np.where(touche, t, self.portee)
        return np.minimum(t.min(axis=1), self.portee)

    # ---------------------------------------------------------------
    def expliquer(self, s, ecart, angle):
        d = self.mesurer(s, ecart, angle)
        print("  position %.0f m sur %s, ecart %.1f m" % (s, self.circuit.nom,
                                                          ecart))
        for j, v in enumerate(d):
            deg = np.degrees(self.angles_relatifs[j])
            print("    rayon %2d  %+4.0f deg  %6.1f m  %s"
                  % (j, deg, v, "#" * int(40 * v / self.portee)))
        print("    -> envoye a l'agent :", np.round(d / self.portee, 3))
        return d


# --- verification : on regarde ce que ca donne sur de vrais endroits ---
if __name__ == "__main__":
    import time
    from circuit import Circuit

    monza = Circuit("monza")
    cap = Capteurs(monza)
    print("%d rayons, portee %.0f m, un point de bord tous les %.0f m"
          % (cap.nombre, cap.portee, cap.pas_bord))
    print("%d segments par bord\n" % len(cap.gauche))

    # la grande ligne droite, puis la Variante del Rettifilo
    print("--- ligne droite (s = 300 m) ---")
    cap.expliquer(300, 0.0, 0.0)
    print()
    print("--- Variante del Rettifilo (s = 600 m) ---")
    cap.expliquer(600, 0.0, 0.0)
    print()

    # est-ce assez rapide ? un entrainement fait des millions d'appels
    debut = time.time()
    for _ in range(2000):
        cap.mesurer(1234.0, 0.5, 0.02)
    us = (time.time() - debut) / 2000 * 1e6
    print("%.0f microsecondes par mesure" % us)
    print("-> %.1f s pour un entrainement de 2,5 millions de pas"
          % (us * 2.5e6 / 1e6))
