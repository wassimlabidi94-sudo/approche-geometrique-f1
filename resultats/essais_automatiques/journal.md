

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


## ESSAI 021 — chainage depuis le polyvalent du 020, 500k pas (le point utile)  (essai_023, 10 min)

reglages : `DUREE_MAX_ESSAI=40.0   MALUS_SORTIE=30.0   NOMBRE_DECISIONS_ENTRAINEMENT=500_000   AFFICHER_TOUS_LES=40   REPRENDRE_DE="indianapolis_sp/essai_022/etapes/agent_00500000.zip"`

| agent | indy piste | indy dist | indy tour | monza piste | monza dist | monza max | %% tour |
|---|---|---|---|---|---|---|---|
| 00062500 | 100% | 11651 m | 1:20.80 | 0% | 1864 m | 3749 m | 32.2% |
| 00125000 | 100% | 11754 m | 1:18.70 | 0% | 1411 m | 3617 m | 24.4% |
| 00187500 | 100% | 11864 m | 1:17.60 | 0% | 1048 m | 2924 m | 18.1% |
| 00250000 | 100% | 11842 m | 1:17.90 | 0% | 1317 m | 3479 m | 22.8% |
| 00312500 | 0% | 7856 m | 1:16.00 | 0% | 2048 m | 3425 m | 35.4% |
| 00375000 | 0% | 5898 m | 1:21.50 | 0% | 1473 m | 3419 m | 25.5% |
| 00437500 | 0% | 3574 m | 1:24.10 | 0% | 1096 m | 3315 m | 18.9% |
| 00500000 | 0% | 3274 m | 1:29.70 | 0% | 1254 m | 3768 m | 21.7% |
| MEILLEUR | 0% | 3742 m | 1:27.80 | 0% | 936 m | 3718 m | 16.2% |
| FINAL | 0% | 3455 m | 1:31.20 | 0% | 977 m | 3037 m | 16.9% |

- **indy le plus fiable** : 00187500 (100%, 11864 m)
- **monza le plus loin** : 00312500 (2048 m moyen, 3425 m max)
- **plus rapide a 100%** : 00187500 (1:17.60)


## ESSAI 022 — chainage depuis le meilleur Monza du 021 (00312500)  (essai_024, 9 min)

reglages : `DUREE_MAX_ESSAI=40.0   MALUS_SORTIE=30.0   NOMBRE_DECISIONS_ENTRAINEMENT=500_000   AFFICHER_TOUS_LES=40   REPRENDRE_DE="indianapolis_sp/essai_023/etapes/agent_00312500.zip"`

| agent | indy piste | indy dist | indy tour | monza piste | monza dist | monza max | %% tour |
|---|---|---|---|---|---|---|---|
| 00062500 | 0% | 3224 m | 1:27.70 | 0% | 1007 m | 3512 m | 17.4% |
| 00125000 | 0% | 4408 m | 1:19.50 | 0% | 1464 m | 3740 m | 25.3% |
| 00187500 | 0% | 5702 m | 1:21.70 | 0% | 1509 m | 3175 m | 26.1% |
| 00250000 | 0% | 4949 m | 1:24.10 | 0% | 1173 m | 4060 m | 20.3% |
| 00312500 | 0% | 4308 m | 1:19.20 | 8% | 1293 m | 3775 m | 22.3% |
| 00375000 | 0% | 3753 m | 1:20.30 | 0% | 1711 m | 3728 m | 29.6% |
| 00437500 | 0% | 3205 m | 1:24.50 | 0% | 1389 m | 3901 m | 24.0% |
| 00500000 | 0% | 2745 m | 1:30.00 | 0% | 1730 m | 4157 m | 29.9% |
| MEILLEUR | 0% | 5862 m | 1:15.60 | 0% | 1076 m | 3765 m | 18.6% |
| FINAL | 0% | 2957 m |    -    | 17% | 1412 m | 4369 m | 24.4% |

- **indy le plus fiable** : MEILLEUR (0%, 5862 m)
- **monza le plus loin** : 00500000 (1730 m moyen, 4157 m max)


## ESSAI 023 — chainage depuis 021/00187500 (100% indy + 1:17.50), tranche de 250k  (essai_025, 5 min)

reglages : `DUREE_MAX_ESSAI=40.0   MALUS_SORTIE=30.0   NOMBRE_DECISIONS_ENTRAINEMENT=250_000   AFFICHER_TOUS_LES=40   REPRENDRE_DE="indianapolis_sp/essai_023/etapes/agent_00187500.zip"`

| agent | indy piste | indy dist | indy tour | monza piste | monza dist | monza max | %% tour |
|---|---|---|---|---|---|---|---|
| 00031250 | 0% | 6798 m | 1:15.40 | 0% | 869 m | 3413 m | 15.0% |
| 00062500 | 100% | 12199 m | 1:16.00 | 0% | 1687 m | 3628 m | 29.2% |
| 00093750 | 0% | 6431 m | 1:15.20 | 0% | 1136 m | 3153 m | 19.6% |
| 00125000 | 0% | 3948 m | 1:20.10 | 0% | 1557 m | 3710 m | 26.9% |
| 00156250 | 0% | 3282 m | 1:25.10 | 0% | 1267 m | 3383 m | 21.9% |
| 00187500 | 0% | 3445 m | 1:25.00 | 0% | 1109 m | 3073 m | 19.2% |
| 00218750 | 0% | 3082 m |    -    | 0% | 1263 m | 3426 m | 21.8% |
| 00250000 | 0% | 4525 m | 1:20.90 | 0% | 2131 m | 4533 m | 36.8% |
| MEILLEUR | 0% | 5897 m | 1:21.60 | 0% | 1739 m | 3645 m | 30.1% |
| FINAL | 0% | 4623 m | 1:20.70 | 0% | 1784 m | 4481 m | 30.8% |

- **indy le plus fiable** : 00062500 (100%, 12199 m)
- **monza le plus loin** : 00250000 (2131 m moyen, 4533 m max)
- **plus rapide a 100%** : 00062500 (1:16.00)


## ESSAI 024 — chainage depuis 023/00062500 (1:16.00), tranche de 100k  (essai_026, 2 min)

reglages : `DUREE_MAX_ESSAI=40.0   MALUS_SORTIE=30.0   NOMBRE_DECISIONS_ENTRAINEMENT=100_000   AFFICHER_TOUS_LES=40   REPRENDRE_DE="indianapolis_sp/essai_025/agent.zip"`

| agent | indy piste | indy dist | indy tour | monza piste | monza dist | monza max | %% tour |
|---|---|---|---|---|---|---|---|
| 00012500 | 0% | 5665 m | 1:19.90 | 0% | 1448 m | 3544 m | 25.0% |
| 00025000 | 0% | 4360 m | 1:19.20 | 0% | 1577 m | 3673 m | 27.2% |
| 00037500 | 0% | 5689 m | 1:20.20 | 0% | 923 m | 3749 m | 15.9% |
| 00050000 | 0% | 6030 m | 1:23.30 | 0% | 1293 m | 3838 m | 22.3% |
| 00062500 | 0% | 5833 m | 1:20.00 | 0% | 1406 m | 3317 m | 24.3% |
| 00075000 | 0% | 5181 m | 1:21.20 | 0% | 969 m | 3103 m | 16.7% |
| 00087500 | 0% | 4039 m | 1:21.20 | 0% | 1063 m | 3140 m | 18.4% |
| 00100000 | 0% | 3762 m | 1:24.00 | 0% | 1197 m | 3342 m | 20.7% |
| MEILLEUR | 0% | 4329 m | 1:22.80 | 0% | 508 m | 2276 m | 8.8% |
| FINAL | 0% | 3467 m | 1:19.10 | 0% | 947 m | 3758 m | 16.4% |

- **indy le plus fiable** : 00050000 (0%, 6030 m)
- **monza le plus loin** : 00025000 (1577 m moyen, 3673 m max)


## ESSAI 025 — reprise correcte depuis 023/00062500 (1:15.90 confirme), tranche 100k  (essai_027, 2 min)

reglages : `DUREE_MAX_ESSAI=40.0   MALUS_SORTIE=30.0   NOMBRE_DECISIONS_ENTRAINEMENT=100_000   AFFICHER_TOUS_LES=40   REPRENDRE_DE="indianapolis_sp/essai_025/etapes/agent_00062500.zip"`

| agent | indy piste | indy dist | indy tour | monza piste | monza dist | monza max | %% tour |
|---|---|---|---|---|---|---|---|
| 00012500 | 0% | 7038 m | 1:15.60 | 0% | 1138 m | 3355 m | 19.7% |
| 00025000 | 0% | 7931 m | 1:16.00 | 0% | 1390 m | 3327 m | 24.0% |
| 00037500 | 0% | 7508 m | 1:15.80 | 0% | 1666 m | 3796 m | 28.8% |
| 00050000 | 100% | 12045 m | 1:16.20 | 0% | 1982 m | 3856 m | 34.2% |
| 00062500 | 100% | 11964 m | 1:16.90 | 0% | 1467 m | 3688 m | 25.3% |
| 00075000 | 100% | 12033 m | 1:16.70 | 0% | 1453 m | 3622 m | 25.1% |
| 00087500 | 67% | 10824 m | 1:16.20 | 0% | 896 m | 3735 m | 15.5% |
| 00100000 | 0% | 8424 m | 1:16.20 | 0% | 1194 m | 2953 m | 20.6% |
| MEILLEUR | 100% | 11907 m | 1:16.80 | 0% | 1440 m | 3725 m | 24.9% |
| FINAL | 75% | 11137 m | 1:16.10 | 0% | 1427 m | 3681 m | 24.6% |

- **indy le plus fiable** : 00050000 (100%, 12045 m)
- **monza le plus loin** : 00050000 (1982 m moyen, 3856 m max)
- **plus rapide a 100%** : 00050000 (1:16.20)


## ESSAI 026 — chainage depuis 025/00050000 (100% indy + meilleur Monza), tranche 100k  (essai_028, 2 min)

reglages : `DUREE_MAX_ESSAI=40.0   MALUS_SORTIE=30.0   NOMBRE_DECISIONS_ENTRAINEMENT=100_000   AFFICHER_TOUS_LES=40   REPRENDRE_DE="indianapolis_sp/essai_027/etapes/agent_00050000.zip"`

| agent | indy piste | indy dist | indy tour | monza piste | monza dist | monza max | %% tour |
|---|---|---|---|---|---|---|---|
| 00012500 | 0% | 6454 m | 1:15.10 | 0% | 722 m | 1820 m | 12.5% |
| 00025000 | 0% | 6528 m | 1:23.40 | 0% | 834 m | 2584 m | 14.4% |
| 00037500 | 0% | 4893 m | 1:21.70 | 0% | 1454 m | 3258 m | 25.1% |
| 00050000 | 0% | 4623 m | 1:23.20 | 0% | 1320 m | 3156 m | 22.8% |
| 00062500 | 0% | 5031 m | 1:21.40 | 0% | 819 m | 3221 m | 14.1% |
| 00075000 | 0% | 6123 m | 1:23.00 | 0% | 1167 m | 2629 m | 20.2% |
| 00087500 | 0% | 4777 m | 1:20.60 | 0% | 1251 m | 3376 m | 21.6% |
| 00100000 | 0% | 5619 m | 1:22.10 | 0% | 1136 m | 3728 m | 19.6% |
| MEILLEUR | 0% | 6007 m | 1:21.30 | 0% | 1696 m | 3469 m | 29.3% |
| FINAL | 0% | 5217 m | 1:20.60 | 0% | 749 m | 3443 m | 12.9% |

- **indy le plus fiable** : 00025000 (0%, 6528 m)
- **monza le plus loin** : MEILLEUR (1696 m moyen, 3469 m max)


## ESSAI 027 — meme chainage mais corrections 2,5x plus petites (5e-5 -> 2e-5)  (essai_029, 2 min)

reglages : `DUREE_MAX_ESSAI=40.0   MALUS_SORTIE=30.0   VITESSE_APPRENTISSAGE=2e-5   NOMBRE_DECISIONS_ENTRAINEMENT=100_000   AFFICHER_TOUS_LES=40   REPRENDRE_DE="indianapolis_sp/essai_027/etapes/agent_00050000.zip"`

| agent | indy piste | indy dist | indy tour | monza piste | monza dist | monza max | %% tour |
|---|---|---|---|---|---|---|---|
| 00012500 | 100% | 12028 m | 1:16.20 | 0% | 996 m | 3862 m | 17.2% |
| 00025000 | 0% | 8036 m | 1:15.80 | 0% | 1278 m | 3758 m | 22.1% |
| 00037500 | 0% | 5420 m | 1:22.50 | 0% | 1491 m | 3530 m | 25.8% |
| 00050000 | 0% | 6377 m | 1:15.30 | 0% | 1914 m | 3667 m | 33.1% |
| 00062500 | 0% | 6385 m | 1:15.50 | 0% | 1499 m | 3107 m | 25.9% |
| 00075000 | 0% | 7511 m | 1:15.70 | 0% | 936 m | 3584 m | 16.2% |
| 00087500 | 0% | 6775 m | 1:15.50 | 0% | 1078 m | 3446 m | 18.6% |
| 00100000 | 0% | 6895 m | 1:15.60 | 0% | 758 m | 2391 m | 13.1% |
| MEILLEUR | 0% | 7310 m | 1:15.80 | 0% | 1311 m | 3501 m | 22.7% |
| FINAL | 0% | 6895 m | 1:15.40 | 0% | 1153 m | 3173 m | 19.9% |

- **indy le plus fiable** : 00012500 (100%, 12028 m)
- **monza le plus loin** : 00050000 (1914 m moyen, 3667 m max)
- **plus rapide a 100%** : 00012500 (1:16.20)
