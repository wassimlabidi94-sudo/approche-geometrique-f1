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
        # Ce qu'il renvoie : le volant, et UNE SEULE pedale.
        #
        # Avant il y en avait deux, gaz et frein, chacune entre 0 et 1, donc
        # rien ne l'empechait d'appuyer sur les deux en meme temps. C'est
        # exactement ce qu'il a fait : mesure le 12/12 sur l'agent de 2
        # millions de pas, frein a 1.00 en permanence et gaz a 0.25. Il
        # roulait a 1,9 km/h. Une sortie saturee a 1.00 ne produit presque
        # plus de gradient, donc il ne pouvait plus en sortir.
        #
        # Avec une seule commande entre -1 et +1, le probleme disparait par
        # construction : positif on accelere, negatif on freine, jamais les
        # deux. C'est aussi ce que fait un pied dans une vraie voiture.
        self.action_space = spaces.Box(-1.0, 1.0, (2,), dtype=np.float32)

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
            # Vitesse de depart ramenee de 10-40 m/s a 5-15 m/s (18 a
            # 54 km/h) le 12/12. A 40 m/s, lache au hasard dans une epingle
            # sans voir plus loin que ses capteurs, aucune action ne le
            # sauve : une bonne part des essais etaient perdus d'avance et
            # lui apprenaient qu'il faut freiner tout de suite. En partant
            # lentement, aller vite redevient un choix qu'il fait.
            vit = float(self.np_random.uniform(5, 15))
        else:
            s, ecart, angle, vit = 0.0, 0.0, 0.0, 10.0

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
        # une seule pedale : positif = gaz, negatif = frein
        pedale = float(action[1])
        gaz = max(pedale, 0.0)
        frein = max(-pedale, 0.0)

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
