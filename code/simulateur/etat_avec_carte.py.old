# -*- coding: utf-8 -*-
# La classe Etat : assemble les 18 nombres que voit l'IA.
# Elle ne calcule rien de compliquee, elle va chercher les infos dans le
# Circuit, les range toujours dans le meme ordre, et les met a l'echelle.

import numpy as np

import reglages as R


class Etat:

    # tout vient de reglages.py
    DISTANCES = R.DISTANCES_REGARD
    V_MAX = R.VITESSE_MAX_ECHELLE
    K_MAX = R.COURBURE_MAX_ECHELLE
    ROT_MAX = R.ROTATION_MAX_ECHELLE
    ANGLE_MAX = np.radians(R.ANGLE_MAX_ECHELLE)
    LARGEUR_REF = R.LARGEUR_REF_ECHELLE

    def __init__(self, circuit, demi_largeur_voiture=R.LARGEUR_VOITURE / 2):
        self.circuit = circuit
        self.demi_voiture = demi_largeur_voiture

    def taille(self):
        """combien de nombres l'IA recoit : 4 + 7 + 7"""
        return 4 + 2 * len(self.DISTANCES)

    def calculer(self, s, ecart, angle, vitesse, rotation):
        """
        s        : ou on est sur le circuit, en metres
        ecart    : decalage par rapport a l'axe, en metres (+ a gauche)
        angle    : angle entre le nez de la voiture et l'axe, en radians
        vitesse  : en km/h
        rotation : vitesse de rotation, en rad/s

        renvoie les 18 nombres, tous entre -1 et 1
        """
        v = []

        # --- groupe 1 : ou j'en suis (4 nombres) ---
        # l'ecart est exprime en fraction de la place dispo :
        # 0 = au milieu, 1 = la voiture touche le bord
        place = self.circuit.largeur(s) / 2 - self.demi_voiture
        v.append(np.clip(ecart / max(place, 0.1), -1, 1))
        v.append(np.clip(angle / self.ANGLE_MAX, -1, 1))
        v.append(np.clip(vitesse / self.V_MAX, 0, 1))
        v.append(np.clip(rotation / self.ROT_MAX, -1, 1))

        # --- groupe 2 : la courbure devant ---
        # pour chaque tranche, le virage le plus serre qui s'y trouve
        precedent = 0.0
        for d in self.DISTANCES:
            k = self.circuit.courbure_max(s, precedent, d)
            v.append(np.clip(k / self.K_MAX, -1, 1))
            precedent = d

        # --- groupe 3 : la largeur devant (7 nombres) ---
        for d in self.DISTANCES:
            v.append(np.clip(self.circuit.largeur(s, d) / self.LARGEUR_REF, 0, 1))

        return np.array(v, dtype=np.float32)

    def expliquer(self, s, ecart, angle, vitesse, rotation):
        """la meme chose en version lisible, pour verifier ce qu'on envoie"""
        v = self.calculer(s, ecart, angle, vitesse, rotation)
        print("position %.0f m sur %s" % (s, self.circuit.nom))
        print()
        print("  %-26s %8s %9s" % ("", "reel", "envoye"))
        print("  %-26s %8.2f %9.3f" % ("ecart au centre (m)", ecart, v[0]))
        print("  %-26s %8.1f %9.3f" % ("angle (deg)", np.degrees(angle), v[1]))
        print("  %-26s %8.0f %9.3f" % ("vitesse (km/h)", vitesse, v[2]))
        print("  %-26s %8.2f %9.3f" % ("rotation (rad/s)", rotation, v[3]))
        print()
        prec = 0.0
        for i, d in enumerate(self.DISTANCES):
            k = self.circuit.courbure_max(s, prec, d)
            r = abs(1 / k) if abs(k) > 1e-6 else 99999
            print("  virage le plus serre entre %3.0f et %3d m : %+.4f %7.3f"
                  "   (rayon %.0f m)" % (prec, d, k, v[4 + i], min(r, 99999)))
            prec = d
        print()
        n = len(self.DISTANCES)
        for i, d in enumerate(self.DISTANCES):
            print("  largeur  a %3d m %10.1f %9.3f" % (
                d, self.circuit.largeur(s, d), v[4 + n + i]))
        print()
        print("  total : %d nombres, tous entre %.2f et %.2f" % (
            len(v), v.min(), v.max()))


# --- test ---
if __name__ == "__main__":
    from circuit import Circuit

    monza = Circuit("monza")
    etat = Etat(monza)

    print("l'IA recoit %d nombres\n" % etat.taille())
    # la voiture arrive sur la Variante : 857 m, 214 km/h, 1.8 m a droite
    etat.expliquer(s=857, ecart=-1.8, angle=np.radians(-2.4),
                   vitesse=214, rotation=0.08)
