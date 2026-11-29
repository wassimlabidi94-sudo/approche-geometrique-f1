# Approche géométrique — Wassim & Mamadou

Dépôt de **notre approche** du projet « IA de trajectoire optimale » (Polytech
Sorbonne, EI4). Il est séparé du dépôt de l'approche « trois agents » de Youssef
et Sullayman : les deux travaux avancent en parallèle et seront comparés en
janvier, mais ils ne partagent aucun fichier.

---

## L'idée

Au lieu de faire regarder des images à l'IA, on lui donne la **géométrie du
circuit** sous forme de nombres. Elle ne voit pas la piste, elle la mesure.

À chaque décision, l'agent reçoit **20 nombres** :

| quoi | combien | détail |
|---|---|---|
| sa position | 4 | écart au centre, angle, vitesse, vitesse de rotation |
| les virages devant | 8 | la courbure la plus forte à 5, 10, 20, 40, 80, 150, 250 et 400 m |
| la largeur devant | 8 | aux mêmes distances |

Il renvoie trois commandes : volant, accélérateur, frein.

L'apprentissage se fait par **renforcement** (PPO, Stable-Baselines3) dans un
simulateur léger qu'on a écrit nous-mêmes, pas dans le jeu — pour pouvoir faire
des millions d'essais en quelques minutes.

---

## Les résultats

Référence : notre **pilote scripté**, qui applique la formule géométrique
`v = √(adhérence × rayon)` sur l'axe de la piste. Il tourne en **1:17.76** à
Indianapolis.

| agent | Indianapolis | meilleur tour | Monza |
|---|---|---|---|
| `013_premier_agent_fiable_1m21` | 100 % sur piste | 1:21.30 | 7,7 % du tour |
| `021_bat_le_bot_1m17` | 100 % sur piste | **1:17.50** | 27,9 % |
| `023_bat_le_bot_1m15` | 100 % sur piste | **1:15.90** | 16,1 % |
| `025_LE_MEILLEUR_1m16_monza20` | 100 % sur piste | **1:16.20** | **20,0 %** |

« 100 % sur piste » = 40 essais sur 40 terminés sans sortir, départs tirés au
hasard n'importe où sur le circuit.

**`025_LE_MEILLEUR` est l'agent à utiliser** : il bat le pilote géométrique de
1,56 s tout en ne sortant jamais, et c'est le seul qui soit bon sur les deux
circuits à la fois.

Record absolu de vitesse : **1:15.30**, mais par un agent qui sort à tous les
essais — gardé comme preuve que la marge existe.

---

## Ce qu'on a appris (et qui a coûté des heures)

**1. Indianapolis n'apprend pas à freiner.** Son rayon de virage minimum est de
**180 m**. Sur les 9 autres circuits du jeu, il est de 5 à 16 m. Notre premier
agent avait donc passé 2 millions de décisions sans jamais rencontrer un virage
lent — d'où 100 % de réussite chez lui et 0 % partout ailleurs. Mesurer la
géométrie des circuits avant de choisir celui d'entraînement, pas après.

**2. L'entraînement s'effondrait parce qu'il n'avait qu'un essai par leçon.**
PPO met à jour l'agent tous les 2048 pas, et un essai réussi en durait 2400 : il
tirait donc ses conclusions d'une seule tentative. En raccourcissant les essais
(240 s → 40 s), on passe à 5 tentatives par leçon et les effondrements
disparaissent.

**3. La durée d'un essai et le malus de sortie sont couplés.** Raccourcir l'essai
réduit ce que l'agent peut gagner, donc rend le malus proportionnellement plus
lourd :

```
essai de 240 s : un essai parfait rapporte ~171 pts, sortir coûte 30  →  18 %
essai de  40 s : un essai parfait rapporte  ~28 pts, sortir coûte 30  → 107 %
```

À 40 s, sortir coûtait plus qu'un essai parfait ne rapporte : l'agent roulait au
pas et ne sortait jamais (1:38 au tour). **Si on raccourcit l'essai, il faut
rebaisser le malus dans le même rapport.**

**4. L'échelle des notes compte autant que leurs rapports.** PPO doit prédire la
note à venir ; il y arrive pour des notes de l'ordre de l'unité, pas à quatre
chiffres. Tout le barème a été divisé par 100 (rapports inchangés).

---

## Organisation

```
code/simulateur/   circuit, voiture, état, récompense, réglages, pilote scripté
code/ia/           la prise Gymnasium et l'entraînement PPO
code/visuels/      les figures, les GIF, le bilan d'un essai
agents/            les 6 agents entraînés qui valent le coup
figures/           les figures d'explication (courbure, ce que voit l'IA)
resultats/         les traces des essais : réglages utilisés, courbes, résumés
JOURNAL.md         le carnet de bord, au jour le jour
```

**Tous les réglages sont dans `code/simulateur/reglages.py`**, commentés un par
un. C'est le seul fichier à toucher pour lancer une variante.

## Relancer un entraînement

```bash
cd code/ia
python entrainer.py
```

Il faut les circuits d'`assetto_corsa_gym` (dossier
`AssettoCorsaConfigs/tracks/`, chemin réglé en haut de `circuit.py`), plus
`stable-baselines3`, `gymnasium`, `torch`, `numpy`, `pandas` et `matplotlib`.

Chaque essai crée `resultats/<circuit>/essai_XXX/` avec les réglages utilisés,
la courbe d'apprentissage, les GIF, et `meilleur.zip` — l'agent le plus fiable
rencontré en route, parce que le dernier n'est presque jamais le meilleur.

---

## Ce qui reste à faire

- Monza fiable sur un tour complet (on en est à 78 % du tour au mieux)
- la généralisation à n'importe quel circuit, critère FC2 du cahier des charges
- valider l'agent dans Assetto Corsa et afficher la trajectoire à l'écran
- comparer les temps au tour d'un pilote humain avec et sans l'aide
