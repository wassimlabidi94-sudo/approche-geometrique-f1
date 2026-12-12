# -*- coding: utf-8 -*-
# Le pont entre Assetto Corsa et notre agent.
#
# Notre agent attend les 13 nombres decrits dans etat.py. Le jeu, lui,
# envoie sa telemetrie brute. Ce fichier fait la traduction, dans les
# deux sens :
#
#   jeu  ->  nos 13 nombres   (classe Pont, methode lire)
#   agent -> commandes du jeu (classe Pont, methode commander)
#
# Rien n'est appris ici, c'est purement de la plomberie.
#
# A FAIRE quand on aura le jeu sous la main : les 11 distances sont pour
# l'instant calculees par notre capteurs.py a partir de notre fichier de
# circuit. Le gym en calcule deja les memes (state["sensors"], avec
# enable_sensors: True dans config.yml) ; on a verifie que les deux
# repondent pareil a 1 m pres sur Monza. Prendre celles du jeu serait
# plus propre : le pont n'aurait alors plus besoin de notre fichier.

import os
import sys
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "..", "simulateur"))

import reglages as R
from circuit import Circuit
from etat import Etat


# =====================================================================
#  REGLAGES DU PONT
# =====================================================================

# Le circuit sur lequel on roule. Doit etre le MEME que celui charge
# dans Assetto Corsa, sinon la geometrie ne correspondra a rien.
CIRCUIT_ASSETTO = "indianapolis_sp"

# L'agent a utiliser.
AGENT = os.path.join(ICI, "..", "..", "agents",
                     "025_LE_MEILLEUR_1m16_monza20.zip")

# Notre agent sort un volant entre -1 et 1, qui vaut BRAQUAGE_MAX radians
# dans notre simulateur. Assetto attend aussi -1 a 1, mais sa butee
# correspond a un angle different selon la voiture.
#   1.0 -> on envoie le volant tel quel
#   0.6 -> on l'adoucit (utile si la voiture zigzague)
ECHELLE_VOLANT = 1.0

# Combien de fois par seconde on interroge le jeu. Le serveur du jeu
# tourne a 25 Hz (ego_sampling_freq dans config.yml) ; notre agent
# decide a 10 Hz, donc on garde la meme commande pendant 2 ou 3 lectures.
HZ_JEU = 25


class Pont:
    """traduit la telemetrie d'Assetto en nos 13 nombres, et inversement"""

    def __init__(self, nom_circuit=CIRCUIT_ASSETTO):
        self.circuit = Circuit(nom_circuit)
        self.etat = Etat(self.circuit)
        # il faut deux lectures pour connaitre une vitesse de rotation
        self.yaw_avant = None
        self.t_avant = None
        self.v_avant = None
        self.rotation = 0.0
        self.acc_long = 0.0

    # ---------------------------------------------------------------
    def _ou_suis_je(self, tel):
        """position le long de l'axe (s) et ecart lateral, en metres.

        Le jeu donne la position en coordonnees monde (x, y) et la
        position le long du tour entre 0 et 1. On se sert de la seconde
        pour savoir OU on est, et de la premiere pour savoir de combien
        on est decale par rapport a l'axe.
        """
        # s : la part du tour deja faite, ramenee en metres
        part = float(tel.get("NormalizedSplinePosition", 0.0)) % 1.0
        s = part * self.circuit.longueur

        # ecart : distance signee entre la voiture et l'axe du circuit
        x = float(tel["world_position_x"])
        y = float(tel["world_position_y"])
        ax, ay = self.circuit.point(s)
        cap = self.circuit.direction(s)
        # la normale a la piste : on projette (voiture - axe) dessus
        nx, ny = -np.sin(cap), np.cos(cap)
        ecart = (x - ax) * nx + (y - ay) * ny
        return s, float(ecart), cap

    # ---------------------------------------------------------------
    def lire(self, tel):
        """telemetrie du jeu -> les 13 nombres de l'agent"""
        s, ecart, cap = self._ou_suis_je(tel)

        yaw = float(tel["yaw"])
        # le champ "speed" du gym est en m/s (ac_env.py le multiplie par
        # 3.6 pour l'afficher), alors que notre etat.py attend des km/h
        vitesse_kmh = float(tel["speed"]) * 3.6
        t = float(tel.get("currentTime", 0.0))

        # angle de la voiture PAR RAPPORT a la piste, pas dans le monde
        angle = np.arctan2(np.sin(yaw - cap), np.cos(yaw - cap))

        # vitesse de rotation et acceleration : par difference entre
        # deux lectures, le jeu ne les donne pas directement
        if self.yaw_avant is not None and t > self.t_avant:
            dt = t - self.t_avant
            d = np.arctan2(np.sin(yaw - self.yaw_avant),
                           np.cos(yaw - self.yaw_avant))
            self.rotation = d / dt
            self.acc_long = (vitesse_kmh - self.v_avant) / 3.6 / dt
        self.yaw_avant, self.t_avant, self.v_avant = yaw, t, vitesse_kmh

        obs = self.etat.calculer(s, ecart, angle, vitesse_kmh, self.rotation)
        infos = {"s": s, "ecart": ecart, "angle": angle,
                 "vitesse_kmh": vitesse_kmh, "rotation": self.rotation,
                 "acc_long": self.acc_long,
                 "acc_lat": (vitesse_kmh / 3.6) * self.rotation}
        return obs, infos

    # ---------------------------------------------------------------
    def commander(self, action):
        """action de l'agent -> (volant, gaz, frein) pour le jeu.

        Depuis le 12/12 l'agent n'a plus que DEUX sorties : le volant, et
        une seule pedale entre -1 et +1 (positif on accelere, negatif on
        freine). Il ne peut donc plus appuyer sur les deux a la fois.

        ATTENTION a l'echelle. Assetto attend gaz et frein chacun entre -1
        et 1, avec -1 pour "rien du tout" (c'est la valeur par defaut dans
        leur DriverControls). Il faut donc etaler notre 0..1 sur -1..1,
        sinon la voiture roulerait a mi-gaz en permanence, frein compris.
        """
        volant = float(np.clip(action[0] * ECHELLE_VOLANT, -1.0, 1.0))
        pedale = float(np.clip(action[1], -1.0, 1.0))
        gaz = 2.0 * max(pedale, 0.0) - 1.0
        frein = 2.0 * max(-pedale, 0.0) - 1.0
        return volant, gaz, frein


# --- verification hors jeu : on nourrit le pont avec de fausses donnees ---
if __name__ == "__main__":
    print("Circuit charge :", CIRCUIT_ASSETTO)
    p = Pont()
    print("  longueur %.0f m, rayon mini %.0f m"
          % (p.circuit.longueur, p.circuit.rayon_mini()))

    # une voiture au quart du tour, 1 m a droite de l'axe, a 200 km/h
    # (le jeu envoie des m/s : 55,6 m/s = 200 km/h)
    faux = {"NormalizedSplinePosition": 0.25,
            "world_position_x": 0.0, "world_position_y": 0.0,
            "yaw": 0.0, "speed": 55.6, "currentTime": 0.0}
    ax, ay = p.circuit.point(0.25 * p.circuit.longueur)
    cap = p.circuit.direction(0.25 * p.circuit.longueur)
    faux["world_position_x"] = ax - np.sin(cap) * 1.0
    faux["world_position_y"] = ay + np.cos(cap) * 1.0
    faux["yaw"] = cap

    obs, infos = p.lire(faux)
    print("\n  s = %.0f m   ecart = %.2f m   angle = %.3f rad"
          % (infos["s"], infos["ecart"], infos["angle"]))
    print("  (on attendait s ~ %.0f m et ecart ~ 1.00 m)"
          % (0.25 * p.circuit.longueur))
    print("\n  les %d nombres donnes a l'agent :" % len(obs))
    print(" ", np.round(obs, 3))
