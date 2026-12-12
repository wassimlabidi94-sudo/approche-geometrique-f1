# -*- coding: utf-8 -*-
# Jusqu'ou faut-il voir pour rouler a une vitesse donnee ?
#
# Une voiture ne peut pas aller plus vite que ce que sa vue lui permet
# d'arreter. Si le plan de trajectoire ne va qu'a 23 m, il est inutile de
# relever la consigne de vitesse : le probleme n'est pas la consigne, c'est
# la vue.
#
#   distance d'arret = v^2 / (2 a) + v * temps_de_reaction
#
# On inverse pour trouver la vitesse tenable a une portee donnee.

import numpy as np

def vitesse_tenable(portee_m, adherence=9.0, reaction_s=0.2):
    """km/h que l'on peut tenir en ne voyant que portee_m devant soi"""
    # v^2/(2a) + v*r = d  ->  v^2 + 2 a r v - 2 a d = 0
    a, r = adherence, reaction_s
    v = -a * r + np.sqrt((a * r) ** 2 + 2 * a * np.asarray(portee_m, float))
    return 3.6 * v

def portee_necessaire(kmh, adherence=9.0, reaction_s=0.2):
    v = np.asarray(kmh, float) / 3.6
    return v ** 2 / (2 * adherence) + v * reaction_s

if __name__ == "__main__":
    print("Avec 9 m/s2 de freinage et 0,2 s de temps de reaction :\n")
    print("  %-12s %s" % ("portee vue", "vitesse tenable"))
    for d in (10, 23, 40, 60, 100, 150, 200):
        print("  %7.0f m    %6.0f km/h%s" % (d, vitesse_tenable(d),
              "   <- leur plan s'arrete la" if d == 23 else ""))
    print()
    print("  %-14s %s" % ("vitesse visee", "portee necessaire"))
    for v in (50, 65, 80, 100, 120, 167):
        print("  %8.0f km/h   %6.0f m%s" % (v, portee_necessaire(v),
              "   <- la pointe de l'humain sur leur tour" if v == 167 else ""))
    print()
    print("  Sensibilite a l'adherence, qui reste a mesurer sur l'Abarth :")
    for a in (7, 9, 11):
        print("    %4.1f m/s2 : a 23 m de portee, %3.0f km/h"
              % (a, vitesse_tenable(23, a)))
