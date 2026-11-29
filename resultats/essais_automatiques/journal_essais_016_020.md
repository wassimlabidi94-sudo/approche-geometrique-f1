

## ESSAI 016 — essais de 80 s au lieu de 240 (plus de tentatives par lecon)  (essai_018, 36 min)

reglages : `DUREE_MAX_ESSAI=80.0   NOMBRE_DECISIONS_ENTRAINEMENT=2_000_000   AFFICHER_TOUS_LES=40   REPRENDRE_DE="indianapolis_sp/essai_015/agent.zip"`

| agent | indy piste | indy dist | indy tour | monza piste | monza dist | monza max | %% tour |
|---|---|---|---|---|---|---|---|
| 00250000 | 100% | 11160 m | 1:22.90 | 0% | 621 m | 1441 m | 10.7% |
| 00500000 | 0% | 5426 m | 1:21.60 | 0% | 720 m | 1708 m | 12.4% |
| 00750000 | 0% | 3828 m | 1:32.80 | 0% | 697 m | 2227 m | 12.0% |
| 01000000 | 100% | 11144 m | 1:22.90 | 0% | 780 m | 1684 m | 13.5% |
| 01250000 | 100% | 10809 m | 1:26.00 | 0% | 716 m | 2087 m | 12.4% |
| 01500000 | 0% | 5761 m | 1:22.80 | 0% | 969 m | 1669 m | 16.7% |
| 01750000 | 0% | 3243 m | 1:20.80 | 0% | 720 m | 1496 m | 12.4% |
| 02000000 | 0% | 4347 m | 1:21.50 | 0% | 546 m | 1346 m | 9.4% |
| MEILLEUR | 100% | 11324 m | 1:22.10 | 0% | 983 m | 2314 m | 17.0% |
| FINAL | 0% | 4592 m | 1:19.30 | 0% | 791 m | 1495 m | 13.7% |

- **indy le plus fiable** : MEILLEUR (100%, 11324 m)
- **monza le plus loin** : MEILLEUR (983 m moyen, 2314 m max)
- **plus rapide a 100%** : MEILLEUR (1:22.10)


## ESSAI 017 — essais de 40 s (on pousse le levier du 016)  (essai_019, 0 min)

reglages : `DUREE_MAX_ESSAI=40.0   NOMBRE_DECISIONS_ENTRAINEMENT=2_000_000   AFFICHER_TOUS_LES=40   REPRENDRE_DE="indianapolis_sp/essai_015/agent.zip"`

| agent | indy piste | indy dist | indy tour | monza piste | monza dist | monza max | %% tour |
|---|---|---|---|---|---|---|---|
| MEILLEUR | 100% | 10707 m | 1:27.70 | 0% | 624 m | 1522 m | 10.8% |

- **indy le plus fiable** : MEILLEUR (100%, 10707 m)
- **monza le plus loin** : MEILLEUR (624 m moyen, 1522 m max)
- **plus rapide a 100%** : MEILLEUR (1:27.70)


## ESSAI 017 — essais de 40 s (on pousse le levier du 016)  (essai_019, 34 min)

reglages : `DUREE_MAX_ESSAI=40.0   NOMBRE_DECISIONS_ENTRAINEMENT=2_000_000   AFFICHER_TOUS_LES=40   REPRENDRE_DE="indianapolis_sp/essai_015/agent.zip"`

| agent | indy piste | indy dist | indy tour | monza piste | monza dist | monza max | %% tour |
|---|---|---|---|---|---|---|---|
| 00250000 | 0% | 7163 m | 1:15.30 | 0% | 846 m | 1635 m | 14.6% |
| 00500000 | 0% | 10335 m | 1:18.60 | 0% | 413 m | 1189 m | 7.1% |
| 00750000 | 100% | 10720 m | 1:27.40 | 0% | 811 m | 1880 m | 14.0% |
| 01000000 | 100% | 10131 m | 1:34.60 | 0% | 690 m | 1677 m | 11.9% |
| 01250000 | 100% | 9471 m | 1:39.70 | 0% | 647 m | 2222 m | 11.2% |
| 01500000 | 100% | 9401 m | 1:41.30 | 0% | 1002 m | 2244 m | 17.3% |
| 01750000 | 100% | 9588 m | 1:39.30 | 0% | 941 m | 2294 m | 16.3% |
| 02000000 | 100% | 9636 m | 1:38.80 | 0% | 1290 m | 2311 m | 22.3% |
| MEILLEUR | 100% | 9693 m | 1:38.50 | 0% | 1090 m | 2095 m | 18.8% |
| FINAL | 100% | 9648 m | 1:38.80 | 0% | 725 m | 2260 m | 12.5% |

- **indy le plus fiable** : 00750000 (100%, 10720 m)
- **monza le plus loin** : 02000000 (1290 m moyen, 2311 m max)
- **plus rapide a 100%** : 00750000 (1:27.40)


## ESSAI 018 — 40 s + malus de sortie ramene a 5 (rebalance le bareme raccourci)  (essai_020, 35 min)

reglages : `DUREE_MAX_ESSAI=40.0   MALUS_SORTIE=5.0   NOMBRE_DECISIONS_ENTRAINEMENT=2_000_000   AFFICHER_TOUS_LES=40   REPRENDRE_DE="indianapolis_sp/essai_015/agent.zip"`

| agent | indy piste | indy dist | indy tour | monza piste | monza dist | monza max | %% tour |
|---|---|---|---|---|---|---|---|
| 00250000 | 0% | 6030 m | 1:24.20 | 0% | 589 m | 1289 m | 10.2% |
| 00500000 | 0% | 2812 m |    -    | 0% | 632 m | 1468 m | 10.9% |
| 00750000 | 0% | 2129 m |    -    | 0% | 592 m | 1184 m | 10.2% |
| 01000000 | 0% | 3212 m | 1:23.60 | 0% | 622 m | 997 m | 10.8% |
| 01250000 | 0% | 4502 m | 1:23.70 | 0% | 569 m | 955 m | 9.8% |
| 01500000 | 0% | 2690 m |    -    | 0% | 463 m | 1087 m | 8.0% |
| 01750000 | 0% | 3450 m | 1:20.00 | 0% | 647 m | 1664 m | 11.2% |
| 02000000 | 0% | 2960 m |    -    | 0% | 752 m | 1581 m | 13.0% |
| MEILLEUR | 100% | 11182 m | 1:22.00 | 0% | 578 m | 1508 m | 10.0% |
| FINAL | 0% | 2691 m |    -    | 0% | 509 m | 1277 m | 8.8% |

- **indy le plus fiable** : MEILLEUR (100%, 11182 m)
- **monza le plus loin** : 02000000 (752 m moyen, 1581 m max)
- **plus rapide a 100%** : MEILLEUR (1:22.00)


## ESSAI 019 — on prolonge la config du 017 (meilleur Monza) de 2M pas de plus  (essai_021, 34 min)

reglages : `DUREE_MAX_ESSAI=40.0   MALUS_SORTIE=30.0   NOMBRE_DECISIONS_ENTRAINEMENT=2_000_000   AFFICHER_TOUS_LES=40   REPRENDRE_DE="indianapolis_sp/essai_019/etapes/agent_02000000.zip"`

| agent | indy piste | indy dist | indy tour | monza piste | monza dist | monza max | %% tour |
|---|---|---|---|---|---|---|---|
| 00250000 | 100% | 10381 m | 1:31.70 | 0% | 971 m | 2605 m | 16.8% |
| 00500000 | 100% | 11319 m | 1:23.60 | 0% | 581 m | 997 m | 10.0% |
| 00750000 | 100% | 11629 m | 1:21.20 | 0% | 676 m | 1077 m | 11.7% |
| 01000000 | 100% | 11777 m | 1:20.00 | 0% | 774 m | 1304 m | 13.4% |
| 01250000 | 100% | 11049 m | 1:25.30 | 0% | 989 m | 2111 m | 17.1% |
| 01500000 | 100% | 10935 m | 1:26.40 | 0% | 672 m | 1412 m | 11.6% |
| 01750000 | 100% | 10941 m | 1:26.10 | 0% | 1464 m | 3506 m | 25.3% |
| 02000000 | 100% | 11496 m | 1:21.90 | 0% | 1008 m | 2220 m | 17.4% |
| MEILLEUR | 100% | 10904 m | 1:27.10 | 0% | 1210 m | 2611 m | 20.9% |
| FINAL | 100% | 11512 m | 1:21.80 | 0% | 1170 m | 2372 m | 20.2% |

- **indy le plus fiable** : 01000000 (100%, 11777 m)
- **monza le plus loin** : 01750000 (1464 m moyen, 3506 m max)
- **plus rapide a 100%** : 01000000 (1:20.00)


## ESSAI 020 — on prolonge encore, depuis le meilleur agent Monza du 019  (essai_022, 32 min)

reglages : `DUREE_MAX_ESSAI=40.0   MALUS_SORTIE=30.0   NOMBRE_DECISIONS_ENTRAINEMENT=2_000_000   AFFICHER_TOUS_LES=40   REPRENDRE_DE="indianapolis_sp/essai_021/etapes/agent_01750000.zip"`

| agent | indy piste | indy dist | indy tour | monza piste | monza dist | monza max | %% tour |
|---|---|---|---|---|---|---|---|
| 00250000 | 100% | 10963 m | 1:26.60 | 0% | 1261 m | 3697 m | 21.8% |
| 00500000 | 100% | 11258 m | 1:23.40 | 0% | 1879 m | 3857 m | 32.5% |
| 00750000 | 58% | 10973 m | 1:15.30 | 0% | 799 m | 3321 m | 13.8% |
| 01000000 | 0% | 4212 m | 1:22.20 | 0% | 1031 m | 3745 m | 17.8% |
| 01250000 | 0% | 2723 m |    -    | 0% | 643 m | 3650 m | 11.1% |
| 01500000 | 0% | 2173 m |    -    | 0% | 972 m | 1992 m | 16.8% |
| 01750000 | 0% | 2185 m |    -    | 0% | 1399 m | 3382 m | 24.2% |
| 02000000 | 0% | 1784 m |    -    | 0% | 1351 m | 3754 m | 23.3% |
| MEILLEUR | 0% | 5161 m | 1:20.10 | 0% | 1251 m | 3825 m | 21.6% |
| FINAL | 0% | 1961 m |    -    | 0% | 1909 m | 3846 m | 33.0% |

- **indy le plus fiable** : 00500000 (100%, 11258 m)
- **monza le plus loin** : FINAL (1909 m moyen, 3846 m max)
- **plus rapide a 100%** : 00500000 (1:23.40)
