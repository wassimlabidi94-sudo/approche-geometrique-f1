# -*- coding: utf-8 -*-
# MESURE DE L'ADHERENCE REELLE DE LA VOITURE DANS ASSETTO CORSA
#
# A lancer pendant qu'un HUMAIN conduit. Le script ne touche pas aux
# commandes : il ecoute seulement la telemetrie.
#
# Pourquoi un humain et pas l'IA : l'agent pilote selon l'adherence
# qu'on lui a DONNEE (11 m/s2). Il ne depassera donc jamais 11, meme si
# la voiture en encaisse 16 — on mesurerait notre propre reglage. Il
# faut quelqu'un qui aille chercher la limite jusqu'a faire glisser la
# voiture.
#
# Lancer :   python mesurer_adherence.py
# Arreter :  Ctrl+C

import os
import sys
import time
import json
import datetime
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
# le dossier d'installation du pont vers le jeu
GYM = os.path.join(ICI, "..", "..", "..", "Installation", "assetto_corsa_gym")


def charger_client():
    """ouvre la connexion avec le jeu, sans prendre les commandes"""
    sys.path.insert(0, os.path.abspath(GYM))
    sys.path.insert(0, os.path.abspath(os.path.join(GYM, "assetto_corsa_gym")))
    from omegaconf import OmegaConf
    import AssettoCorsaEnv.assettoCorsa as assettoCorsa

    config = OmegaConf.load(os.path.join(GYM, "config.yml"))
    client = assettoCorsa.make_client_only(config.AssettoCorsa)
    # On appelle setup_connection et PAS reset() : reset() remettrait les
    # commandes a zero et pourrait se battre avec le volant du joueur.
    client.setup_connection()
    return client, config


def resume(mesures):
    """des mesures brutes aux trois constantes de reglages.py"""
    if len(mesures) < 50:
        return None
    a_lat = np.abs(np.array([m["a_lat"] for m in mesures]))
    a_long = np.array([m["a_long"] for m in mesures])
    v = np.array([m["v"] for m in mesures])

    # On ne garde que les moments ou la voiture roule vraiment : a l'arret
    # ou au ralenti les accelerations ne veulent rien dire.
    bon = v > 15.0
    if bon.sum() < 50:
        return None
    a_lat, a_long = a_lat[bon], a_long[bon]

    v = v[bon]

    # ATTENTION A L'APPUI AERODYNAMIQUE.
    # Une F3 colle d'autant plus qu'elle va vite : a 250 km/h elle peut
    # encaisser bien plus qu'a 80. Si on prenait le maximum sur tout le
    # tour, on mesurerait l'adherence des lignes droites et l'agent
    # croirait l'avoir aussi dans les virages lents — ou il sortirait.
    # On mesure donc PAR TRANCHE DE VITESSE, et on garde la valeur des
    # virages lents comme reglage, qui est la plus prudente.
    tranches = [(0, 100), (100, 180), (180, 250), (250, 400)]
    par_vitesse = {}
    for bas, haut in tranches:
        dedans = (v * 3.6 >= bas) & (v * 3.6 < haut)
        if dedans.sum() >= 30:
            par_vitesse["%d-%d km/h" % (bas, haut)] = {
                "adherence_laterale": float(np.percentile(a_lat[dedans], 99)),
                "points": int(dedans.sum()),
            }

    # Le 99e centile plutot que le maximum : un seul point aberrant
    # (un trottoir, un choc) suffirait a fausser le maximum.
    lentes = par_vitesse.get("0-100 km/h") or par_vitesse.get("100-180 km/h")
    adherence_reglage = (lentes["adherence_laterale"] if lentes
                         else float(np.percentile(a_lat, 99)))

    return {
        "ADHERENCE_LATERALE": adherence_reglage,
        "ACCELERATION_MAX": float(np.percentile(a_long[a_long > 0], 99))
                            if (a_long > 0).any() else None,
        "FREINAGE_MAX": float(-np.percentile(a_long[a_long < 0], 1))
                        if (a_long < 0).any() else None,
        "adherence_par_vitesse": par_vitesse,
        "adherence_toutes_vitesses": float(np.percentile(a_lat, 99)),
        "vitesse_max_kmh": float(np.max(v) * 3.6),
        "points_utilises": int(bon.sum()),
    }


if __name__ == "__main__":
    print()
    print("  MESURE DE L'ADHERENCE  -  Assetto Corsa")
    print("  " + "-" * 52)
    print("  Le script ne conduit pas : c'est toi qui conduis.")
    print()
    print("  Ce qu'il faut faire, pendant 5 tours environ :")
    print("    - freine le plus tard possible avant les virages")
    print("    - passe les virages le plus vite que tu peux tenir")
    print("    - accelere a fond en sortie")
    print("  Le but est de faire GLISSER la voiture de temps en temps.")
    print("  Si tu roules tranquillement, la mesure sera fausse (trop basse).")
    print()
    print("  Ctrl+C quand tu as fini.")
    print()

    try:
        client, config = charger_client()
    except Exception as e:
        print("  ERREUR : impossible de se connecter au jeu.")
        print("  -> %s" % e)
        print()
        print("  Verifie que :")
        print("    - Assetto Corsa tourne, avec une session en cours")
        print("    - le plugin du projet est actif dans le jeu")
        print("    - config.yml a le bon circuit et la bonne voiture")
        sys.exit(1)

    print("  Connecte. Roule !")
    print()

    mesures = []
    yaw_av, t_av, v_av = None, None, None
    dernier_affichage = time.time()

    try:
        while True:
            tel = client.step_sim()
            if tel is None:
                continue

            t = float(tel.get("currentTime", 0.0))
            yaw = float(tel.get("yaw", 0.0))
            v = float(tel.get("speed", 0.0)) / 3.6      # km/h -> m/s

            if yaw_av is not None and t > t_av:
                dt = t - t_av
                # la voiture tourne : son acceleration laterale vaut
                # vitesse x vitesse de rotation
                d = np.arctan2(np.sin(yaw - yaw_av), np.cos(yaw - yaw_av))
                a_lat = v * (d / dt)
                a_long = (v - v_av) / dt
                # dt minuscule -> division instable, on jette
                if 0.005 < dt < 0.5:
                    mesures.append({"t": t, "v": v,
                                    "a_lat": float(a_lat),
                                    "a_long": float(a_long)})
            yaw_av, t_av, v_av = yaw, t, v

            # un retour toutes les 2 s pour qu'il voie que ca enregistre
            if time.time() - dernier_affichage > 2.0:
                dernier_affichage = time.time()
                r = resume(mesures)
                if r:
                    print("  %6d points | %5.1f km/h | lateral %5.2f m/s2 "
                          "| freinage %5.2f m/s2"
                          % (len(mesures), v * 3.6,
                             r["ADHERENCE_LATERALE"],
                             r["FREINAGE_MAX"] or 0.0))
                else:
                    print("  %6d points  (roule un peu pour demarrer...)"
                          % len(mesures))

    except KeyboardInterrupt:
        print()
        print("  Arret demande.")
    finally:
        try:
            client.close()
        except Exception:
            pass

    r = resume(mesures)
    if not r:
        print()
        print("  Pas assez de donnees exploitables (%d points)." % len(mesures))
        print("  Relance et roule plus longtemps.")
        sys.exit(1)

    dossier = os.path.join(ICI, "..", "..", "mesures")
    os.makedirs(dossier, exist_ok=True)
    quand = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    piste = str(config.AssettoCorsa.track)
    voiture = str(config.AssettoCorsa.car)
    nom = os.path.join(dossier, "adherence_%s_%s_%s.json" % (piste, voiture, quand))

    r["circuit"] = piste
    r["voiture"] = voiture
    r["quand"] = quand
    with open(nom, "w", encoding="utf-8") as f:
        json.dump(r, f, indent=2)

    print()
    print("  " + "=" * 52)
    print("  RESULTAT  -  %s / %s" % (voiture, piste))
    print("  " + "=" * 52)
    print("  %-22s %6.2f   (on avait mis %.1f)"
          % ("ADHERENCE_LATERALE", r["ADHERENCE_LATERALE"], 11.0))
    if r["ACCELERATION_MAX"]:
        print("  %-22s %6.2f   (on avait mis %.1f)"
              % ("ACCELERATION_MAX", r["ACCELERATION_MAX"], 3.5))
    if r["FREINAGE_MAX"]:
        print("  %-22s %6.2f   (on avait mis %.1f)"
              % ("FREINAGE_MAX", r["FREINAGE_MAX"], 10.0))
    print()
    if r["adherence_par_vitesse"]:
        print("  adherence laterale selon la vitesse :")
        for tranche, d in r["adherence_par_vitesse"].items():
            print("    %-14s %6.2f m/s2   (%d points)"
                  % (tranche, d["adherence_laterale"], d["points"]))
        print("  (elle monte avec la vitesse = appui aerodynamique ;")
        print("   on garde la valeur des virages lents pour le reglage)")
        print()

    print("  vitesse max atteinte : %.0f km/h" % r["vitesse_max_kmh"])
    print("  %d points de mesure gardes" % r["points_utilises"])
    print()
    print("  Fichier enregistre :")
    print("    %s" % os.path.abspath(nom))
    print()
    print("  -> Envoie ce fichier a Wassim (ou pousse-le sur le depot).")
    print()
