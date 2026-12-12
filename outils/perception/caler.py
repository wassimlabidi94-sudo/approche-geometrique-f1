# -*- coding: utf-8 -*-
# Cale la camera sur des images deja annotees, puis mesure sur d'autres.
import os, sys, glob, json
import numpy as np, pandas as pd, cv2
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from masques_auto import Camera, Circuit, masque_piste, recouvrement

SEG = "/home/claude/leur_projet_clone/Code/datasets/segmentation/session_20261123_045440"
APP = "/home/claude/projection/appairage.csv"
CSV = glob.glob('/home/claude/**/AssettoCorsaConfigs/tracks/imola.csv', recursive=True)[0]
W, H = 640, 360

app = pd.read_csv(APP)
cir = Circuit(CSV)
cir.altitudes_depuis_tour(app.x.values, app.y.values, app.z.values)
print("altitude relevee : %.1f a %.1f m" % (cir.altitudes.min(), cir.altitudes.max()))

# Ou s'arrete la vue. Le capot cache le bas de l'image et son bord est
# courbe, donc on releve la limite colonne par colonne sur l'ensemble des
# masques annotes : pour chaque colonne, la ligne la plus basse ou de la
# piste a deja ete vue.
BAS = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "bord_capot.npy"))
print("bord du capot : ligne %d aux bords, %d au centre" % (BAS[5], BAS[W // 2]))


def charger(pas, dec):
    jeu = []
    for i in range(dec, len(app), pas):
        l = app.iloc[i]
        m = cv2.imread(os.path.join(SEG, "masques", l.image), cv2.IMREAD_UNCHANGED)
        if m is None:
            continue
        jeu.append((np.array([l.x, l.y, l.z]), float(l.yaw), float(l.pitch),
                    float(l.roll), (m == 1).astype(np.uint8), l.image))
    return jeu


def score(v, jeu):
    if not (-3 < v[0] < 6 and 0.1 < v[1] < 4 and 100 < v[3] < 3000
            and 30 < v[8] < 400 and 0.6 < v[9] < 1.6 and -3 < v[10] < 3):
        return 1.0
    cam = Camera.depuis_vecteur(v[:8], bas_capot=BAS)
    cam.portee_max = v[8]
    return 1 - np.mean([recouvrement(masque_piste(cir, cam, p, y, t, r,
                                                  (W, H), elargir=v[9],
                                                  decaler=v[10]), vr)
                        for p, y, t, r, vr, _ in jeu])


if __name__ == "__main__":
    cal, ctl = charger(10, 0), charger(10, 5)
    print("calage %d images, controle %d images" % (len(cal), len(ctl)))

    meilleur, mv = None, 9.0
    for avance in (0.0, 1.5, 3.0):
        for hauteur in (0.6, 0.9, 1.2):
            for tangage in np.radians([-8, -4, 0, 4]):
                for fov in (40, 55, 70, 90):
                    v = [avance, hauteur, tangage, (W / 2) / np.tan(np.radians(fov) / 2),
                         W / 2, H / 2, 1.0, 1.0, 120.0, 1.0, 0.0]
                    s = score(v, cal)
                    if s < mv:
                        mv, meilleur = s, v
    print("grossier : %.3f" % (1 - mv))

    v = meilleur
    for tour in range(3):
        r = minimize(score, v, args=(cal,), method="Nelder-Mead",
                     options=dict(maxiter=3000, maxfev=4000, xatol=1e-4, fatol=1e-6))
        v = r.x
        print("  tour %d : calage %.3f" % (tour + 1, 1 - r.fun))
    print("RESULTAT  calage %.3f   controle %.3f" % (1 - score(v, cal), 1 - score(v, ctl)))
    cam = Camera.depuis_vecteur(v[:8], bas_capot=BAS)
    cam.portee_max = v[8]
    print("  portee retenue %.0f m" % cam.portee_max)
    print("  avance %.2f m | hauteur %.2f m | tangage %.2f deg | champ %.1f deg"
          % (cam.avance, cam.hauteur, np.degrees(cam.tangage),
             2 * np.degrees(np.arctan((W / 2) / cam.foc))))
    print("  centre (%.0f, %.0f) | coef tangage %.2f | coef roulis %.2f"
          % (cam.cx, cam.cy, cam.coef_tangage, cam.coef_roulis))
    print("  bordures elargies x%.3f, decalees de %+.2f m" % (v[9], v[10]))
    json.dump(dict(vecteur=list(map(float, v)), largeur=W, hauteur_image=H),
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "camera_capot_abarth.json"), "w"), indent=1)
