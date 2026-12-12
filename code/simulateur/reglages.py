# -*- coding: utf-8 -*-
# =====================================================================
#  TOUS LES REGLAGES DU PROJET SONT ICI
#
#  C'est le seul fichier a modifier pour experimenter.
#  Change une valeur, relance l'entrainement, compare. Note le resultat
#  dans le JOURNAL.md : c'est ca qui fera le rapport.
# =====================================================================


# =====================================================================
#  1. CE QUE L'IA VOIT
#     C'est le choix le plus structurant du projet apres la recompense.
# =====================================================================

# A quelles distances (en metres) elle regarde devant elle.
# Serre au debut parce qu'elle place sa voiture au centimetre,
# espace ensuite parce que le lointain ne sert qu'a anticiper.
#   - allonger (ex: jusqu'a 150) -> elle anticipe mieux les gros freinages
#   - raccourcir (ex: 50 max)    -> elle freine trop tard, elle sort
# Tester les deux est un resultat a presenter.
# ATTENTION : c'est la portee de vision de l'agent, et elle limite sa vitesse.
# Freiner de 250 a 40 km/h demande environ 276 m. S'il ne voit que 100 m, il ne
# peut pas rouler plus vite qu'environ 80 km/h sans se condamner a sortir.
# Les essais 001 a 006 ont tous plafonne a 75 km/h pour cette raison.
# Le pilote scripte, lui, anticipe sur 400 m : c'est ce qui lui permet de boucler.
DISTANCES_REGARD = [5, 10, 20, 40, 80, 150, 250, 400]

# --- les capteurs de distance (les "yeux") -------------------------------
# On copie la convention du gym Assetto pour que l'agent entraine ici
# retrouve exactement le meme format dans le jeu.
CAPTEURS_NOMBRE = 11        # nombre de rayons, impair (un pile dans l'axe)
CAPTEURS_PORTEE = 200.0     # m, au dela on renvoie 200
CAPTEURS_PAS_BORD = 2.0     # m entre deux points de bord. Mesure sur Monza,
                            # par rapport au bord complet au metre :
                            #   1 m : 142 us, erreur 0,00 m
                            #   2 m :  86 us, erreur 0,08 m   <- choisi
                            #   4 m :  62 us, erreur 0,68 m
                            #   8 m :  48 us, erreur 5,06 m
                            # 8 m coupe les epingles, 2 m est le bon
                            # compromis.

# Valeurs servant a ramener les nombres entre -1 et 1.
# A ne changer que si on change de voiture ou de type de circuit.
VITESSE_MAX_ECHELLE = 300.0     # km/h
COURBURE_MAX_ECHELLE = 0.2      # = rayon de 5 m, le virage le plus serre possible
ROTATION_MAX_ECHELLE = 2.0      # rad/s
ANGLE_MAX_ECHELLE = 45.0        # degres
LARGEUR_REF_ECHELLE = 20.0      # m


# =====================================================================
#  2. LA RECOMPENSE
#     LE levier principal. Tout ce qu'on met ici, elle le fera.
#     Tout ce qu'on n'y met pas, elle ne le cherchera pas.
# =====================================================================
#
# L'ECHELLE COMPTE AUTANT QUE LES RAPPORTS.
# Pour juger une action, PPO doit d'abord PREDIRE la note a venir. Il y
# arrive pour des notes de l'ordre de l'unite, pas pour des notes a
# quatre chiffres : plus les nombres sont gros, plus sa prediction est
# fausse, et plus il corrige dans le vide.
# Jusqu'a l'essai 012 un essai rapportait 12 000 a 15 000 points, et
# l'entrainement montait a 100 % puis s'effondrait, six fois de suite.
# Tout a donc ete divise par 100 : un essai vaut maintenant ~120 points.
# Les RAPPORTS entre primes et malus sont inchanges, donc le bareme est
# le meme pour la voiture -- on a juste change d'unite, comme passer des
# centimes aux euros.

# Ce qu'elle gagne par metre parcouru le long de l'axe.
# C'est la seule chose positive : tout le reste est du malus.
#
# Passe de 0.01 a 0.05 le 11/12. Avec les capteurs, l'agent tenait sur
# la piste (60 a 96 % selon le circuit) mais roulait au pas : 142 m en
# 240 s, soit 0,6 m/s, et aucun tour boucle en 5,5 millions de pas.
# En regardant le bareme, il avait raison : une sortie coutait 30
# points, soit 3000 m de travail, alors que rester immobile pendant
# tout l'essai n'en coutait que 2,4. Ne pas bouger etait vraiment son
# meilleur choix. Les trois reglages ci-dessous changent ensemble pour
# que rouler vite redevienne payant.
BONUS_AVANCE = 0.05

# Ce qu'elle perd en sortant de la piste. L'essai s'arrete aussitot.
#   - trop bas (ex: 5)   -> elle coupe les virages, sortir devient rentable
#   - trop haut (ex: 500) -> elle devient peureuse et roule au pas
# Ramene de 30 a 10 le 11/12 : au nouveau tarif une sortie coute 200 m
# de progres au lieu de 3000. Casser apres 500 m reste donc gagnant, ce
# qui l'autorise a essayer d'aller vite.
MALUS_SORTIE = 10.0

# Ce qu'elle perd quand elle donne un coup de volant brusque.
# Sert a obtenir une conduite propre, donc une trajectoire affichable.
#   - a zero -> elle tremble, la trajectoire devient illisible pour le pilote
# ATTENTION : ce malus s'applique 50 fois par seconde. A 0.5 il coutait
# 25 points/s, soit plus que ce que l'agent gagne en avancant : il etait
# puni d'explorer et n'apprenait rien. Corrige le 21/11 apres mesure.
MALUS_VOLANT = 0.0005

# Ce qu'elle gagne a chaque fois qu'elle franchit la ligne d'arrivee.
# Le malus de sortie s'erode : plus l'agent progresse, plus il encaisse de
# metres, donc moins une penalite fixe pese lourd. Le bonus de tour, lui,
# grandit avec lui — plus il est rapide, plus il boucle, plus il touche.
# Et casser a 50 m de l'arrivee devient une vraie perte.
BONUS_TOUR = 20.0

# Petit cout du temps qui passe, a chaque pas (50 fois par seconde).
# Empeche la solution "je reste a l'arret, comme ca je ne sors jamais".
# Multiplie par 10 le 11/12 : a 0.0002 il ne coutait que 2,4 points pour
# un essai entier, donc il n'empechait rien. A 0.002, ramper pendant les
# 240 s coute 24 points, soit plus qu'une sortie.
MALUS_LENTEUR = 0.002

# Ce qu'elle perd en s'eloignant du milieu de la piste, par seconde et
# en part de la place disponible (0 = collee a l'axe, 1 = au bord).
# A 0, elle coupe les virages pour gagner des metres, ce qui est le bon
# comportement quand on cherche le chrono. Au-dessus, elle reste au
# milieu, la ou la marge est maximale des deux cotes : c'est ce qu'on
# veut pour boucler n'importe quel circuit sans toucher un mur.
MALUS_ECART = 0.0


# =====================================================================
#  3. LA VOITURE
#     Changer ces valeurs, c'est changer de voiture.
#     Pour la generalisation, on les tirera au hasard a chaque essai.
# =====================================================================

ADHERENCE_LATERALE = 11.0       # m/s2 en virage (11 = environ 1,1 g)
ACCELERATION_MAX = 3.5          # m/s2
FREINAGE_MAX = 10.0             # m/s2
EMPATTEMENT = 2.3               # m, distance entre les essieux
BRAQUAGE_MAX = 0.50             # rad (environ 29 degres)
LARGEUR_VOITURE = 1.8           # m


# =====================================================================
#  4. LE CIRCUIT
# =====================================================================

PAS_CIRCUIT = 1.0               # un point tous les combien de metres
LISSAGE_CIRCUIT = 9             # moyenne glissante sur N points
#   - trop petit (3)  -> la courbure tremble, pleine de pics parasites
#   - trop grand (25) -> les epingles sont rabotees, tout devient mou
RAYON_MINI_PLAUSIBLE = 5.0      # m, en dessous on considere que le fichier ment


# =====================================================================
#  5. L'ENTRAINEMENT
# =====================================================================

# Cinq circuits pour apprendre, cinq gardes de cote pour tester.
# Maintenant que l'agent ne lit plus la carte, l'entrainement sur
# plusieurs circuits a un sens : il ne peut plus en memoriser un, donc
# la variete le pousse a lire ses capteurs.
# On a choisi les cinq pour couvrir large (chiffres mesures) :
#   monza        5788 m, rayon mini 10 m, largeur 10,3 m   rapide
#   imola        4901 m, rayon mini 10 m, largeur 11,1 m
#   barcelone    4645 m, rayon mini  9 m, largeur 12,5 m
#   china-gp     5495 m, rayon mini  5 m, largeur 15,7 m   large
#   thunderhill  2666 m, rayon mini  6 m, largeur 13,2 m   court et tortueux
CIRCUITS_ENTRAINEMENT = ("monza", "imola", "ks_barcelona-layout_gp",
                         "china-gp",
                         "thunderhill_raceway_park-twomilewest")

# Jamais vus pendant l'entrainement, pour le critere FC2 :
#   ks_laguna_seca              3593 m, rayon mini  13 m
#   monaco                      3379 m, rayon mini   5 m   le plus dur
#   ks_silverstone-gp           5879 m, rayon mini  16 m   large et rapide
#   ks_red_bull_ring-layout_gp  4309 m, rayon mini  11 m
#   indianapolis_sp             4065 m, rayon mini 180 m   l'ovale
CIRCUIT_TEST = "ks_laguna_seca"

# Plafond de vitesse en km/h, ou None pour ne pas brider.
# Bridee, la voiture garde une marge d'adherence enorme partout sauf dans
# les virages tres serres : boucler un circuit inconnu devient beaucoup
# plus facile qu'a la limite. On perd le chrono, on gagne la robustesse.
VITESSE_MAX_AUTORISEE = None

DUREE_MAX_ESSAI = 240.0          # secondes avant d'arreter un essai
#   plus long -> elle apprend a enchainer, mais chaque essai coute plus cher

DUREE_UN_PAS_PHYSIQUE = 0.02             # 0.02 s = 50 fois par seconde, comme la telemetrie

# Combien de decisions l'agent prendra en tout pendant l'entrainement.
# ("pas" = un pas de temps = une decision, pas la negation !)
#   400 000  ->  11 h de conduite simulee, environ 25 min de calcul
# 1 000 000  ->  28 h,  environ 1 h
# 3 000 000  ->  83 h,  environ 3 h
# 6 millions : environ 5 h sur le PC de Wassim (20 000 pas/min mesures).
# On peut arreter en cours de route, l'agent est sauvegarde tous les
# 150 000 pas dans etapes/ et le meilleur dans meilleur.zip.
NOMBRE_DECISIONS_ENTRAINEMENT = 6_000_000
#   50 000  -> quelques minutes, juste pour verifier que ca tourne
#   500 000 -> une vraie premiere tentative
#   2 000 000 -> pour viser un bon chrono

AFFICHER_TOUS_LES = 20          # faire le point dans le terminal tous les N essais

DEPART_ALEATOIRE = True
#   True  -> elle demarre n'importe ou sur le circuit, un peu de travers.
#            Elle apprend a se rattraper, et ne memorise pas un seul debut.
#   False -> toujours au meme endroit. Plus facile, mais plus fragile.


# =====================================================================
#  6. LA FREQUENCE DE DECISION ET L'HORIZON
# =====================================================================

# Combien de fois par seconde l'agent decide.
# La physique, elle, reste calculee 50 fois par seconde : entre deux
# decisions l'agent garde simplement la meme commande.
#
#   50 /s -> la voiture avance de 40 cm entre deux decisions. L'agent passe
#            son temps a faire des micro-ajustements sans consequence, et
#            l'information utile se noie dans des milliers de pas inutiles.
#   10 /s -> chaque decision compte cinq fois plus, et le lien entre une
#            action et sa consequence est cinq fois plus court a remonter.
DECISIONS_PAR_SECONDE = 10

# Jusqu'ou l'agent tient compte des consequences, EN SECONDES.
# C'est la bonne facon de le regler : en secondes, pas en nombre de pas.
# Freiner pour un virage se decide 4 a 5 s avant, donc il faut au moins ca.
HORIZON_SECONDES = 10.0

# gamma est ce que PPO attend : on le deduit des deux valeurs ci-dessus.
# (il voit environ 1/(1-gamma) decisions devant lui)
GAMMA = 1.0 - 1.0 / (HORIZON_SECONDES * DECISIONS_PAR_SECONDE)


# =====================================================================
#  7. REPRENDRE UN AGENT DEJA ENTRAINE
# =====================================================================

# None  -> on part d'un agent neuf (le cas normal)
#
# Deux formes acceptees :
#   "indianapolis_sp/essai_009"
#         -> l'agent FINAL de cet essai (resultats/.../essai_009/agent.zip)
#   "indianapolis_sp/essai_012/etapes/agent_00250000.zip"
#         -> un instantane precis. C'est souvent ce qu'on veut : le dernier
#            agent d'un essai n'est pas le meilleur (essai 012 : le final
#            tombe a 0 % sur piste, l'instantane 00250000 est a 100 %).
#
# Sert a l'apprentissage progressif : on entraine d'abord sur un circuit
# facile, puis on reprend le meme agent sur un circuit plus dur. Il garde
# ce qu'il sait au lieu de tout reapprendre.
# Remis a None : les agents d'avant recevaient 20 nombres, le nouveau en
# recoit 13. Reprendre l'un d'eux ferait planter l'entrainement, parce que
# la premiere couche du reseau n'a pas la bonne taille. On repart de zero.
# On repart de l'agent de 5,55 millions de pas : ce qu'il a appris pour
# tenir sur la piste est bon a garder, c'est seulement sa facon de
# compter les points qui change.
# On repart de zero : l'agent du 11/12 avait sature sa sortie de frein a
# 1.00 et ne pouvait plus en sortir. Et de toute facon l'action a change
# de forme (2 sorties au lieu de 3), donc son reseau n'a plus la bonne
# taille.
REPRENDRE_DE = None
# ancien : "indianapolis_sp/essai_013/meilleur.zip"


# =====================================================================
#  8. LA VITESSE D'APPRENTISSAGE
# =====================================================================

# De combien l'agent corrige son pilotage a chaque lecon.
#
# L'image : tu cherches une station sur un vieux poste radio.
#   gros pas  -> tu balaies vite toute la bande, tu trouves la zone
#                de la station. Mais arrive dessus, chaque geste te
#                fait repasser a cote : tu ne peux plus affiner.
#   petit pas -> tu mets une eternite a traverser la bande, mais une
#                fois dans la zone tu te cales pile sur la station.
#
# On demarre un agent neuf avec un gros pas (il ne sait rien, il faut
# balayer), et on reduit quand il commence a bien faire : c'est
# exactement notre situation apres l'essai 012.
#
#   3e-4  -> la valeur de depart, bien pour un agent neuf
#   5e-5  -> six fois plus petit : pour affiner un agent qui marche deja
VITESSE_APPRENTISSAGE = 5e-5

# Combien l'agent est pousse a continuer d'explorer. A 0 (le defaut de
# PPO) il peut se figer sur une seule facon de faire et ne plus jamais
# en changer, ce qui nous est arrive : frein a fond en permanence.
EXPLORATION = 0.01


# =====================================================================
#  9. OUBLIER L'ANCIEN BAREME EN REPRENANT UN AGENT
# =====================================================================

# A mettre a True quand on reprend un agent entraine avec un bareme
# d'une AUTRE echelle (c'est le cas de l'essai 013 : l'agent repris
# vient de l'ancien bareme, 100 fois plus gros).
#
# Pourquoi : un agent PPO, c'est deux choses.
#   - le pilote   : quelle commande donner dans telle situation
#   - l'estimateur : combien de points cette situation va rapporter
# Le pilote reste bon quand on change d'unite. L'estimateur, non : il a
# appris a annoncer 700, la verite vaut maintenant 7. Il se tromperait
# d'un facteur 100 sur chaque jugement, et detruirait le bon pilote en
# quelques lots.
#
# True  -> on garde le pilote, on remet l'estimateur a zero. Il reapprend
#          la nouvelle echelle en quelques milliers de pas, sans risque.
# False -> on garde tout (a n'utiliser que si le bareme n'a pas change)
# A True le 11/12 : on vient de multiplier le bareme par 5, donc les
# notes que l'estimateur du reseau a appris a prevoir n'ont plus rien a
# voir avec celles qu'il va recevoir. On s'etait fait avoir en novembre
# (il predisait 249 quand la verite etait 2,5). On le reinitialise ; la
# politique, elle, est conservee.
OUBLIER_ANCIENNES_NOTES = True


# =====================================================================
#  10. GARDER LE MEILLEUR AGENT
# =====================================================================

# L'entrainement sauvegarde toujours l'agent FINAL. Or le final n'est pas
# le meilleur : a l'essai 012 on a garde un agent a 0 % alors qu'un agent
# a 100 % etait passe en cours de route.
#
# Avec ceci, des que la fiabilite moyenne battra son record, l'agent sera
# recopie dans l'essai sous le nom "meilleur.zip". Plus de bon agent perdu.
GARDER_LE_MEILLEUR = True

# Sur combien d'essais on mesure la fiabilite avant de decider.
# Trop peu -> on sauvegarde un coup de chance. Trop -> on reagit trop tard.
ESSAIS_POUR_JUGER = 30
