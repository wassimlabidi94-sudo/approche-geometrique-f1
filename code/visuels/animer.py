# -*- coding: utf-8 -*-
# Fabrique un GIF d'un tour.
#
# Mets PILOTE = "scripte" pour le bot, ou "ia" pour l'agent entraine
# (il faut alors que resultats/agent.zip existe).

import os
import sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "..", "simulateur"))
sys.path.insert(0, os.path.join(ICI, "..", "ia"))

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

import reglages as R
import essais
from circuit import Circuit
from voiture import Voiture
from recompense import Recompense
from etat import Etat
from pilote_scripte import PiloteScripte

# ============ a regler ============
PILOTE = "scripte"       # "scripte" ou "ia"
CIRCUIT = "monza"
SAUT = 25                # une image sur 25 (sinon le gif est enorme)
ZOOM = 90.0              # demi-largeur de la vue qui suit la voiture
# ==================================

c = Circuit(CIRCUIT)
v = Voiture(c)
r = Recompense()
e = Etat(c)
v.reinitialiser(s=0, vitesse=20)

if PILOTE == "ia":
    from stable_baselines3 import PPO
    numero, dossier = essais.dernier_dossier()
    if dossier is None or not os.path.exists(os.path.join(dossier, "agent.zip")):
        print("aucun agent entraine - lance d'abord entrainer.py")
        sys.exit(1)
    agent = PPO.load(os.path.join(dossier, "agent.zip"))
    print("agent de l'essai %03d charge" % numero)
else:
    pilote = PiloteScripte(v)

# --- on enregistre le tour ---
hist = []
pas_max = int(400 / R.DUREE_UN_PAS_PHYSIQUE)     # securite : 400 s maxi
while v.distance < c.longueur and not v.sortie and len(hist) < pas_max:
    if PILOTE == "ia":
        obs = e.calculer(v.s, v.ecart, v.angle, v.vitesse_kmh(), v.rotation)
        action, _ = agent.predict(obs, deterministic=True)
        volant = float(action[0])
        gaz = (float(action[1]) + 1) / 2
        frein = (float(action[2]) + 1) / 2
    else:
        volant, gaz, frein = pilote.decider()
    s_avant = v.s
    v.avancer(volant, gaz, frein)
    note, fini = r.calculer(v, s_avant, volant)
    hist.append((v.s, v.ecart, v.vitesse_kmh(), volant, frein, r.total, v.temps))
    if fini:
        break

if v.sortie:
    print("SORTIE DE PISTE a %.0f m" % v.distance)
else:
    print("tour complet en %d:%05.2f" % (int(v.temps // 60), v.temps % 60))
print("ecart max %.2f m | note %.0f" % (max(abs(h[1]) for h in hist), r.total))

hist = hist[::SAUT]
print("%d images" % len(hist))

nx, ny = -np.sin(c.cap), np.cos(c.cap)
bgx, bgy = c.x + nx * c.w / 2, c.y + ny * c.w / 2
bdx, bdy = c.x - nx * c.w / 2, c.y - ny * c.w / 2

fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 5.2),
                             gridspec_kw={"width_ratios": [1, 1.25]})
fig.subplots_adjust(left=.02, right=.98, top=.90, bottom=.03, wspace=.05)
a1.plot(bgx, bgy, color="#C9C4BC", lw=.9); a1.plot(bdx, bdy, color="#C9C4BC", lw=.9)
trace, = a1.plot([], [], color="#6B2D5B", lw=1.6)
point, = a1.plot([], [], "o", ms=8, color="#C2185B", mec="white", mew=1.4)
a1.set_aspect("equal"); a1.set_xticks([]); a1.set_yticks([])
for sp in a1.spines.values(): sp.set_visible(False)
a1.set_title("le tour - pilote : %s" % PILOTE, fontsize=11,
             fontweight="bold", loc="left")

bg, = a2.plot([], [], color="#2F3437", lw=2.2)
bd, = a2.plot([], [], color="#2F3437", lw=2.2)
axe, = a2.plot([], [], color="#B9B2A8", lw=1.0, ls="--")
regard, = a2.plot([], [], "o", ms=6, color="white", mec="#C2185B", mew=1.8)
auto, = a2.plot([], [], marker="s", ms=13, color="#2F3437", mec="white", mew=1.6)
txt = a2.text(.03, .97, "", transform=a2.transAxes, va="top", fontsize=10.5,
              family="DejaVu Sans Mono",
              bbox=dict(boxstyle="round,pad=0.5", fc="#FBF3E6", ec="#C9C4BC"))
a2.set_aspect("equal"); a2.set_xticks([]); a2.set_yticks([])
for sp in a2.spines.values(): sp.set_edgecolor("#C9C4BC")
a2.set_title("vue rapprochee - les ronds sont les 7 points regardes",
             fontsize=11, fontweight="bold", loc="left")

px_all, py_all = [], []

def image(n):
    s, ec, kmh, vol, frein, tot, t = hist[n]
    i = int(s / c.pas) % len(c.s)
    px, py = c.x[i] + nx[i] * ec, c.y[i] + ny[i] * ec
    px_all.append(px); py_all.append(py)
    trace.set_data(px_all, py_all); point.set_data([px], [py])
    fen = [(i + k) % len(c.s) for k in range(-40, 141)]
    bg.set_data(bgx[fen], bgy[fen]); bd.set_data(bdx[fen], bdy[fen])
    axe.set_data(c.x[fen], c.y[fen])
    j = [(i + d) % len(c.s) for d in e.DISTANCES]
    regard.set_data(c.x[j], c.y[j]); auto.set_data([px], [py])
    a2.set_xlim(px - ZOOM, px + ZOOM); a2.set_ylim(py - ZOOM, py + ZOOM)
    txt.set_text("t      %5.1f s\nvitesse %4.0f km/h\nvolant  %+.2f\nfrein    %.2f\n"
                 "ecart  %+.2f m\nnote   %6.0f" % (t, kmh, vol, frein, ec, tot))
    return trace, point, bg, bd, axe, regard, auto, txt

anim = FuncAnimation(fig, image, frames=len(hist), blit=False, interval=40)
# le gif va dans le dossier de l'essai s'il y en a un, sinon dans figures/
if PILOTE == "ia":
    nom = os.path.join(dossier, "tour_%s.gif" % CIRCUIT)
else:
    nom = os.path.join(ICI, "..", "..", "figures",
                       "tour_%s_scripte.gif" % CIRCUIT)
anim.save(nom, writer=PillowWriter(fps=25), dpi=72)
print("gif ecrit : %s" % nom)
