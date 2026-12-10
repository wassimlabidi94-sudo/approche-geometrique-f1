# -*- coding: utf-8 -*-
# La classe Etat : assemble les nombres que voit l'IA.
#
# CE QUI A CHANGE, ET POURQUOI
#
# Avant, l'agent recevait 20 nombres, dont 16 lus dans le fichier du
# circuit : la courbure et la largeur a 5, 10, 20, 40, 80, 150, 250 et
# 400 m devant lui. Autrement dit on lui donnait la carte. Resultat
# mesure : 100 % de tours finis sur le circuit d'entrainement, 0 % sur
# les neuf autres. Il n'avait pas appris a piloter, il avait appris un
# trace.
#
# Maintenant il recoit 13 nombres, et plus aucun ne vient de la carte :
#
#   1   vitesse      le compteur de la voiture
#   1   rotation     le gyroscope de la voiture
#   11  distances    les capteurs (voir capteurs.py)
#
# L'ecart au centre et l'angle par rapport a l'axe ont disparu eux
# aussi : ils etaient mesures PAR RAPPORT A LA PISTE, donc c'etait
# encore de la carte. De toute facon les capteurs les remplacent : quand
# le rayon de gauche dit 3 m et celui de droite 9 m, la voiture sait
# qu'elle est collee a gauche.
#
# L'ancienne version est gardee a cote dans etat_avec_carte.py.old, pour
# pouvoir comparer les deux dans le rapport.

import numpy as np

import reglages as R
from capteurs import Capteurs


class Etat:

    V_MAX = R.VITESSE_MAX_ECHELLE
    ROT_MAX = R.ROTATION_MAX_ECHELLE
    PORTEE = R.CAPTEURS_PORTEE

    def __init__(self, circuit, demi_largeur_voiture=R.LARGEUR_VOITURE / 2):
        self.circuit = circuit
        self.demi_voiture = demi_largeur_voiture
        # Fabriquer les bords de piste coute un peu de temps, et
        # environnement.py refait un Etat a chaque debut d'essai. On
        # range donc les capteurs sur le circuit lui-meme : comme ca ils
        # ne sont construits qu'une fois par circuit.
        if not hasattr(circuit, "_capteurs"):
            circuit._capteurs = Capteurs(circuit)
        self.capteurs = circuit._capteurs

    def taille(self):
        """combien de nombres l'IA recoit : 1 + 1 + 11"""
        return 2 + self.capteurs.nombre

    def calculer(self, s, ecart, angle, vitesse, rotation):
        """
        s        : ou on est sur le circuit, en metres
        ecart    : decalage par rapport a l'axe, en metres (+ a gauche)
        angle    : angle entre le nez de la voiture et l'axe, en radians
        vitesse  : en km/h
        rotation : vitesse de rotation, en rad/s

        renvoie les 13 nombres, tous entre -1 et 1.

        s, ecart et angle ne sont PAS donnes a l'agent : ils servent
        seulement a savoir ou lancer les rayons. C'est le simulateur qui
        les connait, pas le pilote - exactement comme dans le jeu, ou
        c'est Assetto qui sait ou est la voiture.
        """
        v = []

        # --- ce que la voiture mesure sur elle-meme (2 nombres) ---
        v.append(np.clip(vitesse / self.V_MAX, 0, 1))
        v.append(np.clip(rotation / self.ROT_MAX, -1, 1))

        # --- ce qu'elle voit devant elle (11 nombres) ---
        d = self.capteurs.mesurer(s, ecart, angle)
        for x in d:
            v.append(np.clip(x / self.PORTEE, 0, 1))

        return np.array(v, dtype=np.float32)

    def expliquer(self, s, ecart, angle, vitesse, rotation):
        """la meme chose en version lisible, pour verifier ce qu'on envoie"""
        v = self.calculer(s, ecart, angle, vitesse, rotation)
        print("position %.0f m sur %s (l'agent ne le sait pas)"
              % (s, self.circuit.nom))
        print()
        print("  %-26s %8s %9s" % ("", "reel", "envoye"))
        print("  %-26s %8.0f %9.3f" % ("vitesse (km/h)", vitesse, v[0]))
        print("  %-26s %8.2f %9.3f" % ("rotation (rad/s)", rotation, v[1]))
        print()
        d = self.capteurs.mesurer(s, ecart, angle)
        for j, x in enumerate(d):
            deg = np.degrees(self.capteurs.angles_relatifs[j])
            print("  capteur %2d  %+4.0f deg %9.1f %9.3f   %s"
                  % (j, deg, x, v[2 + j], "#" * int(30 * x / self.PORTEE)))
        print()
        print("  total : %d nombres, tous entre %.2f et %.2f"
              % (len(v), v.min(), v.max()))


# --- test ---
if __name__ == "__main__":
    from circuit import Circuit

    monza = Circuit("monza")
    etat = Etat(monza)

    print("l'IA recoit %d nombres\n" % etat.taille())
    # la voiture arrive sur la Variante : 900 m, 214 km/h, 1.8 m a droite
    etat.expliquer(s=900, ecart=-1.8, angle=np.radians(-2.4),
                   vitesse=214, rotation=0.08)
