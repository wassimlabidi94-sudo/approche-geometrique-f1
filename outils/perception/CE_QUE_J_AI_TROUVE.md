# Ce qui limite leur vitesse

Lecture de leur dépôt le 12 décembre, puis mesures faites sur leurs propres
enregistrements. Rien n'a été modifié chez eux.

## Le plafond à 50 km/h est écrit en dur

Dans la classe `Planificateur` de `02_Trajectoire.ipynb` :

```python
vitesse = 12 + 38*sortie[:,N].sigmoid()
```

Un sigmoïde vaut entre 0 et 1, donc cette sortie ne peut jamais dépasser
50 km/h, quel que soit le virage.

Et dans le mode contextuel, la vitesse cible est carrément désactivée :
`vitesse_cible_valide=False`, `source_vitesse='non_estimee_sans_calibration'`.
Leur documentation le dit : « aucune vitesse de course n'est inventée sans
calibration ».

## Mais ce n'est pas la vraie cause

Leur plan échantillonne sept lignes de l'image, de 176/239 à 126/239 de la
hauteur (`LIGNES_CAPOT`). Converties en distance au sol avec le calage de
caméra, ces sept lignes correspondent à :

```
5,6 m   6,4 m   7,5 m   9,0 m   11,3 m   15,1 m   22,9 m
```

**Leur trajectoire ne va donc pas plus loin que 23 mètres devant la voiture.**

Une voiture ne peut pas rouler plus vite que ce qu'elle peut arrêter dans la
distance qu'elle voit. Avec 9 m/s² de freinage et 0,2 s de réaction :

```
portée vue     vitesse tenable
     10 m           42 km/h
     23 m           67 km/h      <- leur plan s'arrête là
     40 m           90 km/h
     60 m          112 km/h
    100 m          146 km/h
    150 m          181 km/h
```

Leur plafond de 50 km/h n'est donc pas arbitraire : il est à peu près ce que
leur portée autorise. Il y a de la marge, environ 67 contre 50, mais pas un
facteur deux.

Pour rouler au rythme d'un humain, 167 km/h en pointe sur leur propre
enregistrement, il faudrait voir à 129 m. Cinq à six fois plus loin.

Voir `portee_vitesse.png`.

## Ce que ça veut dire

Relever la consigne de vitesse sans toucher à la portée ne servirait à rien,
et serait même dangereux. Le vrai levier est de regarder plus loin, c'est-à-
dire d'échantillonner des lignes plus hautes dans l'image.

Et c'est là que ça se complique : plus haut dans l'image, c'est plus loin,
donc moins de pixels par mètre et une segmentation moins fiable. Leur
documentation signale déjà que la perception « reconnaît mal les virages
lointains ». Le travail utile est donc sur la perception à distance, pas sur
le calcul de vitesse.

## Ce qui est prêt de notre côté

`image_vers_sol.py` convertit un pixel en mètres, dans les deux sens, à partir
du calage de caméra. C'est exactement la calibration qui manquait pour que
leur vitesse cible redevienne valide. La fonction `rayon_et_vitesse` prend une
trajectoire en pixels et rend le rayon de chaque virage et la vitesse tenable.

`annoter_auto.py` fabrique les masques de piste sans annotation humaine, pour
n'importe lequel des dix circuits du gym. Mesuré à 0,898 d'IoU sur une session
jamais utilisée pour le calage.

## Ce qui manque encore

L'adhérence réelle de l'Abarth 500. Tous les chiffres ci-dessus supposent
9 m/s². Entre 7 et 11, la vitesse tenable à 23 m passe de 60 à 73 km/h. C'est
la mesure que Mamadou doit faire.
