# -*- coding: utf-8 -*-
# Gere les dossiers d'essais numerotes dans resultats/.
# Chaque essai garde les valeurs des reglages utilisees, et on calcule
# automatiquement ce qui a change par rapport a l'essai precedent.

import os
import glob

ICI = os.path.dirname(os.path.abspath(__file__))
RESULTATS = os.path.abspath(os.path.join(ICI, "..", "..", "resultats"))


def _valeurs():
    """les reglages du moment, sous forme nom -> valeur"""
    import reglages
    return {n: getattr(reglages, n) for n in dir(reglages)
            if n.isupper() and not n.startswith("_")}


def _lire(chemin):
    d = {}
    if os.path.exists(chemin):
        for ligne in open(chemin, encoding="utf-8"):
            if "=" in ligne:
                n, v = ligne.split("=", 1)
                d[n.strip()] = v.strip()
    return d


def _tous_les_essais():
    """tous les dossiers essai_*, quel que soit le circuit"""
    d = {}
    for chemin in glob.glob(os.path.join(RESULTATS, "*", "essai_*")):
        nom = os.path.basename(chemin).replace("essai_", "")
        if nom.isdigit():
            d[int(nom)] = chemin
    return d


def numero_suivant():
    os.makedirs(RESULTATS, exist_ok=True)
    tous = _tous_les_essais()
    return max(tous) + 1 if tous else 1


def dernier_dossier():
    tous = _tous_les_essais()
    if not tous:
        return None, None
    n = max(tous)
    return n, tous[n]


def nouveau_dossier(circuit="divers"):
    """cree resultats/essai_00N, y note les reglages, et renvoie aussi
    la liste de ce qui a change depuis l'essai precedent"""
    n = numero_suivant()
    # un sous-dossier par circuit, mais la numerotation reste globale
    chemin = os.path.join(RESULTATS, circuit, "essai_%03d" % n)
    os.makedirs(chemin, exist_ok=True)

    actuels = _valeurs()
    with open(os.path.join(chemin, "reglages_utilises.txt"), "w",
              encoding="utf-8") as f:
        for k in sorted(actuels):
            f.write("%-26s = %s\n" % (k, actuels[k]))

    # comparaison avec l'essai d'avant
    changements = []
    tous = _tous_les_essais()
    if n - 1 in tous:
        avant = _lire(os.path.join(tous[n - 1], "reglages_utilises.txt"))
        if avant:
            for k in sorted(actuels):
                neuf = str(actuels[k])
                if k in avant and avant[k] != neuf:
                    changements.append((k, avant[k], neuf))
                elif k not in avant:
                    changements.append((k, "(nouveau)", neuf))
    return n, chemin, changements
