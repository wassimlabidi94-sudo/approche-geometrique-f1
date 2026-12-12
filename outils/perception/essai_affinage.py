import sys, os, json, glob, time
import numpy as np, cv2
sys.path.insert(0, '.')
from masques_auto import Camera, Circuit, masque_piste
from recaler_sur_image import affiner
import annoter_auto as aa

SEG = '/home/claude/leur_projet_clone/Code/datasets/segmentation/session_20261123_051954'
SES = '/home/claude/leur_projet_clone/Code/datasets/session_20261123_051954'
cfg = json.load(open('camera_capot_abarth.json')); v = np.array(cfg['vecteur'])
capot = np.load('bord_capot.npy')
cam = Camera.depuis_vecteur(v[:8], bas_capot=capot); cam.portee_max = v[8]
tel, temps, frames = aa.lire_session(SES)
paires = {n: t for n, t, e in aa.appairer(frames, tel, temps)}
cir = Circuit(aa.trouver_circuit('imola'))
cir.altitudes_depuis_tour([t['world_position_x'] for t in tel],
                          [t['world_position_y'] for t in tel],
                          [t['world_position_z'] for t in tel])
lig = np.arange(360)[:, None]; val = ~(lig >= capot[None, :])

def mesure(**kw):
    A = []; B = []
    for f in sorted(glob.glob(os.path.join(SEG, 'masques', '*.png'))):
        n = os.path.basename(f)
        if n not in paires: continue
        t = paires[n]
        img = cv2.imread(os.path.join(SEG, 'images', n))
        vr = (cv2.imread(f, cv2.IMREAD_UNCHANGED) == 1) & val
        pos = np.array([t['world_position_x'], t['world_position_y'], t['world_position_z']])
        m = masque_piste(cir, cam, pos, t['yaw'], t.get('pitch', 0), t.get('roll', 0),
                         (640, 360), elargir=v[9], decaler=v[10])
        m2 = affiner(m, img, **kw)
        for lst, msk in ((A, m.astype(bool) & val), (B, m2.astype(bool) & val)):
            if msk.sum() and vr.sum(): lst.append((vr & msk).sum() / (vr | msk).sum())
    return np.mean(A), np.mean(B)

if __name__ == "__main__":
    for fen in (10, 16, 24):
        a, b = mesure(fenetre=fen)
        print("fenetre %2d px : geometrie %.3f -> affine %.3f" % (fen, a, b))
