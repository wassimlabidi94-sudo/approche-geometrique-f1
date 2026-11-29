# -*- coding: utf-8 -*-
# Le pilote scripte : ce n'est PAS l'IA.
# C'est un bot a qui on a ecrit la recette, il sert a deux choses :
#  - verifier que le simulateur est pilotable
#  - donner un temps de reference que l'IA devra battre

import numpy as np


class PiloteScripte:

    def __init__(self, voiture,
                 regard=400,          # jusqu'ou il anticipe, en metres
                 part_freinage=0.55,  # il ne compte que sur une partie des freins
                 marge=0.92,          # et il vise 92 % de la vitesse limite
                 gain_ecart=0.35,
                 gain_angle=2.5,
                 v_max=75.0):         # m/s
        self.v = voiture
        self.c = voiture.circuit
        self.regard = regard
        self.part_freinage = part_freinage
        self.marge = marge
        self.gain_ecart = gain_ecart
        self.gain_angle = gain_angle
        self.v_max = v_max

    def vitesse_visee(self):
        """la plus basse des vitesses compatibles avec les virages a venir"""
        cible = self.v_max
        frein_sur = self.part_freinage * self.v.a_frein_max
        for d in range(0, self.regard, 5):
            k = abs(self.c.courbure(self.v.s, d))
            v_la_bas = self.marge * np.sqrt(self.v.a_lat_max / max(k, 1e-4))
            cible = min(cible, np.sqrt(v_la_bas**2 + 2 * frein_sur * d))
        return cible

    def decider(self):
        """renvoie (volant, accelerateur, frein)"""
        cible = self.vitesse_visee()
        if self.v.v > cible:
            acc, frein = 0.0, 1.0
        else:
            acc, frein = min((cible - self.v.v) / 3.0, 1.0), 0.0
        volant = -(self.gain_ecart * self.v.ecart + self.gain_angle * self.v.angle)
        return float(np.clip(volant, -1, 1)), acc, frein


if __name__ == "__main__":
    from circuit import Circuit
    from voiture import Voiture
    c = Circuit("monza"); v = Voiture(c); p = PiloteScripte(v)
    v.reinitialiser(s=0, vitesse=20)
    while v.distance < c.longueur and not v.sortie:
        v.avancer(*p.decider())
    print("monza : %s en %d:%05.2f" % (
        "SORTIE" if v.sortie else "tour complet", int(v.temps//60), v.temps % 60))
