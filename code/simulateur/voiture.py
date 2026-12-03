# -*- coding: utf-8 -*-
# La classe Voiture : le simulateur leger.
# On ne simule pas les pneus ni les suspensions, juste ce qui compte :
# la voiture ne peut pas depasser une certaine acceleration, et elle doit
# partager cette capacite entre tourner et freiner (l'ellipse d'adherence).

import numpy as np

import reglages as R


class Voiture:

    def __init__(self, circuit,
                 a_lat_max=R.ADHERENCE_LATERALE,
                 a_acc_max=R.ACCELERATION_MAX,
                 a_frein_max=R.FREINAGE_MAX,
                 empattement=R.EMPATTEMENT,
                 braquage_max=R.BRAQUAGE_MAX,
                 largeur=R.LARGEUR_VOITURE):
        self.circuit = circuit
        self.a_lat_max = a_lat_max
        self.a_acc_max = a_acc_max
        self.a_frein_max = a_frein_max
        self.empattement = empattement
        self.braquage_max = braquage_max
        self.demi_largeur = largeur / 2
        self.reinitialiser()

    def reinitialiser(self, s=0.0, ecart=0.0, angle=0.0, vitesse=10.0):
        self.s = s              # ou on est le long de l'axe (m)
        self.ecart = ecart      # decalage par rapport a l'axe (m)
        self.angle = angle      # angle entre le nez et l'axe (rad)
        self.v = vitesse        # vitesse (m/s)
        self.rotation = 0.0     # vitesse de rotation (rad/s)
        self.sortie = False     # est-ce qu'on est sorti de la piste
        self.temps = 0.0
        self.distance = 0.0     # distance parcourue depuis le depart

    def avancer(self, volant, accelerateur, frein, dt=R.DUREE_UN_PAS_PHYSIQUE):
        """
        volant       : entre -1 (gauche) et +1 (droite)
        accelerateur : entre 0 et 1
        frein        : entre 0 et 1
        dt           : pas de temps, 0.02 s = 50 fois par seconde
        """
        volant = float(np.clip(volant, -1, 1))
        accelerateur = float(np.clip(accelerateur, 0, 1))
        frein = float(np.clip(frein, 0, 1))

        # --- 1. combien la voiture tourne ---
        braquage = volant * self.braquage_max
        # modele bicyclette : la rotation depend de la vitesse et du braquage
        rotation = self.v * np.tan(braquage) / self.empattement
        a_lat = self.v * rotation          # acceleration latérale subie

        # si on demande plus d'adherence que disponible, ca glisse :
        # on limite la rotation a ce que les pneus peuvent tenir
        if abs(a_lat) > self.a_lat_max:
            rotation = np.sign(rotation) * self.a_lat_max / max(self.v, 0.1)
            a_lat = np.sign(a_lat) * self.a_lat_max
        self.rotation = rotation

        # --- 2. l'ellipse d'adherence ---
        # ce qui reste de grip pour accelerer ou freiner
        reste = 1.0 - (a_lat / self.a_lat_max) ** 2
        reste = max(reste, 0.0)
        dispo = np.sqrt(reste)

        a_long = accelerateur * self.a_acc_max * dispo - frein * self.a_frein_max * dispo
        self.v = max(self.v + a_long * dt, 0.5)   # jamais tout a fait a l'arret

        # Plafond de vitesse. Sert au mode "robuste" : en bridant la voiture,
        # la marge d'adherence devient enorme partout sauf dans les virages
        # vraiment serres, et apprendre a boucler un circuit inconnu devient
        # beaucoup plus simple qu'a la limite. Mettre None pour ne pas brider.
        if R.VITESSE_MAX_AUTORISEE is not None:
            self.v = min(self.v, R.VITESSE_MAX_AUTORISEE / 3.6)

        # --- 3. on deplace la voiture le long de la piste ---
        k = self.circuit.courbure(self.s)
        # vitesse d'avancement le long de l'axe (corrigee par la courbure)
        denom = 1.0 - self.ecart * k
        if abs(denom) < 0.1:
            denom = 0.1
        ds = self.v * np.cos(self.angle) / denom

        self.s = (self.s + ds * dt) % self.circuit.longueur
        self.ecart += self.v * np.sin(self.angle) * dt
        self.angle += (self.rotation - k * ds) * dt
        # on garde l'angle entre -pi et pi
        self.angle = (self.angle + np.pi) % (2 * np.pi) - np.pi

        self.temps += dt
        self.distance += ds * dt

        # --- 4. est-ce qu'on est sorti ? ---
        bord = self.circuit.largeur(self.s) / 2 - self.demi_largeur
        if abs(self.ecart) > bord:
            self.sortie = True

        return self.sortie

    def vitesse_kmh(self):
        return self.v * 3.6


# --- test : un pilote tres basique fait un tour de Monza ---
if __name__ == "__main__":
    from circuit import Circuit

    c = Circuit("monza")
    voiture = Voiture(c)
    voiture.reinitialiser(s=0, vitesse=20)

    while voiture.distance < c.longueur and not voiture.sortie:
        # vitesse visee : on regarde loin devant, et pour chaque point on
        # verifie qu'on aura le temps de freiner avant d'y arriver.
        # (c'est exactement ce que l'IA devra decouvrir toute seule)
        v_cible = 75.0
        # on ne compte que sur une partie du freinage : en virage, une bonne
        # part de l'adherence sert deja a tourner (ellipse d'adherence)
        frein_sur = 0.55 * voiture.a_frein_max
        for d in range(0, 400, 5):
            k = abs(c.courbure(voiture.s, d))
            v_la_bas = 0.92 * np.sqrt(voiture.a_lat_max / max(k, 1e-4))
            # vitesse max ici pour pouvoir ralentir a v_la_bas dans d metres
            v_ici = np.sqrt(v_la_bas**2 + 2 * frein_sur * d)
            v_cible = min(v_cible, v_ici)

        # freiner ou accelerer selon qu'on est au-dessus ou en dessous
        if voiture.v > v_cible:
            acc, frein = 0.0, 1.0          # on freine a fond, pas mollement
        else:
            acc, frein = min((v_cible - voiture.v) / 3.0, 1.0), 0.0

        # volant : on corrige l'ecart et l'angle pour rester sur l'axe
        volant = -(0.35 * voiture.ecart + 2.5 * voiture.angle)

        voiture.avancer(volant, acc, frein)

    if voiture.sortie:
        print("SORTIE DE PISTE a %.0f m sur %.0f m" % (voiture.distance, c.longueur))
    else:
        print("tour complet !")
        print("  distance : %.0f m" % voiture.distance)
        print("  temps    : %.1f s  (%d min %04.1f s)" % (
            voiture.temps, int(voiture.temps // 60), voiture.temps % 60))
        print("  vitesse moyenne : %.0f km/h" % (voiture.distance / voiture.temps * 3.6))
