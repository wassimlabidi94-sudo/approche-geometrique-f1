# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "simulateur"))

# Trace la trajectoire d'un pilote et son profil de vitesse.
# PILOTE = "scripte" pour le bot, "ia" pour l'agent entraine.

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

from circuit import Circuit
from voiture import Voiture
from pilote_scripte import PiloteScripte

CIRCUIT = "monza"

c = Circuit(CIRCUIT)
v = Voiture(c)
pilote = PiloteScripte(v)
v.reinitialiser(s=0, vitesse=20)

d_hist, e_hist, v_hist = [], [], []
while v.distance < c.longueur and not v.sortie:
    v.avancer(*pilote.decider())
    d_hist.append(v.distance); e_hist.append(v.ecart); v_hist.append(v.vitesse_kmh())
d_hist = np.array(d_hist); e_hist = np.array(e_hist); v_hist = np.array(v_hist)

# de (distance, ecart) vers des coordonnees x,y
i = (d_hist / c.pas).astype(int) % len(c.s)
nx, ny = -np.sin(c.cap), np.cos(c.cap)
px, py = c.x[i] + nx[i] * e_hist, c.y[i] + ny[i] * e_hist
bgx, bgy = c.x + nx * c.w / 2, c.y + ny * c.w / 2
bdx, bdy = c.x - nx * c.w / 2, c.y - ny * c.w / 2

fig, (a1, a2) = plt.subplots(1, 2, figsize=(14.5, 6.5))
fig.subplots_adjust(left=.04, right=.97, top=.88, bottom=.11, wspace=.12)

a1.fill(np.concatenate([bgx, bdx[::-1]]), np.concatenate([bgy, bdy[::-1]]),
        color="#DED8CF", lw=0)
a1.plot(bgx, bgy, color="#2F3437", lw=1.0)
a1.plot(bdx, bdy, color="#2F3437", lw=1.0)
pts = np.array([px, py]).T.reshape(-1, 1, 2)
seg = np.concatenate([pts[:-1], pts[1:]], axis=1)
lc = LineCollection(seg, cmap="RdYlGn", linewidths=3,
                    norm=plt.Normalize(v_hist.min(), v_hist.max()))
lc.set_array(v_hist[:-1]); a1.add_collection(lc)
cb = fig.colorbar(lc, ax=a1, orientation="horizontal", fraction=.045, pad=.03, aspect=32)
cb.set_label("vitesse (km/h)")
a1.set_aspect("equal"); a1.set_xticks([]); a1.set_yticks([])
for sp in a1.spines.values(): sp.set_visible(False)
a1.set_title("Trajectoire - rouge = lent, vert = rapide",
             fontsize=12, fontweight="bold", loc="left", pad=10)

a2.plot(d_hist, v_hist, color="#16767A", lw=1.6)
a2.fill_between(d_hist, 0, v_hist, color="#16767A", alpha=.15, lw=0)
a2.set_xlabel("distance parcourue (m)"); a2.set_ylabel("vitesse (km/h)")
a2.set_xlim(0, d_hist[-1]); a2.set_ylim(0, v_hist.max() * 1.1)
for sp in ("top", "right"): a2.spines[sp].set_visible(False)
a2.set_title("Profil de vitesse  -  %d:%05.2f au tour"
             % (int(v.temps // 60), v.temps % 60),
             fontsize=12, fontweight="bold", loc="left", pad=10)

fig.suptitle("%s - pilote scripte" % CIRCUIT, fontsize=14.5,
             fontweight="bold", x=.04, ha="left", y=.965)
fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "..", "..", "figures", "tour_" + CIRCUIT + ".png"),
            dpi=160, facecolor="white")
print("temps %.1f s | %.0f a %.0f km/h | ecart max %.2f m"
      % (v.temps, v_hist.min(), v_hist.max(), np.abs(e_hist).max()))
