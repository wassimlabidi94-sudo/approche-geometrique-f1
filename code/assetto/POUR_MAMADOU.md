# Mesurer l'adhérence de la voiture — mode d'emploi

Salut Mamadou. On a besoin d'une chose de ta part : **savoir ce que la
voiture encaisse réellement dans Assetto Corsa.**

Notre IA a appris dans un simulateur simplifié où on lui a dit « tu as 11 m/s²
de grip ». On ne sait pas si c'est la vraie valeur. Toi tu as le jeu qui tourne,
donc on te demande de rouler 5 tours en attaquant pendant qu'un script écoute la
télémétrie. Ça prend **dix minutes**.

Le script **ne conduit pas** et ne touche pas à tes commandes. Il écoute, c'est tout.

Tu n'as à le faire **qu'une fois** : l'adhérence dépend de la voiture, pas du
circuit. Prends **`ks_barcelona-layout_gp`** (le circuit par défaut du config) ou
n'importe quel circuit normal, du moment qu'il a des virages lents et des
virages rapides.

> Bon point avec l'Abarth 500 : contrairement à une F3, elle n'a pas d'appui
> aérodynamique. Son adhérence ne change donc presque pas avec la vitesse, et la
> mesure est beaucoup plus simple à réussir.

> **Checklist avant de commencer** — coche les cinq, dans l'ordre :
> - [ ] `config.yml` : `track: "monza"` et `car: "abarth500"`
> - [ ] Assetto Corsa lancé, **Practice**, même circuit et même voiture
> - [ ] la voiture est en piste (pas dans les menus)
> - [ ] le terminal est ouvert dans le bon environnement Python (celui du gym)
> - [ ] `MESURER_ADHERENCE.bat` lancé, il affiche « Connecte. Roule ! »

---

## 1. Régler le circuit et la voiture

Ouvre `Installation/assetto_corsa_gym/config.yml` et vérifie ces deux lignes
dans la section `AssettoCorsa` :

```yaml
  track: "monza"
  car:   "abarth500"
```

Monza est parfait pour ça : les deux Variantes sont lentes et les lignes droites
sont longues, donc tu couvres toute la plage de vitesse en un seul tour.

Dans le jeu, charge **le même circuit et la même voiture**. Si les deux ne
correspondent pas, la mesure ne vaut rien.

> **Au démarrage le script vérifie le circuit** en comparant la longueur du tour
> et le rayon du virage le plus serré avec notre fichier. On a Monza dans notre
> simulateur (5788 m contre 5793 m dans le jeu), donc il devrait afficher
> « Circuit et voiture corrects ». S'il râle quand même, réponds **oui** : pour
> mesurer l'adhérence le tracé n'a aucune importance, seule la voiture compte.

## 2. Lancer une session

Assetto Corsa → **Practice** (pas une course) → Monza → Abarth 500 →
tu démarres. Le plugin du projet doit être actif, comme pour vos tests habituels.

## 3. Lancer le script

Double-clic sur **`MESURER_ADHERENCE.bat`**, ou dans un terminal :

```bash
cd code/assetto
python mesurer_adherence.py
```

Il affiche « Connecte. Roule ! » quand il est prêt.

## 4. Rouler — et c'est là que ça compte

**Roule comme si tu cherchais le meilleur chrono, pas comme en balade.**

- freine **le plus tard possible** avant chaque virage
- passe les virages **le plus vite que tu peux tenir**
- remets les gaz à fond dès la sortie
- n'aie pas peur de **faire glisser la voiture** de temps en temps

C'est le point important : le script mesure le **maximum** que la voiture
encaisse. Si tu roules tranquillement, on mesurera « tranquille » et notre IA
sera réglée trop prudente. Quelques sorties de piste ne gênent pas, continue.

**5 tours suffisent.**

*Ce que tu dois voir pendant que tu roules*, une ligne toutes les 2 secondes :

```
    1240 points | 118.4 km/h | lateral 9.80 m/s2 | freinage 10.30 m/s2
```

Les deux derniers chiffres doivent **monter** au fil des tours, au fur et à
mesure que tu attaques. S'ils stagnent, c'est que tu ne vas pas assez loin —
freine plus tard. S'ils ne bougent pas du tout et que le nombre de points
n'augmente pas non plus, le script ne reçoit rien : arrête et dis-le-nous.

**Passe par les deux Variantes en attaquant, pas seulement par les lignes
droites.** Sur Monza la tentation c'est de faire des tours de ligne droite à
fond ; or c'est la valeur dans les chicanes qui nous sert de réglage. La
voiture colle beaucoup plus à haute vitesse à cause de l'appui aérodynamique,
et c'est la valeur dans les virages **lents** qui nous sert de réglage. Si tu ne
fais que des courbes à fond, il nous manquera justement le chiffre important.

## 5. Arrêter et envoyer

**Ctrl+C** dans la fenêtre du script. Il affiche un résumé du genre :

```
  ADHERENCE_LATERALE       9.60   (on avait mis 11.0)
  ACCELERATION_MAX         3.10   (on avait mis 3.5)
  FREINAGE_MAX            10.40   (on avait mis 10.0)

  adherence laterale selon la vitesse :
    0-60 km/h        9.60 m/s2   (1050 points)
    60-100 km/h      9.80 m/s2   (1833 points)
    100-140 km/h    10.10 m/s2   (1613 points)
```

Avec l'Abarth, les valeurs par tranche doivent rester **à peu près les mêmes**
d'une ligne à l'autre (pas d'appui aérodynamique). Si la première tranche est
absente, tu n'es jamais passé assez lentement : refais un tour en passant par
les épingles.

et enregistre **deux** fichiers dans `mesures/` : le resume
(`adherence_....json`) et les points bruts (`points_....csv`). Envoie **les
deux** — avec le brut on peut refaire les calculs sans te redemander un tour.

**Envoie les fichiers à Wassim** (ou `git add mesures/ && git commit && git push`
si tu as accepté l'invitation sur le dépôt).

---

## Si ça ne marche pas

**« impossible de se connecter au jeu »** → le jeu doit tourner avec une session
en cours (pas dans les menus), et le plugin doit être actif. C'est la même
connexion que vos notebooks `test_gym.ipynb` : si celui-ci marche, celui-là
marchera.

**`ModuleNotFoundError: omegaconf`** → lance le script depuis l'environnement
Python que vous utilisez déjà pour le gym (conda `p309`, ou votre Python 3.9).

**« Pas assez de donnees exploitables »** → tu n'as pas roulé assez longtemps,
ou la voiture est restée sous 29 km/h. Relance et fais quelques tours.

**La voiture ne répond plus à ton volant** → ferme le script tout de suite et
dis-le-nous. Il n'est pas censé toucher aux commandes, mais si ça arrive on veut
le savoir.

---

## Et après ?

Wassim remet tes vraies valeurs dans nos réglages, réentraîne l'agent (35 min),
et on te renvoie une IA calée sur la vraie voiture — que tu pourras regarder
conduire avec `faire_rouler_lia.py`. Merci !
