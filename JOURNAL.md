# Journal de bord — approche géométrique

**Projet** : IA de trajectoire optimale · Polytech Sorbonne · EI4
**Équipe** : Wassim LABIDI (code) et Mamadou (simulation)
**Soutenance** : ~11 janvier 2027 · **Oral blanc** : semaine du 14 au 18 décembre 2026

Ce fichier est tenu au fil de l'eau. Il sert à écrire le rapport et à préparer la
soutenance sans avoir à reconstituer les choix après coup.

---

## L'objectif

Afficher à un pilote humain, pendant qu'il conduit, la trajectoire à suivre, la
vitesse visée et le point de freinage. Un bouton pour activer ou couper l'aide,
afin de comparer deux temps au tour.

Contrainte forte du cahier des charges (critère FC2) : l'IA doit fonctionner sur
**n'importe quel circuit**, pas sur un seul circuit appris par cœur.

---

## 19 novembre 2026 — Choix de l'approche

Le groupe de 4 s'est scindé en deux équipes qui explorent deux voies en parallèle.
Les deux seront comparées sur des critères définis à l'avance, et la meilleure sera
retenue. Ce n'est pas une compétition : c'est une démarche de comparaison.

### L'autre approche (Youssef et Sullayman)

Trois agents chaînés : une segmentation d'images de la caméra pour reconnaître la
piste, puis un agent qui en déduit une trajectoire, puis un agent pilote.

### Notre approche : la géométrie plutôt que les pixels

On supprime la vision. Un seul agent, dont l'entrée est environ 30 nombres :

- écart latéral au centre de la piste, angle par rapport à l'axe
- vitesse, vitesse de rotation
- courbure de la piste à 5, 10, 20, 40, 60, 80 et 100 m devant
- largeur de la piste à ces mêmes distances

Sorties : volant, accélérateur, frein.

Récompense : avancer le long de l'axe (bonus), sortir de la piste (gros malus),
conduite instable (petit malus). On ne donne jamais le point de freinage, la vitesse
d'entrée ni la trajectoire : l'agent doit les découvrir. C'est du renforcement pur.

### Pourquoi ce choix — les arguments à défendre

1. **La généralisation est gratuite.** « La courbure dans 40 mètres » veut dire la
   même chose sur tous les circuits. On entraîne sur des centaines de tracés générés
   aléatoirement, donc l'agent apprend « comment prendre un virage », pas « comment
   prendre Barcelone ». C'est la réponse directe au critère FC2.

2. **L'entraînement devient rapide.** Comme l'état est purement géométrique, on peut
   l'entraîner dans un simulateur léger qu'on écrit nous-mêmes, qui produit les mêmes
   nombres en quelques millisecondes. Minutes au lieu de jours. Impossible avec des
   images : on ne génère pas des centaines de circuits photoréalistes.

3. **Zéro annotation.** Aucune image à étiqueter à la main. Et donc aucun
   apprentissage supervisé, ce qui respecte la consigne « RL uniquement ».

4. **Un seul agent à déboguer** au lieu de trois chaînés, où l'erreur du premier
   contamine les suivants sans qu'on sache lequel est en cause.

5. **On optimise directement le bon critère.** Leur métrique intermédiaire (la
   qualité de segmentation) peut progresser sans que le temps au tour bouge. La nôtre
   est le temps au tour.

6. **L'affichage devient de la géométrie simple** : projeter des points connus à
   l'écran, pas un modèle appris avec un profil de cadrage par voiture.

### L'argument honnête à donner aussi

Leur approche a un avantage réel : sur une **vraie voiture**, une caméra à 30 €
suffit, alors que notre méthode demande une localisation au centimètre (GNSS RTK),
donc du matériel coûteux.

Contre-argument à retenir : **notre verrou s'achète, le leur se cherche.** Un budget
se trouve ; faire marcher une segmentation robuste en conditions réelles est un sujet
de recherche. Et à ce jour leur segmentation est à 0,087 d'IoU sur la piste en images
réelles, donc l'avantage reste théorique.

### Objection anticipée : « votre IA ne fait que suivre une carte »

Non. Connaître la forme d'un virage n'est pas savoir le prendre. On donne la
courbure ; on ne donne jamais le point de freinage, la vitesse d'entrée, la
trajectoire, ni l'adhérence et la masse de la voiture. La carte de Monza est
publique, et il y a pourtant plusieurs secondes d'écart au tour entre pilotes.

L'agent ne voit d'ailleurs que 100 m devant lui, pas la carte entière : c'est le
champ de vision d'un pilote, ou les notes d'un copilote de rallye.

Et le retournement : **c'est la vision qui est la plus exposée au par-cœur.** Un
réseau entraîné sur des images de Barcelone peut apprendre les bâtiments, les
panneaux et la couleur des vibreurs. Nos entrées sont des mètres : il n'y a pas de
bâtiment à mémoriser.

### Décision sur la voiture physique

Abandonnée. Pas de matériel disponible et un seul mois devant nous. Tout se fait en
simulation. La faisabilité sur voiture réelle est traitée comme une perspective,
chiffrée, pas comme un livrable.

---

## 19 novembre 2026 — Ressources trouvées sur le poste

`assetto_corsa_gym` est déjà installé dans `Projet_IA\Installation`. Son dossier
`assetto_corsa_gym\AssettoCorsaConfigs\tracks` contient **10 circuits réels** au
format CSV, colonnes :

```
left_border_x, left_border_y, right_border_x, right_border_y, pos_x, pos_y
```

Circuits disponibles et nombre de points : china-gp (3435), imola (3166),
indianapolis_sp (2610), ks_barcelona-layout_gp (2988), ks_laguna_seca (2331),
ks_red_bull_ring (2811), ks_silverstone-gp (3870), monaco (2126), monza (3750),
thunderhill (1690).

Conséquences directes :

- **L'axe du circuit** se calcule comme le milieu des deux bords. Rien à chercher
  ailleurs.
- **La largeur de piste** est la distance entre les deux bords, et c'est une des
  entrées prévues de l'IA.
- Ces 10 circuits réels serviront de **test de généralisation** : l'agent sera
  entraîné sur des tracés générés, puis évalué sur des circuits réels qu'il n'a
  jamais vus.

---

## Notes de méthode — la courbure

La courbure est l'inverse du rayon du cercle qui épouse la route à un endroit donné.
Trois points qui se suivent définissent un seul cercle : très décalés, le cercle est
petit et la courbure grande ; presque alignés, le cercle est immense et la courbure
proche de zéro.

Intuition physique : volant bloqué à un angle donné, une voiture décrit un cercle.
La courbure de la route est donc, à peu de chose près, l'angle de volant que le
virage réclame.

Lien avec le pilotage : la vitesse maximale en virage ne dépend que du rayon et de
l'adhérence. Avec 1,5 g d'adhérence, un virage de 16 m se prend à ~55 km/h, un virage
de 170 m à ~182 km/h. Même voiture, même piste. C'est pourquoi la courbure est la
bonne information à fournir.

Le réglage sensible est l'écart entre les points : trop petit, le bruit domine ; trop
grand, les épingles sont lissées. En pratique on échantillonne à 1 point par mètre et
on règle le lissage, puis on vérifie à l'œil sur le tracé colorié.

Figures : `figures\courbure_expliquee.png` et `figures\trois_points.png`.

---

## 21 novembre 2026 — Les données de circuit sont exploitables

Premier test sur `monza.csv`, 3 750 lignes. Trois grandeurs en sortent directement :

- **l'axe du circuit** = le milieu entre bord gauche et bord droit
- **la largeur de piste** = la distance entre les deux bords (8,6 à 15,7 m à Monza)
- **la longueur** = la somme des distances entre points consécutifs

**Contrôle de cohérence** : longueur calculée **5 788 m**, longueur officielle de Monza
**5 793 m**. Cinq mètres d'écart sur près de six kilomètres. Les données sont bonnes et
le calcul est juste. À citer si on demande comment on valide le code.

Le tracé obtenu est reconnaissable (grande ligne droite, Variante, Parabolica) :
figure `figures\monza_depuis_csv.png`.

### Distinction à tenir en soutenance

Le circuit entier sert **à nous**, pour construire l'environnement d'entraînement.
L'IA, elle, ne reçoit à chaque instant que **18 nombres** : écart au centre, angle par
rapport à l'axe, vitesse, vitesse de rotation, puis la courbure et la largeur à 5, 10,
20, 40, 60, 80 et 100 m devant. Ni image, ni carte, ni position absolue.

Le CSV contient `pos_x` et `pos_y`, les coordonnées absolues. **On les exclut
volontairement** : les donner permettrait d'apprendre « quand x vaut 413, je freine »,
c'est-à-dire d'apprendre Monza par cœur. On ne fournit que du relatif.

Formulation à retenir : on n'a pas *espéré* que l'IA généralise, on a **construit ses
entrées pour qu'elle ne puisse pas faire autrement**.

Figure `figures\ce_que_voit_lia.png` : le même instant vu par nous et vu par l'IA.

### Point ouvert — le risque principal

Assetto Corsa apporte un moteur physique réaliste (pneus, suspensions, appui aéro) que
notre simulateur léger remplace par une approximation : l'ellipse d'adhérence. Un agent
parfait dans notre simulateur peut échouer dans le jeu si l'écart est trop grand.

Deux parades : mesurer l'adhérence réelle dans Assetto Corsa et comparer (tâche 38), et
entraîner avec une physique tirée au hasard à chaque épisode, pour que l'agent reste bon
dans toute une plage de conditions plutôt que sur une physique précise.

### Organisation

Le travail ne dépend pas du jeu avant la tâche 38. Les tâches 32 à 37 se font
uniquement à partir des CSV, donc la panne du poste de Mamadou décale la validation
mais ne bloque pas la chaîne.

## 21 novembre 2026 — Classe `Circuit` et nettoyage des données

Le script de courbure est devenu une **classe `Circuit`** (`code\circuit.py`), conforme à
la demande de POO. Elle charge n'importe lequel des 10 circuits et expose les méthodes
dont l'entraînement aura besoin : `courbure(s, devant)`, `largeur(s, devant)`,
`point(s, devant)`, `direction(s, devant)`.

### Ce que le test sur les 10 circuits a révélé

Lancer la classe sur les 10 tracés d'un coup a immédiatement sorti des valeurs
impossibles : une piste de 72 m de large à Thunderhill, des virages de rayon 1 m à
Monaco et à china-gp.

Diagnostic : la largeur **médiane** est normale partout (10 à 12 m). Ce ne sont donc pas
des circuits atypiques mais des **points corrompus isolés** dans les fichiers. Monza et
Imola en sont exempts ; Thunderhill en compte 11 %, répartis en 8 zones, avec en plus
des trous de 29 m entre points consécutifs.

### Les deux corrections mises en place

**1. Réparation par interpolation.** Un point dont la largeur s'écarte de plus de moitié
de la médiane est considéré comme corrompu ; sa position et sa largeur sont recalculées
en interpolant entre les points valides voisins. 222 points réparés sur china-gp,
189 sur Thunderhill, 38 sur Monaco, 0 sur les sept autres.

**2. Borne physique sur la courbure.** Quelques points résistent et donnent encore des
rayons de 1 m, ce qui n'existe pas : l'épingle de Monaco, la plus serrée au monde, fait
environ 6 m. La courbure est donc bornée à un rayon minimal de 5 m. Cela touche 27 points
sur china-gp et 16 sur Monaco, soit moins de 0,5 % du tracé, et aucun ailleurs.

Les deux compteurs (`points_repares`, `points_bornes`) sont exposés par la classe : on
sait toujours combien de données ont été retouchées, et sur quel circuit.

### Validation : longueurs calculées contre longueurs officielles

| Circuit | Calculé | Officiel |
|---|---|---|
| Monza | 5 788 m | 5 793 m |
| Imola | 4 901 m | 4 909 m |
| Silverstone | 5 879 m | 5 891 m |
| Barcelone | 4 645 m | 4 655 m |
| Red Bull Ring | 4 309 m | 4 318 m |
| Laguna Seca | 3 593 m | 3 602 m |

Écart inférieur à 0,2 % partout. La chaîne lecture → axe → rééchantillonnage est juste.

À noter : `indianapolis_sp` a un rayon minimal de 180 m — c'est l'ovale, sans virage
lent. Il constitue de ce fait un cas de test très différent des autres pour la
généralisation.

### Ce que ça vaut pour la soutenance

C'est un résultat d'ingénieur, pas seulement du code : on a testé sur les 10 circuits
plutôt que sur un seul, on a trouvé que 3 fichiers sur 10 sont défectueux, on a construit
une réparation automatique et tracée, et on a validé le tout contre des longueurs
officielles indépendantes.

## 21 novembre 2026 — Classes `Etat` et `Voiture`, la chaîne tourne

### `Etat` (`code\etat.py`)

Assemble les 18 nombres vus par l'agent : 4 sur son propre état, 7 courbures et
7 largeurs aux distances 5, 10, 20, 40, 60, 80 et 100 m.

Deux partis pris :

- **ordre fixe.** L'entrée n° 6 est toujours la courbure à 10 m. Le réseau a des
  entrées numérotées ; un changement d'ordre lui fait recevoir du bruit.
- **mise à l'échelle.** Tout est ramené entre −1 et 1. L'écart au centre est exprimé
  en fraction de la marge disponible (largeur/2 moins la demi-largeur de la voiture) :
  0 au milieu, ±1 quand la roue touche le bord. Le chiffre a donc le même sens quelle
  que soit la largeur de la piste et quelle que soit la voiture.

Une méthode `expliquer()` affiche côte à côte la valeur réelle et la valeur envoyée.
Elle ne sert pas à l'agent mais à la vérification, et le tableau qu'elle produit ira
dans le rapport.

### `Voiture` (`code\voiture.py`) — le simulateur léger

Pas de pneus, pas de suspensions, pas de transmission. Un modèle bicyclette pour la
direction, et **l'ellipse d'adhérence** pour la limite physique : la capacité des pneus
est partagée entre tourner et freiner. Plus on tourne, moins il reste de grip pour
ralentir.

Paramètres de départ : 11 m/s² en latéral (≈ 1,1 g), 3,5 m/s² à l'accélération,
10 m/s² au freinage, empattement 2,3 m, braquage max 29°, largeur 1,8 m.

L'état de la voiture est en coordonnées liées à la piste — position le long de l'axe,
écart latéral, angle par rapport à l'axe — et non en coordonnées absolues. C'est ce qui
rend les entrées transférables d'un circuit à l'autre.

### Ce que la mise au point a montré

Premier essai : sortie de piste à 937 m, exactement à la Variante. Instrumentation :
la vitesse restait bloquée à 111 km/h alors que la cible tombait à 37 km/h. **La voiture
ne pouvait plus freiner parce qu'elle était déjà en train de tourner** — toute
l'adhérence passait dans le virage.

C'est le modèle qui fonctionne correctement, pas un bug : il reproduit la vraie
contrainte du pilotage. Le pilote de test, lui, freinait trop tard et trop doucement.

Corrections apportées au pilote de test : anticipation portée à 400 m, freinage à fond
dès qu'on dépasse la cible, et marge de sécurité — on ne compte que sur 55 % du
freinage théorique, puisqu'une partie de l'adhérence sera prise par le virage.

### Les temps de référence du pilote basique

Ce pilote suit l'axe de la piste et freine prudemment. Il ne cherche pas de trajectoire.
**C'est la référence que l'agent devra battre.**

| Circuit | Longueur | Temps | Moyenne |
|---|---|---|---|
| Monza | 5 788 m | 2:41.34 | 129 km/h |
| Imola | 4 901 m | 2:41.44 | 109 km/h |
| Monaco | 3 379 m | 3:19.66 | 61 km/h |
| china-gp | 5 495 m | 4:09.14 | 79 km/h |
| Laguna Seca | 3 593 m | 2:12.00 | 98 km/h |
| Silverstone | 5 879 m | 3:09.20 | 112 km/h |
| Barcelone | 4 645 m | 2:42.32 | 103 km/h |
| Red Bull Ring | 4 309 m | 2:13.70 | 116 km/h |
| Indianapolis | 4 065 m | 1:17.76 | 188 km/h |
| Thunderhill | 2 666 m | sortie à 1 883 m | — |

Neuf circuits sur dix bouclés sans sortie. Le classement est cohérent : l'ovale
d'Indianapolis est le plus rapide, Monaco le plus lent. Thunderhill échoue encore —
c'est le fichier qui comptait 189 points réparés, sa géométrie reste douteuse. À
traiter, ou à écarter du jeu de circuits.

### État de la chaîne

`Circuit` → `Etat` → `Voiture` fonctionne de bout en bout. Il manque la récompense
(tâche 35) puis l'agent (tâche 36). La place de l'agent est déjà identifiée : il
remplacera le pilote de test, en recevant les 18 nombres et en renvoyant volant,
accélérateur et frein.

## 21 novembre 2026 — L'agent, et une leçon sur la récompense

### Organisation du code

Les fichiers sont rangés en trois dossiers sous `code\` : `simulateur\` (les briques),
`ia\` (l'apprentissage), `visuels\` (les figures). Le pilote scripté, jusque-là
copié-collé dans quatre scripts, a été sorti dans `simulateur\pilote_scripte.py`.

Surtout, tous les paramètres réglables ont été regroupés dans un fichier unique,
**`code\simulateur\reglages.py`**, commenté valeur par valeur avec l'effet attendu de
chaque modification. C'est le seul fichier à toucher pour expérimenter.

### La prise Gymnasium et l'entraînement

`code\ia\environnement.py` emballe le simulateur au format Gymnasium — `reset()` et
`step(action)` — ce qui permet d'y brancher n'importe quel algorithme standard.
`code\ia\entrainer.py` branche PPO (Stable-Baselines3) et affiche en direct, tous les
20 essais : nombre d'essais, note moyenne, distance parcourue, pourcentage d'essais
sans sortie, tours complets et meilleur temps.

Le départ de chaque essai est tiré au hasard — position quelconque sur le circuit,
léger décalage et léger angle. L'agent apprend ainsi à se rattraper, et ne peut pas
mémoriser un unique début de circuit.

### La leçon : une récompense mal dimensionnée empêche d'apprendre

Premier entraînement de 40 000 pas. L'agent progressait — distance moyenne passée de
57 m à 128 m, 6 % d'essais sans sortie — mais **sa note restait à −57 alors qu'il
parcourait 128 mètres**. Incohérent : avancer rapporte 1 point par mètre.

Cause trouvée en recalculant les ordres de grandeur : le malus sur les coups de volant
s'applique **à chaque pas de temps, soit 50 fois par seconde**. Avec un coefficient de
0,5 et un agent qui tâtonne, cela coûtait environ **25 points par seconde**, alors
qu'avancer à 30 m/s n'en rapporte que 30. Le coût de l'exploration annulait le gain
de la progression : l'agent était puni de chercher.

Coefficient ramené de 0,5 à 0,05.

**Ce qu'il faut en retenir, et c'est un point de soutenance :** en apprentissage par
renforcement, ce ne sont pas les termes de la récompense qui comptent mais leurs
**ordres de grandeur relatifs**. Un malus qui paraît modeste devient dominant s'il
s'applique cinquante fois par seconde. Avant de conclure qu'un agent n'apprend pas, il
faut vérifier que sa récompense mesure bien ce qu'on croit.

C'est aussi ce qui justifie l'affichage en direct : sans la colonne « distance » à côté
de la colonne « note », l'incohérence serait passée inaperçue.

## 21 novembre 2026 — Organisation des essais et bilan automatique

### Ce que représente un entraînement

L'agent prend une décision toutes les 20 ms, soit 50 fois par seconde. Un entraînement
de **500 000 pas** correspond donc à :

```
500 000 × 0,02 s = 10 000 s = environ 2 h 47 de conduite
```

soit une soixantaine de tours de Monza, découpés en un à deux milliers d'essais courts,
puisque l'agent sort de piste au bout de quelques secondes au début.

**Notre simulateur léger fait ces presque trois heures de conduite en une vingtaine de
minutes.** Dans Assetto Corsa, il aurait fallu trois heures réelles, et une machine
entièrement mobilisée. C'est l'argument chiffré à donner quand on demandera pourquoi
l'entraînement ne se fait pas directement dans le jeu.

### Essais numérotés

Chaque entraînement crée son propre dossier `resultats\essai_00N\` contenant une copie
exacte des réglages utilisés (`reglages_utilises.py`), l'agent, l'historique des notes,
et un `resume.md` pré-rempli avec deux sections à compléter à la main : ce qui a été
changé par rapport à l'essai précédent, et ce qu'on en conclut.

Sans cette copie des réglages, on ne saurait plus dans trois semaines quel résultat
provient de quelle configuration. C'est la condition pour que le rapport puisse être
écrit à partir des essais.

### Bilan automatique

À la fin de l'entraînement, trois figures sont produites sans intervention :

- `apprentissage.png` — la note, la distance parcourue et le taux d'essais sans sortie,
  au fil des essais, avec la tendance lissée
- `trajectoire.png` — la trajectoire coloriée par la vitesse et le profil de vitesse
- `tour.gif` — l'animation du tour, vue d'ensemble et vue rapprochée

Le terminal affiche aussi un pourcentage d'avancement, et rappelle à chaque fois les
deux références du pilote scripté : **2:41.34 au tour** et **1,00 m d'écart maximal à
l'axe**. Cette seconde valeur est la plus parlante : si l'agent s'écarte de 3 ou 4 m,
c'est qu'il a compris qu'il faut utiliser toute la largeur de la piste pour aller vite.

## 21 novembre 2026 — Premier entraînement complet (essai 001)

500 000 pas sur Monza, 316 essais. **L'apprentissage fonctionne** : entre l'essai 25 et
l'essai 70, la distance moyenne passe de 50 m à 750 m et la note de −18 à 600. L'agent
apprend à conduire à partir des 18 nombres géométriques, sans aucune image. C'est la
validation de l'approche.

Puis **plateau sur 250 essais** sans progrès. Le profil de vitesse en donne la raison :
sur les 944 m de la relecture, c'est une ligne plate entre 72 et 76 km/h. L'agent ne
freine jamais et n'accélère jamais franchement — il a trouvé une vitesse de croisière
qui lui permet de survivre à l'essentiel du circuit. Optimum local : apprendre à freiner
coûte des centaines de sorties à −50 points avant de rapporter quoi que ce soit.

Il sort à 944 m, à la Variante, le virage de 10 m de rayon — exactement là où le pilote
scripté échouait dans sa première version, et pour la même raison.

Analyse détaillée et pistes dans `resultats\essai_001\resume.md`.

**Point de méthode retenu :** un seul réglage modifié par essai, sous peine de ne pas
savoir lequel a produit l'effet. Prochain essai : augmenter uniquement le nombre de pas.

**À noter aussi :** chaque lancement repart d'un agent vierge. Deux entraînements
successifs ne se cumulent pas, sauf à ajouter explicitement une reprise.

## 22 novembre 2026 — Essai 002 et diagnostic de l'horizon

1 500 000 pas, essais de 240 s. Distance moyenne 644 m → 1 128 m, mais toujours aucun
tour complet après 859 essais. **Tripler l'entraînement ne lève pas le plateau.**

Diagnostic : l'agent marque 600 à 1 000 points par essai en sortant de piste presque à
chaque fois. Sortir ne coûte que 50 points, soit 5 % de ses gains — mais le vrai coût
est tout ce qu'il aurait gagné en continuant, plusieurs centaines de points. Il ne le
voit pas : PPO avec gamma = 0,99 ne regarde qu'environ **2 secondes** dans le futur,
alors qu'un freinage se décide 4 à 5 secondes avant le virage.

C'est ce qui explique le profil de vitesse plat : l'agent n'a aucune raison percevable
de freiner, puisque la conséquence arrive hors de son champ de vision.

Correction : `GAMMA` ajouté aux réglages, porté à 0,999 (environ 20 s de vision).

**Point de méthode :** à 50 décisions par seconde, l'horizon par défaut des
bibliothèques de RL est inadapté. Les valeurs par défaut sont calibrées pour des
environnements à 10 ou 20 Hz ; à 50 Hz elles divisent le champ de vision d'autant.
C'est le genre de détail qui ne se voit pas dans le code mais décide du résultat.

## 22 novembre 2026 — Deux leçons de méthode

### Une métrique dont la définition change ne se compare plus

Entre l'essai 001 et l'essai 002, le taux d'essais sans sortie est passé de 32 % à 4 %,
ce qui ressemblait à une régression. En réalité la durée des essais était passée de
60 s à 240 s : le critère était devenu quatre fois plus dur. Comparés au même nombre de
pas, les deux essais donnaient 644 m et 678 m — c'est-à-dire la même chose.

Avant de conclure qu'un réglage a dégradé les performances, vérifier que la grandeur
observée mesure toujours la même chose.

### En apprentissage par renforcement, seuls les rapports comptent

Le 22 novembre, pour rendre la sortie de piste plus dissuasive, le bonus de progression
a été porté de 1 à 200 **en même temps que** le malus de sortie de 50 à 500. Effet réel,
sur un essai de 945 m :

```
avant   945 × 1   =    945 points gagnés,  sortie −50   →  la sortie coûte 5,3 %
après   945 × 200 = 189 000 points gagnés, sortie −500  →  la sortie coûte 0,26 %
```

Multiplier les deux termes a rendu la sortie de piste **vingt fois moins chère**, soit
l'inverse de l'intention. Les valeurs absolues d'une récompense n'ont aucun sens en
elles-mêmes : seul compte le poids de chaque terme **par rapport aux autres**.

Règle retenue : fixer un terme comme référence — ici le bonus de progression à 1 — et
n'ajuster que les autres autour de lui.

### Les virages de Monza, par distance depuis la ligne

| début | fin | rayon mini | vitesse max |
|---|---|---|---|
| 920 m | 951 m | 10 m | 37 km/h |
| 956 m | 1 000 m | 13 m | 44 km/h |
| 2 137 m | 2 203 m | 12 m | 41 km/h |
| 2 500 m | 2 633 m | 60 m | 93 km/h |
| 2 861 m | 2 905 m | 30 m | 66 km/h |
| 3 944 m | 4 194 m | 19 m | 52 km/h |
| 5 123 m | 5 261 m | 71 m | 101 km/h |

**Monza est un mauvais circuit d'apprentissage pour débuter.** Le premier obstacle est
aussi le plus dur de tout le tracé : 920 m de ligne droite où l'agent monte à 250 km/h,
puis une descente à 37 km/h en quelques dizaines de mètres, et deux virages enchaînés à
10 et 13 m de rayon.

Les trois premiers essais plafonnent tous entre 1 000 et 1 128 m, c'est-à-dire
exactement à cet endroit.

Piste à tester : un essai court sur `indianapolis_sp`, dont le rayon minimal est de
180 m et où aucun virage ne descend sous 140 km/h. Objectif : vérifier que la chaîne
est capable de produire un tour complet tout court, avant de conclure quoi que ce soit
sur Monza.

## 22 novembre 2026 — Essais 004 à 006, et le vrai verrou : la portée de vision

### Ce qui a été essayé, et ce que ça a donné

| essai | changement | distance | sur piste |
|---|---|---|---|
| 003 | gamma 0,99 → 0,999 | 1 084 m | 6 % |
| 004 | départ fixe + 10 décisions/s | 943 m | 0 % |
| 005 | malus de sortie 50 → 500 | 941 m | 0 % |
| 006 | retour au départ aléatoire | 870 m | 0 % |

Quatre leviers, aucun effet. Tous les essais plafonnent entre 870 et 1 128 m,
c'est-à-dire à la Variante (920 m).

**L'essai 005 est le plus instructif.** À 18 % de l'entraînement, l'agent atteignait
46 % d'essais sans sortie : le malus à 500 l'avait bien convaincu de lever le pied.
Puis il y a renoncé, et c'était rationnel — rouler doucement rapportait 12 points,
foncer et se planter à 941 m en rapportait 383. Même avec 500 points de pénalité.

Conclusion intermédiaire : le problème n'était pas l'incitation. Aucun malus ne fait
choisir un chemin que l'agent ne connaît pas.

**L'essai 004 montre l'effet du départ fixe :** convergence très rapide, mais vers une
solution figée — 943 m à la virgule près pendant 300 essais. Le départ aléatoire,
rétabli à l'essai 006, redonne de la variété : l'agent progressait encore à la fin
(644 → 882 → 918 → 998 m) au lieu de stagner.

### Le verrou réel : l'agent ne voyait que 100 m

La réponse était dans nos propres notes du 21 novembre. Le pilote scripté, avec une
anticipation de 80 m, sortait **à 937 m, à la Variante**. Il n'a bouclé son tour
qu'une fois son anticipation portée à 400 m, avec cette justification écrite à
l'époque : *« il faut 276 m pour freiner de 270 à 36 km/h »*.

Or l'agent ne recevait la courbure que jusqu'à **100 m**.

À 100 m de visibilité, la vitesse maximale à laquelle il peut encore s'arrêter avant
un virage lent est d'environ 75 à 80 km/h. **C'est exactement la vitesse constante
qu'il adoptait depuis le premier essai.** Il n'était pas mal entraîné ni mal
récompensé : il roulait à la vitesse maximale que sa vision autorisait, et au-delà
la sortie de piste était physiquement inévitable.

On lui demandait de conduire vite en lui bandant les yeux à 100 m. La tâche n'était
pas difficile, elle était impossible.

### Les deux corrections

**1. Portée.** `DISTANCES_REGARD` passe de `[5, 10, 20, 40, 60, 80, 100]` à
`[5, 10, 20, 40, 80, 150, 250, 400]`. Même anticipation que le pilote scripté.

**2. Lecture par tranche.** Au lieu de la courbure en un point précis, l'agent reçoit
**le virage le plus serré de chaque tranche**. Un échantillonnage ponctuel laisse
passer un virage court entre deux mesures : la Variante ne fait que 30 m de long.

L'agent reçoit désormais 20 nombres au lieu de 18.

Vérification au mètre 600, à 337 m de la Variante : la tranche 250–400 m remonte un
rayon de 10 m. Le virage est vu, et il reste la distance nécessaire pour freiner.
Avec l'ancien réglage, il n'apparaissait qu'à 100 m, trop tard.

### Sur l'objection « c'est de la triche »

Elle sera posée, et la réponse est non, pour trois raisons.

On donne plus d'information, pas la réponse : ni le point de freinage, ni la vitesse
de passage, ni la trajectoire. Un vrai pilote voit la Variante depuis des centaines
de mètres, et des panneaux lui indiquent la distance de freinage. Enfin, le résumé par
tranche **perd** de l'information — l'agent sait qu'il y a une épingle entre 250 et
400 m, mais plus où exactement.

Ce qui serait de la triche : lui donner la vitesse cible par virage, la trajectoire du
pilote scripté à copier, ou sa position absolue, qui lui permettrait d'apprendre Monza
par cœur. Rien de cela n'est dans ses 20 entrées.

### Leçon de méthode

Avant de chercher un réglage d'apprentissage, vérifier que **la tâche est physiquement
réalisable avec les informations fournies**. Six essais et plusieurs heures de calcul
ont été dépensés à régler un agent à qui on avait rendu le problème insoluble.

Le diagnostic était disponible dès le premier jour, écrit dans ce journal, dans la
mise au point du pilote scripté.

## 22 novembre 2026 — Indianapolis débloque tout

Après sept essais bloqués à 1 000 m sur Monza, un essai sur `indianapolis_sp` — l'ovale,
rayon minimal 180 m, aucun virage lent — a répondu à la question qu'on n'avait jamais
posée : **la chaîne est-elle capable de produire un tour complet ?**

Oui. 117 tours en une demi-heure (essai 008), puis **1 878 tours et un meilleur tour à
1:22.76** avec trois millions de décisions (essai 009).

Le problème n'était donc ni l'algorithme, ni la récompense, ni le code. C'était la
Variante de Monza, et elle seule.

### Le résultat principal du projet à ce stade

| | temps au tour |
|---|---|
| pilote scripté (formule physique écrite en dur, anticipation 400 m) | 1:17.76 |
| agent entraîné par renforcement | 1:22.76 |

**Cinq secondes d'écart.** L'agent n'a reçu que la géométrie de la piste et une note.
Personne ne lui a dit ce qu'était un freinage, ni à quelle vitesse passer un virage.

### Les deux faiblesses, bien identifiées

**La fiabilité.** 2 % d'essais sans sortie. L'agent a compris qu'un tour rapide rapporte
plus qu'un tour prudent, et que le mur ne coûte que 500 points sur 5 000 gagnés. Il
pousse jusqu'à la faute — ce qui est rationnel vu le barème qu'on lui a donné.

À noter : la distance moyenne **baisse** pendant que le chrono s'améliore. Il va de plus
en plus vite et casse de plus en plus tôt.

**La généralisation.** Lâché sur Laguna Seca, jamais vu, il tient 474 m sur 3 593, soit
13 %. Entraîné uniquement sur un ovale, il n'a jamais rencontré un virage lent de sa
vie. Résultat attendu d'un entraînement mono-circuit, et confirmation que le
multi-circuit est au cœur du critère FC2, pas un bonus.

### Décision

Ne pas élargir tant que l'agent casse. Un agent qui sort une fois sur deux n'est pas
présentable, quelles que soient ses performances de pointe.

Prochain essai : reprise de l'agent de l'essai 009 avec `MALUS_SORTIE` porté de 500 à
3 000. Il conserve sa vitesse acquise et ne réapprend que l'arbitrage risque/gain.
C'est le premier usage de la reprise d'agent, ajoutée pour permettre l'apprentissage
progressif.
