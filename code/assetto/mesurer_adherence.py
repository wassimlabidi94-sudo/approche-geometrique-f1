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


def trouver_gym():
    """ou est installe assetto_corsa_gym ?

    Chacun l'a range ailleurs sur son disque. On regarde donc dans
    l'ordre : la variable d'environnement ASSETTO_GYM si elle existe,
    puis quelques emplacements habituels autour du depot.
    """
    pistes = []
    if os.environ.get("ASSETTO_GYM"):
        pistes.append(os.environ["ASSETTO_GYM"])
    pistes += [
        os.path.join(ICI, "..", "..", "..", "Installation", "assetto_corsa_gym"),
        os.path.join(ICI, "..", "..", "Installation", "assetto_corsa_gym"),
        os.path.join(ICI, "..", "..", "assetto_corsa_gym"),
        os.path.join(ICI, "..", "..", "..", "assetto_corsa_gym"),
        os.path.join(ICI, "..", "..", "..", "..", "assetto_corsa_gym"),
    ]
    for d in pistes:
        d = os.path.abspath(d)
        if os.path.isdir(os.path.join(d, "assetto_corsa_gym", "AssettoCorsaEnv")):
            return d
    return None


def charger_client():
    """ouvre la connexion avec le jeu, sans prendre les commandes"""
    GYM = trouver_gym()
    if GYM is None:
        raise RuntimeError(
            "dossier assetto_corsa_gym introuvable.\n"
            "  Lance le script en indiquant ou il est, par exemple :\n"
            '    set ASSETTO_GYM=C:\\chemin\\vers\\assetto_corsa_gym\n'
            "    python mesurer_adherence.py")
    print("  gym trouve : %s" % GYM)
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


def verifier_circuit(client, config):
    """compare ce que le JEU a charge avec ce qu'on attend.

    Il existe plusieurs Indianapolis dans Assetto (l'ovale et le circuit
    routier). Si le joueur charge le mauvais, la geometrie ne correspond
    a rien et toute la mesure part a la poubelle sans qu'on le voie.
    """
    attendu_piste = str(config.AssettoCorsa.track)
    attendu_voiture = str(config.AssettoCorsa.car)
    try:
        infos = client.simulation_management.get_static_info()
    except Exception as e:
        print("  (impossible de lire les infos du jeu : %s)" % e)
        return True

    piste = str(infos.get("TrackName", "?"))
    config_piste = str(infos.get("TrackConfiguration", "") or "")
    voiture = str(infos.get("CarModel", "?"))
    print("  Le jeu a charge   : %s%s  /  %s"
          % (piste, ("/" + config_piste) if config_piste else "", voiture))
    print("  config.yml attend : %s  /  %s" % (attendu_piste, attendu_voiture))

    # Le nom ne suffit pas : "indianapolis" peut designer l'ovale ou le
    # circuit routier, qui n'ont rien a voir. On compare donc la LONGUEUR
    # du tour entre ce que le jeu a charge et notre fichier csv.
    sys.path.insert(0, os.path.join(ICI, "..", "simulateur"))
    from circuit import Circuit
    try:
        nous = Circuit(attendu_piste).longueur
    except Exception as e:
        print("  (notre fichier de circuit est introuvable : %s)" % e)
        return True

    try:
        ti = client.simulation_management.get_track_info()
        axe = np.array(ti["fast_lane"])[:, :2]
        pas = np.hypot(np.diff(axe[:, 0]), np.diff(axe[:, 1]))
        jeu = float(pas.sum())
    except Exception as e:
        print("  (impossible de mesurer le circuit du jeu : %s)" % e)
        return True

    ecart = abs(jeu - nous) / max(nous, 1.0)
    print("  Longueur du tour  : %.0f m dans le jeu, %.0f m dans notre fichier"
          % (jeu, nous))

    # La longueur seule ne suffit pas : a Indianapolis, l'ovale (4065 m) et
    # le circuit routier (3925 m) ne different que de 3 %. Ce qui les separe
    # vraiment, c'est le virage le plus serre : 180 m de rayon pour l'ovale,
    # 20 a 60 m des qu'il y a une epingle.
    def rayon_mini_de(points):
        p = np.asarray(points, dtype=float)
        # on reechantillonne tous les metres pour que la courbure ait un sens
        d = np.concatenate([[0.0], np.cumsum(
            np.hypot(np.diff(p[:, 0]), np.diff(p[:, 1])))])
        u = np.arange(0, d[-1], 1.0)
        x = np.interp(u, d, p[:, 0])
        y = np.interp(u, d, p[:, 1])
        # lissage, sinon le bruit du trace donne des rayons absurdes
        k = np.ones(9) / 9.0
        x = np.convolve(x, k, mode="same")
        y = np.convolve(y, k, mode="same")
        x1, y1 = np.gradient(x), np.gradient(y)
        x2, y2 = np.gradient(x1), np.gradient(y1)
        c = np.abs(x1 * y2 - y1 * x2) / np.maximum((x1**2 + y1**2)**1.5, 1e-9)
        c = c[20:-20]                      # on jette les bords du lissage
        # 99e centile de la courbure = le virage le plus serre, sans les
        # points aberrants
        return 1.0 / max(np.percentile(c, 99), 1e-6)

    try:
        r_jeu = rayon_mini_de(axe)
        r_nous = Circuit(attendu_piste).rayon_mini()
        print("  Virage le plus serre : rayon %.0f m dans le jeu, %.0f m "
              "dans notre fichier" % (r_jeu, r_nous))
    except Exception:
        r_jeu, r_nous = None, None

    mauvais_trace = (r_jeu is not None and r_nous is not None
                     and (r_jeu < 0.5 * r_nous or r_jeu > 2.0 * r_nous))

    if ecart > 0.05 or mauvais_trace:
        print()
        print("  ATTENTION : ce n'est pas le meme trace.")
        if ecart > 0.05:
            print("    -> %.0f %% d'ecart sur la longueur du tour."
                  % (100 * ecart))
        if mauvais_trace:
            print("    -> le virage le plus serre ne correspond pas :")
            print("       %.0f m dans le jeu contre %.0f m attendus."
                  % (r_jeu, r_nous))
        print("    -> notre indianapolis_sp est l'OVALE : %.0f m, quatre" % nous)
        print("       virages releves, rayon mini %.0f m, aucune epingle."
              % (r_nous or 180))
        print("       Si tu vois des chicanes ou une epingle, tu as charge")
        print("       le circuit routier. Prends l'ovale.")
        print()
        rep = input("  Continuer quand meme ? (o/N) ").strip().lower()
        return rep.startswith("o")

    def simplifier(x):
        return x.lower().replace("-", "").replace("_", "").replace(" ", "")

    if simplifier(voiture) != simplifier(attendu_voiture):
        print()
        print("  ATTENTION : la voiture du jeu n'est pas celle du config.yml.")
        print("  La mesure ne vaudra que pour %s." % voiture)
        print()
        rep = input("  Continuer quand meme ? (o/N) ").strip().lower()
        return rep.startswith("o")

    print("  Circuit et voiture corrects.")
    return True


def resume(mesures):
    """des mesures brutes aux trois constantes de reglages.py"""
    if len(mesures) < 50:
        return None
    a_lat = np.abs(np.array([m["a_lat"] for m in mesures]))
    a_long = np.array([m["a_long"] for m in mesures])
    v = np.array([m["v"] for m in mesures])

    # On ne garde que les moments ou la voiture roule vraiment : a l'arret
    # ou au ralenti les accelerations ne veulent rien dire.
    #
    # Le plancher etait a 15 m/s (54 km/h), ce qui convenait a une F3. Avec
    # une Abarth 500 une epingle se prend vers 40-50 km/h : on jetait donc
    # pile les points qui nous interessent. 8 m/s = 29 km/h.
    bon = v > 8.0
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
    # Tranches calees sur une voiture de route (l'Abarth 500 plafonne vers
    # 200 km/h). Les anciennes (jusqu'a 400) etaient faites pour la F3 et
    # auraient laisse les trois dernieres vides.
    tranches = [(0, 60), (60, 100), (100, 140), (140, 220)]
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
    # On prend la tranche la plus lente qui existe : les tranches sont
    # rangees dans l'ordre croissant, donc c'est la premiere.
    lentes = list(par_vitesse.values())[0] if par_vitesse else None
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

    print("  Connecte.")
    print()
    if not verifier_circuit(client, config):
        print("  Arret. Corrige le circuit ou la voiture et relance.")
        try:
            client.close()
        except Exception:
            pass
        sys.exit(1)
    print()
    print("  Roule !")
    print()

    mesures = []
    yaw_av, t_av, v_av = None, None, None
    dernier_affichage = time.time()
    champs_montres = False
    recus = 0

    try:
        while True:
            tel = client.step_sim()
            if tel is None:
                continue
            recus += 1

            # Au premier message, on montre ce que le jeu envoie vraiment.
            # Les noms de champs varient d'une version a l'autre du plugin,
            # et sans ca on cherche a l'aveugle quand rien ne s'enregistre.
            if not champs_montres:
                champs_montres = True
                print("  champs recus du jeu : %s"
                      % ", ".join(sorted(tel.keys())[:25]))
                print()

            # On prend l'horloge de la machine et non celle du jeu : si le
            # champ currentTime manque ou reste fige, aucune mesure n'est
            # gardee et on ne comprend pas pourquoi. La telemetrie arrive en
            # temps reel, donc les deux horloges se valent ici.
            t = time.perf_counter()
            yaw = float(tel.get("yaw", 0.0))
            # ATTENTION : le champ "speed" du gym est en METRES PAR SECONDE,
            # pas en km/h (voir ac_env.py, qui fait speed * 3.6 pour
            # afficher des km/h). On l'avait divise par 3.6 : toutes les
            # vitesses et toutes les accelerations etaient 3,6 fois trop
            # petites, et le filtre "v > 15" ne gardait en fait que les
            # points au-dessus de 194 km/h.
            v = float(tel.get("speed", 0.0))            # deja en m/s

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
                    print("  %6d points gardes sur %d messages recus "
                          "| %5.1f km/h  (roule...)"
                          % (len(mesures), recus, v * 3.6))

    except KeyboardInterrupt:
        print()
        print("  Arret demande.")
    finally:
        try:
            client.close()
        except Exception:
            pass

    dossier = os.path.join(ICI, "..", "..", "mesures")
    os.makedirs(dossier, exist_ok=True)
    quand = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    piste = str(config.AssettoCorsa.track)
    voiture = str(config.AssettoCorsa.car)
    base = "%s_%s_%s" % (piste, voiture, quand)
    nom = os.path.join(dossier, "adherence_%s.json" % base)

    # ON ENREGISTRE D'ABORD LES POINTS BRUTS, avant tout calcul.
    # La premiere mesure qu'on a faite ne contenait que le resume : quand on
    # s'est rendu compte qu'une constante etait fausse, il n'y avait plus rien
    # a recalculer et il a fallu redemander un tour a Sullayman. Avec le brut
    # on peut refaire les calculs autant de fois qu'on veut sans rejouer.
    brut = os.path.join(dossier, "points_%s.csv" % base)
    with open(brut, "w", encoding="utf-8") as f:
        f.write("t,v_ms,a_lat,a_long\n")
        for m in mesures:
            f.write("%.4f,%.4f,%.4f,%.4f\n"
                    % (m["t"], m["v"], m["a_lat"], m["a_long"]))
    print()
    print("  points bruts enregistres : %s  (%d lignes)"
          % (os.path.basename(brut), len(mesures)))

    r = resume(mesures)
    if not r:
        print()
        print("  Pas assez de donnees exploitables (%d points)." % len(mesures))
        print("  Le brut est quand meme garde : envoie-le, on regardera.")
        sys.exit(1)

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
