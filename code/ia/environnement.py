# -*- coding: utf-8 -*-
# La prise Gymnasium : emballe notre simulateur au format standard,
# pour pouvoir y brancher n'importe quel algorithme d'apprentissage.
#
# Gymnasium demande deux choses :
#   reset()       -> nouvel essai, renvoie les 13 nombres
#   step(action)  -> applique volant/gaz/frein, renvoie 13 nombres + note + fini

import os
import sys
import numpy as np
import gymnasium as gym
from gymnasium import spaces

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "simulateur"))
import reglages as R
from circuit import Circuit
from voiture import Voiture
from etat import Etat
from recompense import Recompense


class Piste(gym.Env):

    def __init__(self, circuits=R.CIRCUITS_ENTRAINEMENT,
                 duree_max=R.DUREE_MAX_ESSAI, dt=R.DUREE_UN_PAS_PHYSIQUE,
                 depart_aleatoire=R.DEPART_ALEATOIRE):
        super().__init__()
        # on charge les circuits une fois pour toutes (c'est le plus long)
        self.circuits = [Circuit(nom) for nom in circuits]
        self.duree_max = duree_max
        self.dt = dt
        self.depart_aleatoire = depart_aleatoire
        # l'agent decide moins souvent que la physique n'est calculee :
        # il garde la meme commande pendant plusieurs pas de simulation
        self.repetitions = max(1, int(round(
            1.0 / (R.DECISIONS_PAR_SECONDE * dt))))

        self.etat = Etat(self.circuits[0])
        self.recompense = Recompense()

        # ce que l'agent recoit : 13 nombres entre -1 et 1 (voir etat.py)
        self.observation_space = spaces.Box(-1.0, 1.0, (self.etat.taille(),),
                                            dtype=np.float32)
        # ce qu'il renvoie : volant, accelerateur, frein
        self.action_space = spaces.Box(-1.0, 1.0, (3,), dtype=np.float32)

        self.reset()

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        # on tire un circuit au hasard parmi ceux fournis
        self.circuit = self.circuits[self.np_random.integers(len(self.circuits))]
        self.etat = Etat(self.circuit)
        self.voiture = Voiture(self.circuit)
        self.recompense.reinitialiser()

        if self.depart_aleatoire:
            # partir n'importe ou, un peu de travers : l'agent apprend a se
            # rattraper au lieu de connaitre un seul debut de circuit
            s = float(self.np_random.uniform(0, self.circuit.longueur))
            ecart = float(self.np_random.uniform(-1.0, 1.0))
            angle = float(self.np_random.uniform(-0.15, 0.15))
            vit = float(self.np_random.uniform(10, 40))
        else:
            s, ecart, angle, vit = 0.0, 0.0, 0.0, 20.0

        self.voiture.reinitialiser(s=s, ecart=ecart, angle=angle, vitesse=vit)
        # SB3 relance un essai tout de suite apres la fin du precedent, donc on
        # met la trace de cote avant de l'effacer, sinon le film serait vide
        self.derniere_trace = getattr(self, "trace", [])
        self.derniere_sortie = getattr(self, "_sortie_finale", False)
        self.trace = []
        return self._observer(), {}

    def _observer(self):
        v = self.voiture
        return self.etat.calculer(v.s, v.ecart, v.angle, v.vitesse_kmh(), v.rotation)

    def step(self, action):
        volant = float(action[0])
        # l'agent sort des valeurs entre -1 et 1 ; gaz et frein vont de 0 a 1
        gaz = (float(action[1]) + 1.0) / 2.0
        frein = (float(action[2]) + 1.0) / 2.0

        note = 0.0
        sorti = False
        for _ in range(self.repetitions):
            s_avant = self.voiture.s
            self.voiture.avancer(volant, gaz, frein, self.dt)
            n, sorti = self.recompense.calculer(self.voiture, s_avant, volant,
                                                self.dt)
            note += n
            self.trace.append((self.voiture.s, self.voiture.ecart))
            if sorti or self.voiture.temps >= self.duree_max:
                break
        self._sortie_finale = self.voiture.sortie

        # l'essai s'arrete : soit elle est sortie, soit le temps est ecoule
        fini = sorti
        trop_long = self.voiture.temps >= self.duree_max

        info = {"distance": self.voiture.distance,
                "temps": self.voiture.temps,
                "sortie": self.voiture.sortie,
                "circuit": self.circuit.nom,
                "longueur": self.circuit.longueur}

        return self._observer(), float(note), bool(fini), bool(trop_long), info


# --- test : on verifie que la prise fonctionne, avec des actions au hasard ---
if __name__ == "__main__":
    env = Piste(circuits=("monza",))
    print("observation :", env.observation_space.shape, "| action :",
          env.action_space.shape)
    obs, _ = env.reset()
    print("premiere observation :", np.round(obs, 3))

    total, pas = 0.0, 0
    while True:
        obs, note, fini, trop_long, info = env.step(env.action_space.sample())
        total += note
        pas += 1
        if fini or trop_long:
            break
    print("\nessai au hasard : %d pas, %.0f m parcourus, note %.0f, %s"
          % (pas, info["distance"], total,
             "sortie de piste" if info["sortie"] else "temps ecoule"))
