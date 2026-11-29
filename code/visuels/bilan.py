# -*- coding: utf-8 -*-
# Fabrique automatiquement les figures d'un essai :
#   - la courbe d'apprentissage
#   - la trajectoire coloriee par la vitesse
#   - le GIF du tour
# Appele tout seul a la fin de entrainer.py.

import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.animation import FuncAnimation, PillowWriter

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "..", "simulateur"))

import reglages as R
from circuit import Circuit
from voiture import Voiture
from etat import Etat
from recompense import Recompense

PRUNE, VERT, ENCRE = "#6B2D5B", "#16767A", "#2F3437"


def rejouer(agent, nom_circuit, depart=0.0):
    """fait rouler l'agent depuis une position donnee et enregistre tout"""
    c = Circuit(nom_circuit)
    v = Voiture(c)
    e = Etat(c)
    r = Recompense()
    v.reinitialiser(s=depart, vitesse=20)
    hist = []
    pas_max = int(400 / R.DUREE_UN_PAS_PHYSIQUE)
    while v.distance < c.longueur and not v.sortie and len(hist) < pas_max:
        obs = e.calculer(v.s, v.ecart, v.angle, v.vitesse_kmh(), v.rotation)
        action, _ = agent.predict(obs, deterministic=True)
        volant = float(action[0])
        gaz = (float(action[1]) + 1) / 2
        frein = (float(action[2]) + 1) / 2
        s_avant = v.s
        v.avancer(volant, gaz, frein)
        r.calculer(v, s_avant, volant)
        hist.append((v.s, v.ecart, v.distance, v.vitesse_kmh(), volant, frein,
                     r.total, v.temps))
    return c, v, e, hist


def courbe_apprentissage(dossier):
    """trace la note et le taux de reussite au fil des essais"""
    f = os.path.join(dossier, "historique.npz")
    if not os.path.exists(f):
        return
    d = np.load(f)
    notes, dist, piste = d["notes"], d["distances"], d["sur_piste"]
    if len(notes) < 5:
        return

    def moyenne_glissante(v, n=25):
        n = min(n, max(len(v) // 4, 1))
        return np.convolve(v, np.ones(n) / n, mode="valid")

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
    fig.subplots_adjust(left=.06, right=.98, top=.86, bottom=.15, wspace=.25)
    for a, v, titre, lab, col in [
            (axes[0], notes, "La note par essai", "note", PRUNE),
            (axes[1], dist, "Distance parcourue", "metres", VERT),
            (axes[2], 100 * piste, "Essais sans sortie de piste", "%", "#C2185B")]:
        a.plot(v, lw=.6, alpha=.3, color=col)
        m = moyenne_glissante(v)
        a.plot(np.arange(len(m)) + (len(v) - len(m)), m, lw=2, color=col)
        a.set_title(titre, fontsize=11.5, fontweight="bold", loc="left")
        a.set_xlabel("essai"); a.set_ylabel(lab)
        for sp in ("top", "right"): a.spines[sp].set_visible(False)
    fig.suptitle("Courbe d'apprentissage  -  en clair chaque essai, "
                 "en fonce la tendance", fontsize=13, fontweight="bold",
                 x=.06, ha="left", y=.97)
    fig.savefig(os.path.join(dossier, "apprentissage.png"), dpi=150,
                facecolor="white")
    plt.close(fig)


def trajectoire(dossier, c, v, hist, agent=None, nom_circuit=None):
    """la trajectoire depuis la ligne, plus trois autres departs :
    on voit quelles portions du circuit l'agent sait faire."""
    nx, ny = -np.sin(c.cap), np.cos(c.cap)
    bgx, bgy = c.x + nx * c.w / 2, c.y + ny * c.w / 2
    bdx, bdy = c.x - nx * c.w / 2, c.y - ny * c.w / 2

    # on rejoue depuis quatre points repartis sur le circuit
    essais = [(0.0, hist, v)]
    if agent is not None and nom_circuit is not None:
        for frac in (0.25, 0.5, 0.75):
            d = frac * c.longueur
            _, v2, _, h2 = rejouer(agent, nom_circuit, depart=d)
            if len(h2) > 3:
                essais.append((d, h2, v2))

    couleurs = ["#C2185B", "#1565C0", "#16767A", "#B8860B"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14.5, 6.5))
    fig.subplots_adjust(left=.04, right=.97, top=.86, bottom=.11, wspace=.12)
    a1.fill(np.concatenate([bgx, bdx[::-1]]), np.concatenate([bgy, bdy[::-1]]),
            color="#EDE8E0", lw=0)
    a1.plot(bgx, bgy, color="#9A948C", lw=.9); a1.plot(bdx, bdy, color="#9A948C", lw=.9)

    for n, (dep, h, vv) in enumerate(essais):
        d = np.array([x[2] for x in h]) + dep
        ec = np.array([x[1] for x in h])
        i = (d / c.pas).astype(int) % len(c.s)
        px, py = c.x[i] + nx[i] * ec, c.y[i] + ny[i] * ec
        col = couleurs[n % len(couleurs)]
        a1.plot(px, py, color=col, lw=2.6,
                label="depart %4.0f m  ->  %4.0f m parcourus" % (dep, vv.distance))
        a1.plot(px[0], py[0], "o", ms=8, color=col, mec="white", mew=1.4)
        a1.plot(px[-1], py[-1], "X", ms=11, color=col, mec="white", mew=1.2)
    a1.legend(loc="lower left", fontsize=8.5, framealpha=.92)
    a1.set_aspect("equal"); a1.set_xticks([]); a1.set_yticks([])
    for sp in a1.spines.values(): sp.set_visible(False)
    a1.set_title("Ce que l'agent sait faire  -  rond = depart, croix = fin",
                 fontsize=12, fontweight="bold", loc="left", pad=10)

    # le profil de vitesse, pour le depart a la ligne seulement
    d0 = np.array([x[2] for x in hist]); k0 = np.array([x[3] for x in hist])
    ec0 = np.array([x[1] for x in hist])
    a2.plot(d0, k0, color=VERT, lw=1.6)
    a2.fill_between(d0, 0, k0, color=VERT, alpha=.15, lw=0)
    a2.set_xlabel("distance parcourue (m)"); a2.set_ylabel("vitesse (km/h)")
    a2.set_xlim(0, max(d0[-1], 1)); a2.set_ylim(0, max(k0.max() * 1.1, 1))
    for sp in ("top", "right"): a2.spines[sp].set_visible(False)
    etat = ("tour complet en %d:%05.2f" % (int(v.temps // 60), v.temps % 60)
            if not v.sortie else "sortie a %.0f m" % v.distance)
    a2.set_title("Profil de vitesse depuis la ligne  -  %s  -  ecart max %.2f m"
                 % (etat, np.abs(ec0).max()),
                 fontsize=12, fontweight="bold", loc="left", pad=10)
    fig.suptitle("%s  -  agent entraine" % c.nom, fontsize=14.5,
                 fontweight="bold", x=.04, ha="left", y=.955)
    fig.savefig(os.path.join(dossier, "trajectoire.png"), dpi=150, facecolor="white")
    plt.close(fig)


def gif(dossier, c, e, hist, saut=25, zoom=90.0):
    h = hist[::saut]
    if len(h) < 3:
        return
    nx, ny = -np.sin(c.cap), np.cos(c.cap)
    bgx, bgy = c.x + nx * c.w / 2, c.y + ny * c.w / 2
    bdx, bdy = c.x - nx * c.w / 2, c.y - ny * c.w / 2
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 5.2),
                                 gridspec_kw={"width_ratios": [1, 1.25]})
    fig.subplots_adjust(left=.02, right=.98, top=.90, bottom=.03, wspace=.05)
    a1.plot(bgx, bgy, color="#C9C4BC", lw=.9); a1.plot(bdx, bdy, color="#C9C4BC", lw=.9)
    trace, = a1.plot([], [], color=PRUNE, lw=1.6)
    point, = a1.plot([], [], "o", ms=8, color="#C2185B", mec="white", mew=1.4)
    a1.set_aspect("equal"); a1.set_xticks([]); a1.set_yticks([])
    for sp in a1.spines.values(): sp.set_visible(False)
    a1.set_title("le tour - agent entraine", fontsize=11, fontweight="bold", loc="left")
    bg, = a2.plot([], [], color=ENCRE, lw=2.2)
    bd, = a2.plot([], [], color=ENCRE, lw=2.2)
    axe, = a2.plot([], [], color="#B9B2A8", lw=1.0, ls="--")
    regard, = a2.plot([], [], "o", ms=6, color="white", mec="#C2185B", mew=1.8)
    auto, = a2.plot([], [], marker="s", ms=13, color=ENCRE, mec="white", mew=1.6)
    txt = a2.text(.03, .97, "", transform=a2.transAxes, va="top", fontsize=10.5,
                  family="DejaVu Sans Mono",
                  bbox=dict(boxstyle="round,pad=0.5", fc="#FBF3E6", ec="#C9C4BC"))
    a2.set_aspect("equal"); a2.set_xticks([]); a2.set_yticks([])
    for sp in a2.spines.values(): sp.set_edgecolor("#C9C4BC")
    a2.set_title("vue rapprochee - les ronds sont les 7 points regardes",
                 fontsize=11, fontweight="bold", loc="left")
    px_all, py_all = [], []

    def image(n):
        s, ec, dist, kmh, vol, frein, tot, t = h[n]
        i = int(s / c.pas) % len(c.s)
        px, py = c.x[i] + nx[i] * ec, c.y[i] + ny[i] * ec
        px_all.append(px); py_all.append(py)
        trace.set_data(px_all, py_all); point.set_data([px], [py])
        fen = [(i + k) % len(c.s) for k in range(-40, 141)]
        bg.set_data(bgx[fen], bgy[fen]); bd.set_data(bdx[fen], bdy[fen])
        axe.set_data(c.x[fen], c.y[fen])
        j = [(i + dd) % len(c.s) for dd in e.DISTANCES]
        regard.set_data(c.x[j], c.y[j]); auto.set_data([px], [py])
        a2.set_xlim(px - zoom, px + zoom); a2.set_ylim(py - zoom, py + zoom)
        txt.set_text("t      %5.1f s\nvitesse %4.0f km/h\nvolant  %+.2f\n"
                     "frein    %.2f\necart  %+.2f m\nnote   %6.0f"
                     % (t, kmh, vol, frein, ec, tot))
        return trace, point, bg, bd, axe, regard, auto, txt

    anim = FuncAnimation(fig, image, frames=len(h), blit=False, interval=40)
    anim.save(os.path.join(dossier, "tour.gif"), writer=PillowWriter(fps=25), dpi=72)
    plt.close(fig)


def gif_progression(dossier, nom_circuit, images_par_etape=45):
    """un seul gif qui montre l'agent s'ameliorer au fil de l'entrainement.
    On rejoue chaque photo prise pendant l'entrainement, et on empile les traces."""
    import glob
    from stable_baselines3 import PPO

    etapes = sorted(glob.glob(os.path.join(dossier, "etapes", "agent_*.zip")))
    if not etapes:
        return

    c = Circuit(nom_circuit)
    nx, ny = -np.sin(c.cap), np.cos(c.cap)
    bgx, bgy = c.x + nx * c.w / 2, c.y + ny * c.w / 2
    bdx, bdy = c.x - nx * c.w / 2, c.y - ny * c.w / 2

    # on rejoue chaque etape et on garde sa trajectoire
    parcours = []
    for f in etapes:
        pas = int(os.path.basename(f).replace("agent_", "").replace(".zip", ""))
        _, v, _, hist = rejouer(PPO.load(f), nom_circuit)
        if len(hist) < 3:
            continue
        d = np.array([h[2] for h in hist])
        ec = np.array([h[1] for h in hist])
        i = (d / c.pas).astype(int) % len(c.s)
        px, py = c.x[i] + nx[i] * ec, c.y[i] + ny[i] * ec
        n = min(images_par_etape, len(px))
        choix = np.linspace(0, len(px) - 1, n).astype(int)
        parcours.append({"pas": pas, "x": px, "y": py, "choix": choix,
                         "dist": v.distance, "sortie": v.sortie,
                         "temps": v.temps})
    if not parcours:
        return

    fig, a = plt.subplots(figsize=(7.2, 6.4))
    fig.subplots_adjust(left=.02, right=.98, top=.88, bottom=.02)
    a.plot(bgx, bgy, color="#C9C4BC", lw=1.0)
    a.plot(bdx, bdy, color="#C9C4BC", lw=1.0)
    a.set_aspect("equal"); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_visible(False)
    anciennes = [a.plot([], [], color=PRUNE, lw=1.0, alpha=.18)[0]
                 for _ in parcours]
    courante, = a.plot([], [], color="#C2185B", lw=2.4)
    tete, = a.plot([], [], "o", ms=9, color="#C2185B", mec="white", mew=1.5)
    titre = a.set_title("", fontsize=13, fontweight="bold", loc="left", pad=14)

    # une image = (numero d'etape, position dans cette etape)
    plan = [(k, j) for k, p in enumerate(parcours)
            for j in range(len(p["choix"]))]

    def image(n):
        k, j = plan[n]
        p = parcours[k]
        fin = p["choix"][j]
        courante.set_data(p["x"][:fin], p["y"][:fin])
        tete.set_data([p["x"][fin]], [p["y"][fin]])
        for m in range(len(parcours)):
            if m < k:
                anciennes[m].set_data(parcours[m]["x"], parcours[m]["y"])
            else:
                anciennes[m].set_data([], [])
        etat = ("sortie a %.0f m" % p["dist"] if p["sortie"]
                else "tour complet en %d:%05.2f" % (int(p["temps"] // 60),
                                                    p["temps"] % 60))
        titre.set_text("apres %s pas d'entrainement\n%s"
                       % (format(p["pas"], ",").replace(",", " "), etat))
        return courante, tete, titre

    anim = FuncAnimation(fig, image, frames=len(plan), blit=False, interval=45)
    anim.save(os.path.join(dossier, "progression.gif"),
              writer=PillowWriter(fps=22), dpi=70)
    plt.close(fig)


def film_entrainement(dossier, nom_circuit, traces, images_par_essai=22,
                      fichier="entrainement.gif"):
    """le film brut de l'entrainement : les vrais essais, dans l'ordre,
    avec leurs departs au hasard et leurs sorties de piste.

    On ne garde que les essais faits SUR CE circuit : une trace est en
    (s, ecart), donc la dessiner sur un autre circuit n'aurait aucun sens.
    """
    if not traces:
        return
    # les anciennes traces n'ont que 4 champs : on les accepte telles quelles
    traces = [t for t in traces if len(t) < 5 or t[4] == nom_circuit]
    if not traces:
        return
    traces = [t[:4] for t in traces]
    c = Circuit(nom_circuit)
    nx, ny = -np.sin(c.cap), np.cos(c.cap)
    bgx, bgy = c.x + nx * c.w / 2, c.y + ny * c.w / 2
    bdx, bdy = c.x - nx * c.w / 2, c.y - ny * c.w / 2

    prepares = []
    for num, pas, tr, sortie in traces:
        ss = np.array([t[0] for t in tr])
        ee = np.array([t[1] for t in tr])
        i = (ss / c.pas).astype(int) % len(c.s)
        px, py = c.x[i] + nx[i] * ee, c.y[i] + ny[i] * ee
        n = min(images_par_essai, len(px))
        prepares.append({"num": num, "pas": pas, "sortie": sortie,
                         "x": px, "y": py,
                         "choix": np.linspace(0, len(px) - 1, n).astype(int),
                         "duree": len(px) * R.DUREE_UN_PAS_PHYSIQUE})

    fig, a = plt.subplots(figsize=(7.2, 6.6))
    fig.subplots_adjust(left=.02, right=.98, top=.86, bottom=.02)
    a.plot(bgx, bgy, color="#C9C4BC", lw=1.0)
    a.plot(bdx, bdy, color="#C9C4BC", lw=1.0)
    a.set_aspect("equal"); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_visible(False)
    fantome, = a.plot([], [], color=PRUNE, lw=.8, alpha=.12)
    essai, = a.plot([], [], color="#C2185B", lw=2.2)
    tete, = a.plot([], [], "o", ms=9, color="#C2185B", mec="white", mew=1.5)
    depart, = a.plot([], [], "o", ms=7, color=VERT, mec="white", mew=1.3)
    crash, = a.plot([], [], "X", ms=13, color="#B3261E", mec="white", mew=1.4)
    titre = a.set_title("", fontsize=12.5, fontweight="bold", loc="left", pad=14)

    tout_x, tout_y = [], []
    plan = [(k, j) for k, p in enumerate(prepares) for j in range(len(p["choix"]))]

    def image(n):
        k, j = plan[n]
        p = prepares[k]
        fin = p["choix"][j]
        essai.set_data(p["x"][:fin + 1], p["y"][:fin + 1])
        tete.set_data([p["x"][fin]], [p["y"][fin]])
        depart.set_data([p["x"][0]], [p["y"][0]])
        if j == 0:
            # au debut d'un essai, les precedents passent en fond
            if k > 0:
                tout_x.extend(list(prepares[k - 1]["x"]) + [np.nan])
                tout_y.extend(list(prepares[k - 1]["y"]) + [np.nan])
                fantome.set_data(tout_x, tout_y)
            crash.set_data([], [])
        if j == len(p["choix"]) - 1 and p["sortie"]:
            crash.set_data([p["x"][-1]], [p["y"][-1]])
        titre.set_text("essai %d   -   %.0f s   -   %s"
                       % (p["num"], p["duree"],
                          "sortie de piste" if p["sortie"] else "a tenu"))
        return essai, tete, depart, crash, fantome, titre

    anim = FuncAnimation(fig, image, frames=len(plan), blit=False, interval=50)
    anim.save(os.path.join(dossier, fichier),
              writer=PillowWriter(fps=20), dpi=70)
    plt.close(fig)


def faire_bilan(dossier, agent, nom_circuit, traces=None):
    """tout d'un coup, appele a la fin de l'entrainement"""
    print("\n  figures en cours...")
    courbe_apprentissage(dossier)
    print("    apprentissage.png")
    c, v, e, hist = rejouer(agent, nom_circuit)
    if len(hist) < 3:
        print("    (l'agent ne roule pas encore, pas de figure de tour)")
        return
    trajectoire(dossier, c, v, hist, agent, nom_circuit)
    print("    trajectoire.png")
    gif(dossier, c, e, hist)
    print("    tour.gif")
    try:
        gif_progression(dossier, nom_circuit)
        print("    progression.gif")
    except Exception as err:
        print("    (progression.gif a echoue : %s)" % err)
    # un film par circuit : les traces des differents circuits ne peuvent
    # pas etre dessinees ensemble
    for nom in sorted({t[4] for t in (traces or []) if len(t) >= 5}
                      or {nom_circuit}):
        f = ("entrainement.gif" if nom == nom_circuit
             else "entrainement_%s.gif" % nom)
        try:
            film_entrainement(dossier, nom, traces, fichier=f)
            n = len([t for t in (traces or [])
                     if len(t) < 5 or t[4] == nom])
            if n:
                print("    %-28s (%d essais filmes sur %s)" % (f, n, nom))
        except Exception as err:
            print("    (%s a echoue : %s)" % (f, err))
    if v.sortie:
        print("  l'agent est sorti a %.0f m sur %.0f m" % (v.distance, c.longueur))
    else:
        print("  tour complet en %d:%05.2f  (le bot scripte fait 2:41.34)"
              % (int(v.temps // 60), v.temps % 60))
    print("  ecart max %.2f m  (le bot scripte reste a 1.00 m)"
          % max(abs(x[1]) for x in hist))

    # --- epreuve de generalisation : un circuit jamais vu ---
    test = getattr(R, "CIRCUIT_TEST", None)
    if test and test not in (nom_circuit,):
        try:
            ct, vt, _, ht = rejouer(agent, test)
            if vt.sortie:
                resultat = ("sortie a %.0f m sur %.0f m (%.0f %% du tour)"
                            % (vt.distance, ct.longueur,
                               100 * vt.distance / ct.longueur))
            else:
                resultat = ("TOUR COMPLET en %d:%05.2f"
                            % (int(vt.temps // 60), vt.temps % 60))
            print()
            print("  epreuve de generalisation sur %s (jamais vu) :" % test)
            print("    %s" % resultat)
            with open(os.path.join(dossier, "resume.md"), "a",
                      encoding="utf-8") as f:
                f.write("\n## Generalisation — %s (jamais vu a l'entrainement)"
                        "\n\n%s\n" % (test, resultat))
        except Exception as err:
            print("  (epreuve de generalisation impossible : %s)" % err)
