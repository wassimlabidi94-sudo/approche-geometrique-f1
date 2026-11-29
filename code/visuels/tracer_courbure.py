# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "simulateur"))

# Trace un circuit colorie selon sa courbure, et le profil de courbure.

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from circuit import Circuit

CIRCUIT = "monza"

c = Circuit(CIRCUIT)
print("%s : %.0f m, rayon mini %.0f m, largeur %.1f a %.1f m"
      % (c.nom, c.longueur, c.rayon_mini(), c.w.min(), c.w.max()))

fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 6))
n = a1.scatter(c.x, c.y, c=np.abs(c.k), s=6, cmap="plasma_r",
               vmin=0, vmax=np.percentile(np.abs(c.k), 99))
plt.colorbar(n, ax=a1, label="courbure (1/rayon)")
a1.set_aspect("equal"); a1.set_xticks([]); a1.set_yticks([])
a1.set_title(CIRCUIT + " - colorie selon la courbure")

a2.plot(c.s, np.abs(c.k), lw=1)
a2.set_xlabel("distance le long du circuit (m)")
a2.set_ylabel("courbure")
a2.set_title("profil de courbure")

plt.tight_layout()
plt.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "..", "..", "figures", "courbure_" + CIRCUIT + ".png"), dpi=130)
print("figure enregistree")
