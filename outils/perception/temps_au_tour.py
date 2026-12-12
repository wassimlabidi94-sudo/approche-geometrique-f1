# -*- coding: utf-8 -*-
# Combien de temps au tour gagne-t-on en regardant plus loin ?
#
# On calcule le tour le plus rapide possible sur Imola avec l'Abarth, en
# n'autorisant jamais la voiture a aller plus vite que ce qu'elle peut
# arreter dans la distance qu'elle voit.
import glob
import numpy as np, pandas as pd
from portee_et_vitesse import vitesse_tenable

ADHERENCE = 9.0      # m/s2, lateral et freinage, a confirmer par la mesure
ACCELERATION = 2.5   # m/s2, une Abarth 500 n'accelere pas fort
REACTION = 0.2       # s

d = pd.read_csv(glob.glob('/home/claude/**/AssettoCorsaConfigs/tracks/imola.csv',
                          recursive=True)[0])
x, y = d.pos_x.values, d.pos_y.values
ds = np.hypot(np.diff(x, append=x[0]), np.diff(y, append=y[0]))
s = np.concatenate([[0], np.cumsum(ds)[:-1]])
longueur = ds.sum()

# courbure, donc vitesse maximale en virage
dx, dy = np.gradient(x), np.gradient(y)
ddx, ddy = np.gradient(dx), np.gradient(dy)
k = np.abs(dx * ddy - dy * ddx) / np.maximum((dx ** 2 + dy ** 2) ** 1.5, 1e-9)
k = np.convolve(np.r_[k[-30:], k, k[:30]], np.ones(31) / 31, 'same')[30:-30]
rayon = 1 / np.maximum(k, 1e-6)
v_virage = np.sqrt(ADHERENCE * rayon)


def tour(portee=None):
    v = v_virage.copy()
    if portee is not None:
        v = np.minimum(v, vitesse_tenable(portee, ADHERENCE, REACTION) / 3.6)
    n = len(v)
    # on peut toujours ralentir : on remonte depuis chaque point lent
    for _ in range(3):
        for i in range(n - 2, -1, -1):
            v[i] = min(v[i], np.sqrt(v[i + 1] ** 2 + 2 * ADHERENCE * ds[i]))
        v[-1] = min(v[-1], np.sqrt(v[0] ** 2 + 2 * ADHERENCE * ds[-1]))
        # et on ne peut accelerer que ce que le moteur permet
        for i in range(1, n):
            v[i] = min(v[i], np.sqrt(v[i - 1] ** 2 + 2 * ACCELERATION * ds[i - 1]))
        v[0] = min(v[0], np.sqrt(v[-1] ** 2 + 2 * ACCELERATION * ds[-1]))
    return (ds / np.maximum(v, 0.5)).sum(), v


def mmss(t):
    return "%d min %02.0f s" % (t // 60, t % 60)


if __name__ == "__main__":
    print("Imola, %.0f m, Abarth 500, adherence supposee %.1f m/s2\n" % (longueur, ADHERENCE))
    print("  %-26s %-12s %-12s %s" % ("portee du plan", "plafond", "temps au tour", "gain"))
    ref = None
    for p, note in [(23, "aujourd'hui"), (40, ""), (60, ""), (100, ""), (None, "sans limite de vue")]:
        t, v = tour(p)
        if ref is None:
            ref = t
        plaf = "%.0f km/h" % vitesse_tenable(p, ADHERENCE, REACTION) if p else "aucun"
        gain = "" if p == 23 else "- %s" % mmss(ref - t)
        print("  %-26s %-12s %-12s %s %s"
              % ("%d m" % p if p else "illimitee", plaf, mmss(t), gain, note))
    print()
    t50, _ = tour(None)
    v50 = np.minimum(v_virage, 50 / 3.6)
    print("  Leur plafond actuel a 50 km/h :      %s" % mmss((ds / v50).sum()))
    print("  Un humain sur leur enregistrement :  2 min 59 s")
