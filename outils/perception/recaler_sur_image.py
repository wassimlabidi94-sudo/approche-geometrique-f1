# -*- coding: utf-8 -*-
# Recoller le contour calcule sur le vrai bord visible dans l'image.
#
# POURQUOI
#
# Le masque calcule par la seule geometrie tombe a quelques pixels du bord
# reel : un petit defaut de calage, une bosse, un mouvement de caisse. A
# l'oeil ca se voit tout de suite, et un reseau entraine dessus
# apprendrait ce decalage.
#
# COMMENT
#
# On a d'abord essaye de glisser vers le contraste le plus fort. Ca marche
# mal : le plus fort contraste d'une ligne d'image, c'est souvent la ligne
# blanche peinte AU MILIEU de la piste, ou l'ombre d'un arbre.
#
# Ce qui marche : se servir du masque geometrique pour apprendre, sur
# CHAQUE image, a quoi ressemble la piste et a quoi ressemble le reste.
# On prend les couleurs bien a l'interieur du masque et celles bien a
# l'exterieur, on en fait deux modeles, et on redessine la frontiere la ou
# la couleur bascule vraiment d'un modele a l'autre. Personne n'a rien
# annote : c'est la geometrie qui sert de premiere intuition, et l'image
# qui tranche.

import numpy as np
import cv2


def _modeles_couleur(image, masque, marge=9):
    """apprend la couleur de la piste et celle du reste, sur cette image"""
    noyau = np.ones((marge, marge), np.uint8)
    dedans = cv2.erode(masque, noyau)
    dehors = cv2.dilate(masque, noyau) ^ masque
    if dedans.sum() < 200 or dehors.sum() < 200:
        return None
    lab = cv2.cvtColor(cv2.GaussianBlur(image, (5, 5), 0), cv2.COLOR_BGR2Lab)
    lab = lab.astype(np.float32)
    out = []
    for m in (dedans, dehors):
        p = lab[m.astype(bool)]
        out.append((p.mean(0), p.var(0) + 25.0))
    return lab, out[0], out[1]


def _carte_appartenance(lab, piste, reste):
    """positif = ressemble a la piste, negatif = ressemble au reste"""
    (mp, vp), (mr, vr) = piste, reste
    dp = ((lab - mp) ** 2 / vp).sum(2) + np.log(vp).sum()
    dr = ((lab - mr) ** 2 / vr).sum(2) + np.log(vr).sum()
    return dr - dp


def bords_par_ligne(masque):
    H, W = masque.shape
    g = np.full(H, -1); d = np.full(H, -1)
    for y in range(H):
        ou = np.flatnonzero(masque[y])
        if len(ou):
            g[y], d[y] = ou[0], ou[-1]
    return g, d


def _bascule(carte, y, depart, sens, fenetre):
    """depuis le bord calcule, on avance jusqu'a ce que la couleur change"""
    W = carte.shape[1]
    meilleur, score = depart, None
    for k in range(-fenetre, fenetre + 1):
        c = depart + k
        if not (1 <= c < W - 1):
            continue
        # une vraie frontiere : piste d'un cote, pas piste de l'autre
        interieur = carte[y, c - sens] if 0 <= c - sens < W else 0
        exterieur = carte[y, c + sens] if 0 <= c + sens < W else 0
        s = interieur - exterieur - 0.08 * abs(k)
        if score is None or s > score:
            score, meilleur = s, c
    return meilleur


def _lisser(colonne, valides, n=21):
    c = colonne.astype(np.float32).copy()
    idx = np.flatnonzero(valides)
    if len(idx) < 5:
        return c
    v = c[idx]
    k = min(n, len(v) // 2 * 2 + 1)
    if k >= 3:
        v = cv2.GaussianBlur(v.reshape(-1, 1), (1, k), 0).ravel()
    c[idx] = v
    return c


def affiner(masque, image, fenetre=16, lissage=15, deplacement_max=22):
    H, W = masque.shape
    g, d = bords_par_ligne(masque)
    valides = (g >= 0) & (d > g + 4)
    if valides.sum() < 5:
        return masque
    mod = _modeles_couleur(image, masque)
    if mod is None:
        return masque
    lab, piste, reste = mod
    carte = _carte_appartenance(lab, piste, reste)

    g2, d2 = g.astype(float), d.astype(float)
    for y in np.flatnonzero(valides):
        g2[y] = _bascule(carte, y, int(g[y]), -1, fenetre)
        d2[y] = _bascule(carte, y, int(d[y]), +1, fenetre)
    g2 = _lisser(g2, valides, lissage)
    d2 = _lisser(d2, valides, lissage)
    g2 = np.where(np.abs(g2 - g) > deplacement_max, g, g2)
    d2 = np.where(np.abs(d2 - d) > deplacement_max, d, d2)

    neuf = np.zeros_like(masque)
    for y in np.flatnonzero(valides):
        a, b = int(round(g2[y])), int(round(d2[y]))
        if b > a:
            neuf[y, max(0, a):min(W, b + 1)] = 1
    return neuf
