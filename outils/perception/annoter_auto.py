# -*- coding: utf-8 -*-
# Annoter automatiquement une session : images + telemetrie -> masques.
#
#   python annoter_auto.py --session <dossier> --circuit <nom> --sortie <dossier>
#
# Le dossier de session est celui que produit le gym : des images, un
# frames.jsonl qui les horodate, et un telemetry.jsonl. Le circuit est le
# nom du fichier de bordures du gym (imola, monza, ks_barcelona-layout_gp...).
#
# En sortie, un masque PNG par image, meme nom, un octet par pixel :
#   0 = hors piste    1 = piste    255 = ignore (capot, bas de l'image)
#
# Le fichier de bordures ne sert qu'ici, pour ecrire les reponses. Le
# reseau entraine dessus ne recoit ensuite qu'une image.

import argparse, bisect, glob, json, os, sys
import numpy as np, cv2

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from masques_auto import Camera, Circuit, masque_piste


def trouver_circuit(nom):
    motif = "**/AssettoCorsaConfigs/tracks/%s.csv" % nom
    for base in ("/home/claude", os.path.expanduser("~"), "."):
        f = glob.glob(os.path.join(base, motif), recursive=True)
        if f:
            return f[0]
    raise SystemExit("fichier de bordures introuvable pour '%s'" % nom)


def lire_session(dossier):
    tel = []
    for ligne in open(os.path.join(dossier, "telemetry.jsonl"), encoding="utf-8"):
        try:
            tel.append(json.loads(ligne))
        except Exception:
            pass
    cle = "timestamp_unix" if "timestamp_unix" in tel[0] else "_received_unix"
    tel.sort(key=lambda t: t[cle])
    temps = [t[cle] for t in tel]

    frames = []
    for ligne in open(os.path.join(dossier, "frames.jsonl"), encoding="utf-8"):
        try:
            frames.append(json.loads(ligne))
        except Exception:
            pass
    return tel, temps, frames


def appairer(frames, tel, temps):
    """a chaque image, la ligne de telemetrie du meme instant"""
    out = []
    for f in frames:
        ts = f.get("telemetry_time") or f.get("camera_time")
        i = min(max(bisect.bisect_left(temps, ts), 0), len(temps) - 1)
        if i > 0 and abs(temps[i - 1] - ts) < abs(temps[i] - ts):
            i -= 1
        out.append((os.path.basename(f["image"]), tel[i], abs(temps[i] - ts)))
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--session", required=True)
    a.add_argument("--circuit", required=True)
    a.add_argument("--sortie", required=True)
    a.add_argument("--camera", default=os.path.join(ICI, "camera_capot_abarth.json"))
    a.add_argument("--capot", default=os.path.join(ICI, "bord_capot.npy"))
    a.add_argument("--ecart-max", type=float, default=0.05,
                   help="on jette une image si sa telemetrie est plus loin que ca, en secondes")
    o = a.parse_args()

    cfg = json.load(open(o.camera, encoding="utf-8"))
    v = np.array(cfg["vecteur"])
    W, Hi = cfg["largeur"], cfg["hauteur_image"]
    capot = np.load(o.capot) if os.path.exists(o.capot) else None
    cam = Camera.depuis_vecteur(v[:8], bas_capot=capot)
    cam.portee_max = v[8]

    tel, temps, frames = lire_session(o.session)
    paires = appairer(frames, tel, temps)
    print("%d images, %d points de telemetrie" % (len(frames), len(tel)))

    cir = Circuit(trouver_circuit(o.circuit))
    xs = [t["world_position_x"] for t in tel]
    ys = [t["world_position_y"] for t in tel]
    zs = [t["world_position_z"] for t in tel]
    cir.altitudes_depuis_tour(xs, ys, zs)
    couvert = np.mean([np.hypot(cir.axe[cir.plus_proche(x, y)][0] - x,
                                cir.axe[cir.plus_proche(x, y)][1] - y) < 25
                       for x, y in zip(xs[::20], ys[::20])])
    print("tour reconnu sur le circuit '%s' : %.0f %% des points proches de l'axe"
          % (o.circuit, 100 * couvert))
    if couvert < 0.8:
        print("ATTENTION : la voiture ne suit pas ce circuit, mauvais nom ?")

    os.makedirs(o.sortie, exist_ok=True)
    faits = jetes = 0
    for nom, t, ecart in paires:
        if ecart > o.ecart_max:
            jetes += 1
            continue
        pos = np.array([t["world_position_x"], t["world_position_y"], t["world_position_z"]])
        m = masque_piste(cir, cam, pos, t["yaw"], t.get("pitch", 0.0),
                         t.get("roll", 0.0), (W, Hi), elargir=v[9], decaler=v[10])
        if capot is not None:                      # le capot : ni piste ni fond
            lignes = np.arange(Hi)[:, None]
            m[lignes >= np.asarray(capot)[None, :]] = 255
        cv2.imwrite(os.path.join(o.sortie, nom), m)
        faits += 1
    print("%d masques ecrits dans %s" % (faits, o.sortie))
    if jetes:
        print("%d images jetees : telemetrie trop eloignee" % jetes)


if __name__ == "__main__":
    main()
