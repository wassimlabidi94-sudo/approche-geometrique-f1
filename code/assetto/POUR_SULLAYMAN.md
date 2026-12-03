# Mesurer l'adhérence de la voiture — mode d'emploi

Salut Sullayman. On a besoin d'une chose de ta part : **savoir ce que la
voiture encaisse réellement dans Assetto Corsa.**

Notre IA a appris dans un simulateur simplifié où on lui a dit « tu as 11 m/s²
de grip ». On ne sait pas si c'est la vraie valeur. Toi tu as le jeu qui tourne,
donc on te demande de rouler 5 tours en attaquant pendant qu'un script écoute la
télémétrie. Ça prend **dix minutes**.

Le script **ne conduit pas** et ne touche pas à tes commandes. Il écoute, c'est tout.

Tu n'as à le faire **qu'une fois** : l'adhérence dépend de la voiture, pas du
circuit. **Mais il faut un circuit avec des virages lents** : la voiture colle
beaucoup plus à haute vitesse (appui aérodynamique), et c'est justement la valeur
dans les virages lents qui nous sert de réglage. L'ovale d'Indianapolis ne vaut
rien pour ça — il n'a aucune épingle. Prends **`ks_barcelona-layout_gp`** (le
circuit par défaut du config) ou n'importe quel circuit normal.

> **Checklist avant de commencer** — coche les cinq, dans l'ordre :
> - [ ] `config.yml` : `track: "ks_barcelona-layout_gp"` et `car: "dallara_f317"`
> - [ ] Assetto Corsa lancé, **Practice**, même circuit et même voiture
> - [ ] la voiture est en piste (pas dans les menus)
> - [ ] le terminal est ouvert dans le bon environnement Python (celui du gym)
> - [ ] `MESURER_ADHERENCE.bat` lancé, il affiche « Connecte. Roule ! »

---

## 1. Régler le circuit et la voiture

Ouvre `Installation/assetto_corsa_gym/config.yml` et vérifie ces deux lignes
dans la section `AssettoCorsa` :

```yaml
  track: "ks_barcelona-layout_gp"
  car:   "dallara_f317"
```

C'est le circuit par défaut, tu n'as donc rien à changer. Pour **la mesure
d'adhérence** on veut un circuit avec des épingles, pas l'ovale d'Indianapolis.
(C'est seulement quand on fera *rouler l'IA* qu'il faudra Indianapolis.)

Dans le jeu, charge **le même circuit et la même voiture**. Si les deux ne
correspondent pas, la mesure ne vaut rien.

> **Le script va te dire qu'il ne reconnaît pas le circuit — c'est normal.** Il
> compare le tracé chargé avec notre fichier Indianapolis ; sur Barcelone ça ne
> correspond pas. Réponds **oui** pour continuer : pour mesurer l'adhérence, le
> tracé n'a aucune importance, seule la voiture compte.

## 2. Lancer une session

Assetto Corsa → **Practice** (pas une course) → Barcelone → Dallara F317 →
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
    1240 points | 218.4 km/h | lateral 14.80 m/s2 | freinage 12.30 m/s2
```

Les deux derniers chiffres doivent **monter** au fil des tours, au fur et à
mesure que tu attaques. S'ils stagnent, c'est que tu ne vas pas assez loin —
freine plus tard. S'ils ne bougent pas du tout et que le nombre de points
n'augmente pas non plus, le script ne reçoit rien : arrête et dis-le-nous.

**Passe aussi par les virages lents, pas seulement les courbes rapides.** La
voiture colle beaucoup plus à haute vitesse à cause de l'appui aérodynamique,
et c'est la valeur dans les virages **lents** qui nous sert de réglage. Si tu ne
fais que des courbes à fond, il nous manquera justement le chiffre important.

## 5. Arrêter et envoyer

**Ctrl+C** dans la fenêtre du script. Il affiche un résumé du genre :

```
  ADHERENCE_LATERALE      14.08   (on avait mis 11.0)
  ACCELERATION_MAX         5.10   (on avait mis 3.5)
  FREINAGE_MAX            14.20   (on avait mis 10.0)

  adherence laterale selon la vitesse :
    0-100 km/h      14.08 m/s2   (1050 points)
    100-180 km/h    17.59 m/s2   (1833 points)
    180-250 km/h    21.11 m/s2   (1613 points)
    250-400 km/h    23.85 m/s2   (1180 points)
```

Si la colonne du milieu monte comme ci-dessus, c'est bon signe : c'est l'appui
aérodynamique, et ça veut dire que tu as bien attaqué à toutes les vitesses.
Si la tranche `0-100 km/h` est absente, tu n'es jamais passé assez lentement —
c'est justement celle qu'il nous faut, donc refais un tour en passant par les
parties lentes.

et enregistre **deux** fichiers dans `mesures/` : le resume
(`adherence_....json`) et les points bruts (`points_....csv`). Envoie **les
deux** — avec le brut on peut refaire les calculs sans te redemander un tour.

**Envoie ce fichier à Wassim** (ou `git add mesures/ && git commit && git push`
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
ou la voiture est restée sous 54 km/h. Relance et fais quelques tours.

**La voiture ne répond plus à ton volant** → ferme le script tout de suite et
dis-le-nous. Il n'est pas censé toucher aux commandes, mais si ça arrive on veut
le savoir.

---

## Et après ?

Wassim remet tes vraies valeurs dans nos réglages, réentraîne l'agent (35 min),
et on te renvoie une IA calée sur la vraie voiture — que tu pourras regarder
conduire avec `faire_rouler_lia.py`. Merci !
