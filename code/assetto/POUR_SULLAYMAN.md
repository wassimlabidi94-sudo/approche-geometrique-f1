# Mesurer l'adhérence de la voiture — mode d'emploi

Salut Sullayman. On a besoin d'une chose de ta part : **savoir ce que la
voiture encaisse réellement dans Assetto Corsa.**

Notre IA a appris dans un simulateur simplifié où on lui a dit « tu as 11 m/s²
de grip ». On ne sait pas si c'est la vraie valeur. Toi tu as le jeu qui tourne,
donc on te demande de rouler 5 tours en attaquant pendant qu'un script écoute la
télémétrie. Ça prend **dix minutes**.

Le script **ne conduit pas** et ne touche pas à tes commandes. Il écoute, c'est tout.

---

## 1. Régler le circuit et la voiture

Ouvre `Installation/assetto_corsa_gym/config.yml` et vérifie ces deux lignes
dans la section `AssettoCorsa` :

```yaml
  track: "indianapolis_sp"
  car:   "dallara_f317"
```

Le circuit par défaut est `ks_barcelona-layout_gp` — **il faut le changer**,
c'est sur Indianapolis que notre IA sait rouler.

Dans le jeu, charge **le même circuit et la même voiture**. Si les deux ne
correspondent pas, la mesure ne vaut rien.

## 2. Lancer une session

Assetto Corsa → **Practice** (pas une course) → Indianapolis → Dallara F317 →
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

**5 tours suffisent.** Pendant que tu roules, le script affiche toutes les
2 secondes le nombre de points et les valeurs trouvées — tu peux voir
l'adhérence monter au fur et à mesure que tu attaques.

## 5. Arrêter et envoyer

**Ctrl+C** dans la fenêtre du script. Il affiche un résumé du genre :

```
  ADHERENCE_LATERALE      15.80   (on avait mis 11.0)
  ACCELERATION_MAX         5.10   (on avait mis 3.5)
  FREINAGE_MAX            14.20   (on avait mis 10.0)
```

et enregistre un fichier dans **`mesures/`**, par exemple
`adherence_indianapolis_sp_dallara_f317_20261130_153000.json`.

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
