# -*- coding: utf-8 -*-
# Entraine l'agent, avec un suivi en direct dans le terminal.
#
# Lancer :   python entrainer.py
# Arreter :  Ctrl+C  (l'agent est sauvegarde quand meme)

import os
import sys
import time
import numpy as np

# on ajoute le dossier simulateur au chemin de recherche de Python
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "simulateur"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "visuels"))

from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback

from environnement import Piste
import reglages as R
import essais   

# tous les reglages sont dans code/simulateur/reglages.py
CIRCUITS = R.CIRCUITS_ENTRAINEMENT
PAS_TOTAL = R.NOMBRE_DECISIONS_ENTRAINEMENT
AFFICHER_TOUS = R.AFFICHER_TOUS_LES

ICI = os.path.dirname(os.path.abspath(__file__))


class SuiviTerminal(BaseCallback):
    """affiche ce qui se passe pendant l'entrainement"""

    def __init__(self, tous=20, total_prevu=1, fichier=None):
        super().__init__()
        self.tous = tous
        self.total_prevu = total_prevu
        # on garde une copie du tableau dans un fichier texte
        self.fichier = open(fichier, "w", encoding="utf-8") if fichier else None
        self.essais = 0
        self.notes = []          # note de chaque essai
        self.distances = []
        self.sur_piste = []      # 1 si l'essai s'est fini sans sortie
        # on garde aussi le detail par circuit : avec plusieurs circuits
        # melanges, la moyenne globale ne dit pas lequel progresse
        self.par_circuit = {}
        self.meilleur_tour = None
        self.tours_complets = 0
        self.note_courante = 0.0
        self.depart = time.time()
        self.entete_faite = False

    def dire(self, ligne):
        """affiche et enregistre en meme temps"""
        print(ligne)
        if self.fichier:
            self.fichier.write(ligne + "\n")
            self.fichier.flush()   # ecrit tout de suite, pour pouvoir suivre

    def _entete(self):
        print()
        self.dire("    %    essais     pas    note moy   distance   sur piste   "
                  "tours   meilleur tour")
        self.dire("  " + "-" * 82)
        self.entete_faite = True

    def _on_step(self):
        self.note_courante += float(self.locals["rewards"][0])
        fini = self.locals["dones"][0]
        info = self.locals["infos"][0]
        tronque = info.get("TimeLimit.truncated", False)

        if fini or tronque or info.get("sortie", False):
            self.essais += 1
            self.notes.append(self.note_courante)
            self.distances.append(info.get("distance", 0.0))
            sortie = info.get("sortie", False)
            self.sur_piste.append(0 if sortie else 1)

            nom = info.get("circuit", "?")
            self.par_circuit.setdefault(nom, []).append(
                (0 if sortie else 1, info.get("distance", 0.0)))

            # un tour complet ?
            if info.get("distance", 0) >= info.get("longueur", 1e9):
                self.tours_complets += 1
                t = info.get("temps", 0.0)
                if self.meilleur_tour is None or t < self.meilleur_tour:
                    self.meilleur_tour = t

            self.note_courante = 0.0

            if self.essais % self.tous == 0:
                if not self.entete_faite:
                    self._entete()
                n = np.mean(self.notes[-50:])
                d = np.mean(self.distances[-50:])
                p = 100 * np.mean(self.sur_piste[-50:])
                mt = ("%d:%05.2f" % (int(self.meilleur_tour // 60),
                                     self.meilleur_tour % 60)
                      if self.meilleur_tour else "   -")
                pc = 100.0 * self.num_timesteps / max(self.total_prevu, 1)

                # le detail par circuit, sur les 25 derniers essais de chacun
                bouts = []
                for nom in sorted(self.par_circuit):
                    derniers = self.par_circuit[nom][-25:]
                    pp = 100 * np.mean([x[0] for x in derniers])
                    dd = np.mean([x[1] for x in derniers])
                    bouts.append("%s %3.0f%% %5.0fm" % (nom[:6], pp, dd))
                detail = ("  | " + " | ".join(bouts)) if len(bouts) > 1 else ""

                self.dire("  %3.0f%%  %6d  %7d   %9.1f   %6.0f m      %4.0f%%   "
                          "%5d   %s%s"
                          % (pc, self.essais, self.num_timesteps, n, d, p,
                             self.tours_complets, mt, detail))
        return True


class Film(BaseCallback):
    """garde le chemin d'un essai sur N, pour faire le film de l'entrainement"""

    def __init__(self, un_sur=15, maxi=70):
        super().__init__()
        self.un_sur = un_sur
        self.maxi = maxi
        self.essais = 0
        self.traces = []      # (numero, pas, trace, sortie, circuit)

    def _on_step(self):
        info = self.locals["infos"][0]
        if self.locals["dones"][0] or info.get("sortie"):
            self.essais += 1
            if self.essais % self.un_sur == 0 and len(self.traces) < self.maxi:
                env = self.training_env.envs[0].unwrapped
                t = getattr(env, "derniere_trace", [])
                if len(t) > 5:
                    # on note SUR QUEL CIRCUIT l'essai a eu lieu : une trace
                    # est en (s, ecart), ces coordonnees n'ont de sens que
                    # sur son circuit. Sans ca, avec plusieurs circuits, le
                    # film dessinerait les tours de Monza sur Indianapolis.
                    self.traces.append((self.essais, self.num_timesteps, list(t),
                                        getattr(env, "derniere_sortie", False),
                                        info.get("circuit", "?")))
        return True


class Meilleur(BaseCallback):
    """sauvegarde l'agent chaque fois qu'il bat son record de fiabilite.

    L'entrainement garde l'agent FINAL, qui n'est pas le meilleur : a
    l'essai 012 le final etait a 0 % sur piste alors qu'un agent a 100 %
    etait passe en cours de route. Celui-la ne le laisse plus filer.
    """

    def __init__(self, dossier, fenetre=30):
        super().__init__()
        self.chemin = os.path.join(dossier, "meilleur")
        self.fenetre = fenetre
        self.resultats = []      # 1 = essai fini sans sortie, 0 = sortie
        self.record = -1.0
        self.quand = None        # (pas, fiabilite) du record

    def _on_step(self):
        info = self.locals["infos"][0]
        if self.locals["dones"][0] or info.get("sortie", False):
            self.resultats.append(0 if info.get("sortie", False) else 1)

            # on ne juge qu'avec assez d'essais, sinon on sauvegarde un
            # coup de chance (3 essais reussis d'affilee, ca arrive)
            if len(self.resultats) >= self.fenetre:
                fiab = 100.0 * np.mean(self.resultats[-self.fenetre:])
                if fiab > self.record:
                    self.record = fiab
                    self.quand = (self.num_timesteps, fiab)
                    self.model.save(self.chemin)
        return True


class Photos(BaseCallback):
    """sauvegarde l'agent a intervalles reguliers, pour le gif de progression"""

    # 40 jalons et non 8 : ils servent au gif de progression, mais aussi
    # de points de reprise. Avec 8, une coupure fait perdre jusqu'a
    # 250 000 pas ; avec 40, 50 000.
    def __init__(self, dossier, total, combien=40):
        super().__init__()
        self.dossier = os.path.join(dossier, "etapes")
        os.makedirs(self.dossier, exist_ok=True)
        self.jalons = [int(total * (i + 1) / combien) for i in range(combien)]
        self.fait = set()

    def _on_step(self):
        for j in self.jalons:
            if j not in self.fait and self.num_timesteps >= j:
                self.fait.add(j)
                self.model.save(os.path.join(self.dossier, "agent_%08d" % j))
        return True


def oublier_estimateur(agent):
    """remet a zero la partie qui predit les points, en gardant le pilote.

    Un agent PPO contient deux reseaux : celui qui choisit les commandes
    (le pilote) et celui qui annonce combien de points la situation va
    rapporter (l'estimateur). Quand on divise le bareme par 100, le
    pilote reste valable mais l'estimateur se trompe d'un facteur 100 :
    il annonce 700 la ou la verite vaut 7. Comme c'est lui qui sert a
    juger les actions, il demolirait le bon pilote en quelques lots.
    On le reinitialise donc : il reapprend la bonne echelle tout seul.
    """
    import torch

    def remettre_a_zero(bloc):
        for couche in bloc.modules():
            if isinstance(couche, torch.nn.Linear):
                torch.nn.init.orthogonal_(couche.weight, gain=1.0)
                torch.nn.init.zeros_(couche.bias)

    remettre_a_zero(agent.policy.mlp_extractor.value_net)
    remettre_a_zero(agent.policy.value_net)

    # l'optimiseur garde une memoire des anciens gradients, calibree sur
    # l'ancienne echelle : on le refait a neuf lui aussi
    agent.policy.optimizer = agent.policy.optimizer_class(
        agent.policy.parameters(), lr=R.VITESSE_APPRENTISSAGE,
        **agent.policy.optimizer_kwargs)


if __name__ == "__main__":
    numero, DOSSIER, CHANGEMENTS = essais.nouveau_dossier(CIRCUITS[0])
    env = Piste(circuits=CIRCUITS)

    print("Entrainement de l'agent  -  essai n %03d" % numero)
    print("  circuits  : %s" % ", ".join(CIRCUITS))
    print("  entrees   : %d nombres" % env.observation_space.shape[0])
    print("  sorties   : volant, accelerateur, frein")
    print("  duree max : %.0f s par essai" % env.duree_max)
    print("  objectif  : %s pas" % f"{PAS_TOTAL:,}".replace(",", " "))
    print("  horizon   : %.3f, soit environ %.0f s de vision"
          % (R.GAMMA, 1 / (1 - R.GAMMA) / R.DECISIONS_PAR_SECONDE))
    if CHANGEMENTS:
        print()
        print("  change depuis l'essai %03d :" % (numero - 1))
        for nom, avant, apres in CHANGEMENTS:
            print("    %-24s %s  ->  %s" % (nom, avant, apres))
    print()
    print("  rappel : le pilote scripte fait 2:41.34 a Monza. C'est la reference.")
    print("  Ctrl+C pour arreter, l'agent sera sauvegarde.")

    repart = getattr(R, "REPRENDRE_DE", None)
    if repart:
        # deux formes acceptees : un dossier d'essai (on prend son agent
        # final), ou le chemin direct d'un instantane .zip
        if repart.endswith(".zip"):
            depuis = os.path.join(ICI, "..", "..", "resultats", repart)
        else:
            depuis = os.path.join(ICI, "..", "..", "resultats", repart,
                                  "agent.zip")
        if not os.path.exists(depuis):
            print("\n  ERREUR : agent introuvable -> %s" % depuis)
            sys.exit(1)
        agent = PPO.load(depuis, env=env)
        # ATTENTION : PPO.load reprend la vitesse d'apprentissage enregistree
        # dans le fichier. Il faut l'ecraser, sinon le reglage ne sert a rien.
        agent.learning_rate = R.VITESSE_APPRENTISSAGE
        agent.lr_schedule = lambda _: R.VITESSE_APPRENTISSAGE
        print("  reprise  : %s" % repart)

        if getattr(R, "OUBLIER_ANCIENNES_NOTES", False):
            oublier_estimateur(agent)
            print("  estimateur remis a zero (changement d'echelle du bareme)")
    else:
        agent = PPO("MlpPolicy", env, verbose=0,
                    n_steps=2048, batch_size=64,
                    learning_rate=R.VITESSE_APPRENTISSAGE,
                    gamma=R.GAMMA,
                    # ent_coef pousse l'agent a continuer d'essayer des
                    # choses au lieu de se figer sur une seule facon de
                    # faire. Il est a 0 par defaut, et c'est comme ca qu'on
                    # s'est retrouve avec un agent qui freinait a fond sans
                    # jamais ressayer autre chose.
                    ent_coef=R.EXPLORATION)
    print("  vitesse  : %g" % R.VITESSE_APPRENTISSAGE)
    suivi = SuiviTerminal(tous=AFFICHER_TOUS, total_prevu=PAS_TOTAL,
                          fichier=os.path.join(DOSSIER, "entrainement.txt"))

    photos = Photos(DOSSIER, PAS_TOTAL)
    film = Film()
    rappels = [suivi, photos, film]

    meilleur = None
    if getattr(R, "GARDER_LE_MEILLEUR", False):
        meilleur = Meilleur(DOSSIER, fenetre=getattr(R, "ESSAIS_POUR_JUGER", 30))
        rappels.append(meilleur)

    try:
        agent.learn(total_timesteps=PAS_TOTAL, callback=rappels)
    except KeyboardInterrupt:
        print("\n  interrompu.")

    if suivi.fichier:
        suivi.fichier.close()
    agent.save(os.path.join(DOSSIER, "agent"))
    print("\n  tout est range dans resultats/%s/essai_%03d/"
          % (CIRCUITS[0], numero))
    if meilleur is not None and meilleur.quand:
        pas, fiab = meilleur.quand
        print("  meilleur agent : %.0f%% sur piste au pas %d  ->  meilleur.zip"
              % (fiab, pas))
    print("  %d essais, %d tours complets, meilleur %s"
          % (suivi.essais, suivi.tours_complets,
             ("%d:%05.2f" % (int(suivi.meilleur_tour // 60),
                             suivi.meilleur_tour % 60))
             if suivi.meilleur_tour else "aucun"))

    # on garde l'historique pour tracer la courbe d'apprentissage
    np.savez(os.path.join(DOSSIER, "historique.npz"),
             notes=np.array(suivi.notes),
             distances=np.array(suivi.distances),
             sur_piste=np.array(suivi.sur_piste))

    # une fiche lisible, a completer a la main avec ce qu'on a change
    with open(os.path.join(DOSSIER, "resume.md"), "w", encoding="utf-8") as f:
        f.write("# Essai %03d\n\n" % numero)
        f.write("- circuits : %s\n" % ", ".join(CIRCUITS))
        f.write("- pas d'entrainement : %d\n" % PAS_TOTAL)
        f.write("- essais : %d\n" % suivi.essais)
        f.write("- tours complets : %d\n" % suivi.tours_complets)
        f.write("- meilleur tour : %s\n" % (
            ("%d:%05.2f" % (int(suivi.meilleur_tour // 60), suivi.meilleur_tour % 60))
            if suivi.meilleur_tour else "aucun"))
        if suivi.notes:
            f.write("- note moyenne des 50 derniers essais : %.1f\n"
                    % np.mean(suivi.notes[-50:]))
            f.write("- sur piste sur les 50 derniers : %.0f %%\n"
                    % (100 * np.mean(suivi.sur_piste[-50:])))
        f.write("\n## Change depuis l'essai precedent\n\n")
        if CHANGEMENTS:
            f.write("| reglage | avant | apres |\n|---|---|---|\n")
            for nom, avant, apres in CHANGEMENTS:
                f.write("| %s | %s | %s |\n" % (nom, avant, apres))
        else:
            f.write("Rien (memes reglages que l'essai precedent).\n")
        f.write("\n## Ce qu'on en conclut\n\n(a remplir)\n")
    print("  reglages, agent, historique et resume.md dedans")

    # figures automatiques : courbe d'apprentissage, trajectoire, gif
    try:
        from bilan import faire_bilan
        faire_bilan(DOSSIER, agent, CIRCUITS[0], film.traces)
    except Exception as err:
        print("  (les figures ont echoue : %s)" % err)
