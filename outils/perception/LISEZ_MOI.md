# Annoter les images automatiquement

Outil pour l'équipe vision (Youssef, Sullayman). Il fabrique les masques de
piste à partir de la géométrie, au lieu de les cliquer à la main.

## À quoi ça sert

Pour entraîner la perception, il faut montrer au réseau des images avec la
bonne réponse : ces pixels-là sont de la piste. Aujourd'hui cette réponse est
dessinée à la souris, image par image. C'est ce qui vous limite à Imola.

Ici elle est calculée. On connaît la position et le cap de la voiture à chaque
image, c'est déjà dans votre télémétrie, et le tracé du circuit en coordonnées
réelles, c'est dans les fichiers du gym pour une dizaine de circuits. On
projette donc les bordures dans l'image et on remplit.

Une session de 850 images est annotée en quelques secondes.

Le fichier du circuit ne sert **qu'ici**, pour écrire les réponses. Le réseau
entraîné dessus ne reçoit ensuite qu'une image, comme avant.

## Ce que ça vaut, mesuré

Calage de la caméra sur 24 images annotées d'une session, puis comparaison sur
**100 images d'une autre session, jamais utilisée pour le calage** :

```
IoU        0.898
précision  0.944      (mes pixels de piste qui en sont vraiment)
rappel     0.949      (vos pixels de piste que je retrouve)
86 % des images au-dessus de 0.85
```

Voir `demonstration.png`.

Pour comparaison, votre U-Net obtient 0.95 d'IoU contre vos annotations
humaines. L'annotation automatique est donc un peu en dessous d'une annotation
humaine, mais pas de beaucoup, et elle ne fatigue pas.

## Là où les deux ne sont pas d'accord

Une partie de l'écart n'est pas une erreur, c'est une différence de
définition. Vos polygones suivent **l'asphalte**, dégagements compris. Les
bordures du gym suivent **la piste** au sens du jeu, celle qui sert à décider
si une voiture est sortie. Dans les virages à grand dégagement, vous annotez
donc une zone plus large.

C'est une vraie question de conception, pas un détail : si la perception
appelle « piste » le dégagement, le pilote s'autorisera à couper par là.

Le reste de l'écart vient du bord du capot, qui n'est pas net, et de la limite
de portée au-delà de laquelle la piste passe derrière une bosse.

## Utilisation

```
python annoter_auto.py --session <dossier de session> --circuit imola --sortie <dossier>
```

Le dossier de session est celui que produit votre gym : `images/`,
`frames.jsonl`, `telemetry.jsonl`. Le nom du circuit est celui du fichier de
bordures du gym : `imola`, `monza`, `ks_barcelona-layout_gp`, `china-gp`,
`ks_laguna_seca`, `ks_red_bull_ring-layout_gp`, `ks_silverstone-gp`,
`indianapolis_sp`, `thunderhill_raceway_park-twomilewest`.

Sortie : un PNG par image, même nom, un octet par pixel.

```
0    hors piste
1    piste
255  ignoré (capot, bas de l'image)
```

Au démarrage il vérifie que la voiture suit bien le circuit annoncé et le dit
en pourcentage. Si ce n'est pas 100 %, c'est que le nom du circuit est faux.

## Pour un autre cadrage ou une autre voiture

Le calage de la caméra dans `camera_capot_abarth.json` vaut pour **la vue
capot de l'Abarth 500**. Si vous changez de vue, de voiture ou de champ de
vision, il faut recaler : annotez une vingtaine d'images à la main, puis
lancez `caler.py`. Le calage prend quelques minutes et sert ensuite pour
toutes les sessions du même cadrage.

## Fichiers

```
masques_auto.py              la géométrie : caméra, circuit, projection
annoter_auto.py              l'outil en ligne de commande
caler.py                     recaler la caméra sur des images annotées
camera_capot_abarth.json     le calage trouvé pour la vue capot Abarth 500
bord_capot.npy               la limite basse de la vue, relevée sur vos masques
demonstration.png            la comparaison à la main / automatique
```
