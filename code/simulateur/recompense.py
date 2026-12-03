# -*- coding: utf-8 -*-
# La classe Recompense : la note qu'on donne a l'agent a chaque instant.
# C'est la SEULE chose qui lui dit ce qu'on attend. Tout ce qu'on ne met pas
# ici, elle ne le cherchera pas.

import numpy as np

import reglages as R


class Recompense:

    def __init__(self,
                 bonus_avance=R.BONUS_AVANCE,
                 malus_sortie=R.MALUS_SORTIE,
                 malus_volant=R.MALUS_VOLANT,
                 malus_lenteur=R.MALUS_LENTEUR,
                 bonus_tour=R.BONUS_TOUR,
                 malus_ecart=R.MALUS_ECART):
        self.bonus_avance = bonus_avance
        self.malus_sortie = malus_sortie
        self.malus_volant = malus_volant
        self.malus_lenteur = malus_lenteur
        self.bonus_tour = bonus_tour
        self.malus_ecart = malus_ecart
        self.reinitialiser()

    def reinitialiser(self):
        self.volant_precedent = 0.0
        self.total = 0.0
        self.tours = 0          # combien de tours boucles dans cet essai

    def calculer(self, voiture, s_avant, volant, dt=R.DUREE_UN_PAS_PHYSIQUE):
        """
        renvoie (note, fini)
        note  : la recompense de ce pas de temps
        fini  : True si l'essai doit s'arreter
        """
        note = 0.0

        # --- 1. avancer le long de l'axe, c'est ce qu'on veut ---
        avance = voiture.s - s_avant
        # le circuit est une boucle : le compteur repasse de 5788 a 0.
        # Il faut corriger dans LES DEUX SENS, sinon reculer a travers la
        # ligne de depart rapporterait un tour entier de points.
        demi = voiture.circuit.longueur / 2
        if avance < -demi:
            avance += voiture.circuit.longueur      # elle a franchi la ligne
        elif avance > demi:
            avance -= voiture.circuit.longueur      # elle a recule a travers
        note += self.bonus_avance * avance

        # a-t-elle franchi la ligne ? (la distance depasse un tour de plus)
        tours_faits = int(voiture.distance // voiture.circuit.longueur)
        if tours_faits > self.tours:
            note += self.bonus_tour * (tours_faits - self.tours)
            self.tours = tours_faits

        # --- 2. sortir de la piste, c'est eliminatoire ---
        fini = False
        if voiture.sortie:
            note -= self.malus_sortie
            fini = True

        # --- 3. les coups de volant : on veut une conduite propre ---
        secousse = abs(volant - self.volant_precedent)
        note -= self.malus_volant * secousse
        self.volant_precedent = volant

        # --- 4. le temps coute un peu : rester immobile ne paie pas ---
        note -= self.malus_lenteur

        # --- 5. rester pres du milieu de la piste ---
        # Sans chrono a defendre, il n'y a plus de raison de couper les
        # virages : au milieu, la marge est maximale des deux cotes. On
        # compte l'ecart en PART de la place disponible, sinon une piste
        # large serait penalisee comme une piste etroite.
        if self.malus_ecart:
            bord = (voiture.circuit.largeur(voiture.s) / 2
                    - voiture.demi_largeur)
            part = abs(voiture.ecart) / max(bord, 0.1)
            note -= self.malus_ecart * part * dt

        self.total += note
        return note, fini


# --- test : combien marque notre pilote scripte ---
if __name__ == "__main__":
    from circuit import Circuit
    from voiture import Voiture

    c = Circuit("monza")
    v = Voiture(c)
    r = Recompense()
    v.reinitialiser(s=0, vitesse=20)

    while v.distance < c.longueur and not v.sortie:
        v_cible = 75.0
        fs = 0.55 * v.a_frein_max
        for d in range(0, 400, 5):
            k = abs(c.courbure(v.s, d))
            vl = 0.92 * np.sqrt(v.a_lat_max / max(k, 1e-4))
            v_cible = min(v_cible, np.sqrt(vl**2 + 2 * fs * d))
        acc, fr = (0.0, 1.0) if v.v > v_cible else (min((v_cible - v.v) / 3.0, 1.0), 0.0)
        volant = -(0.35 * v.ecart + 2.5 * v.angle)

        s_avant = v.s
        v.avancer(volant, acc, fr)
        note, fini = r.calculer(v, s_avant, np.clip(volant, -1, 1))
        if fini:
            break

    print("tour du pilote scripte sur monza")
    print("  temps      : %.1f s" % v.temps)
    print("  distance   : %.0f m" % v.distance)
    print("  recompense : %.0f" % r.total)
    print()
    print("  pour comparer : une voiture qui reste a l'arret marque environ")
    print("  %.0f apres le meme temps (elle n'avance pas et le temps coute)" % (
        -r.malus_lenteur * v.temps / 0.02))
