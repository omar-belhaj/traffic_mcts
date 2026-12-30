# Résumé des résultats

Valeurs : moyenne ± IC 95 % sur les graines. Métrique principale : attente moyenne par véhicule (s).

## Expérience : main (30 graines)

### Attente moyenne (s)

| controller   | asymmetric   | balanced   | peak       |
|:-------------|:-------------|:-----------|:-----------|
| fixed        | 20.0 ± 1.6   | 20.1 ± 1.0 | 33.2 ± 3.3 |
| random       | 172.3 ± 14.9 | 25.5 ± 1.2 | 41.8 ± 4.1 |
| greedy       | 18.4 ± 0.9   | 19.5 ± 1.4 | 37.4 ± 3.9 |
| uct_random   | 16.3 ± 0.6   | 16.3 ± 0.6 | 21.9 ± 1.6 |
| uct_greedy   | 16.0 ± 0.6   | 16.2 ± 0.5 | 21.2 ± 1.5 |
| sh           | 15.4 ± 0.6   | 15.3 ± 0.6 | 20.0 ± 1.6 |
| nrpa         | 18.7 ± 0.9   | 17.6 ± 0.6 | 25.9 ± 2.7 |

### File moyenne (véh)

| controller   | asymmetric   | balanced   | peak       |
|:-------------|:-------------|:-----------|:-----------|
| fixed        | 13.4 ± 1.1   | 12.2 ± 0.7 | 19.1 ± 2.0 |
| random       | 115.2 ± 10.2 | 15.5 ± 0.8 | 24.1 ± 2.5 |
| greedy       | 12.2 ± 0.6   | 11.8 ± 0.9 | 21.6 ± 2.3 |
| uct_random   | 10.9 ± 0.5   | 9.9 ± 0.4  | 12.6 ± 0.9 |
| uct_greedy   | 10.7 ± 0.5   | 9.8 ± 0.4  | 12.2 ± 0.9 |
| sh           | 10.3 ± 0.5   | 9.3 ± 0.4  | 11.5 ± 0.9 |
| nrpa         | 12.4 ± 0.6   | 10.7 ± 0.4 | 14.9 ± 1.6 |

### File max par voie (véh)

| controller   | asymmetric   | balanced   | peak       |
|:-------------|:-------------|:-----------|:-----------|
| fixed        | 18.2 ± 1.7   | 15.7 ± 1.5 | 27.5 ± 2.8 |
| random       | 112.6 ± 10.1 | 19.5 ± 1.3 | 33.4 ± 3.2 |
| greedy       | 15.7 ± 1.0   | 13.8 ± 0.9 | 25.7 ± 2.3 |
| uct_random   | 13.8 ± 0.8   | 12.7 ± 0.9 | 21.0 ± 2.2 |
| uct_greedy   | 14.0 ± 0.9   | 12.8 ± 0.9 | 21.2 ± 2.2 |
| sh           | 14.1 ± 0.9   | 12.5 ± 0.8 | 19.4 ± 2.4 |
| nrpa         | 18.2 ± 1.5   | 14.1 ± 0.9 | 24.3 ± 3.2 |

### Attente max (s)

| controller   | asymmetric   | balanced    | peak         |
|:-------------|:-------------|:------------|:-------------|
| fixed        | 105.1 ± 8.9  | 82.4 ± 6.6  | 142.5 ± 17.2 |
| random       | 438.4 ± 37.2 | 111.4 ± 8.3 | 179.6 ± 16.0 |
| greedy       | 87.1 ± 7.8   | 76.2 ± 6.2  | 131.6 ± 12.7 |
| uct_random   | 116.9 ± 9.2  | 66.8 ± 5.0  | 96.4 ± 8.6   |
| uct_greedy   | 112.2 ± 8.8  | 65.6 ± 4.6  | 93.0 ± 9.1   |
| sh           | 95.2 ± 7.4   | 60.6 ± 3.5  | 89.8 ± 9.9   |
| nrpa         | 99.0 ± 7.9   | 75.5 ± 4.9  | 113.9 ± 15.5 |

### Débit (véh/h)

| controller   | asymmetric    | balanced      | peak          |
|:-------------|:--------------|:--------------|:--------------|
| fixed        | 2340.2 ± 20.3 | 2132.5 ± 21.3 | 2059.0 ± 22.4 |
| random       | 1921.4 ± 42.7 | 2127.0 ± 22.2 | 2057.4 ± 22.5 |
| greedy       | 2341.8 ± 20.8 | 2128.4 ± 21.1 | 2059.8 ± 22.9 |
| uct_random   | 2346.9 ± 20.5 | 2135.3 ± 21.9 | 2059.3 ± 22.4 |
| uct_greedy   | 2344.3 ± 22.8 | 2137.4 ± 22.6 | 2059.2 ± 22.5 |
| sh           | 2348.2 ± 20.8 | 2135.0 ± 21.8 | 2059.1 ± 22.9 |
| nrpa         | 2343.9 ± 21.4 | 2131.8 ± 21.7 | 2059.5 ± 22.7 |

### Temps par décision (ms)

| controller   | asymmetric   | balanced    | peak         |
|:-------------|:-------------|:------------|:-------------|
| fixed        | 0.0 ± 0.0    | 0.0 ± 0.0   | 0.0 ± 0.0    |
| random       | 0.0 ± 0.0    | 0.0 ± 0.0   | 0.0 ± 0.0    |
| greedy       | 0.0 ± 0.0    | 0.0 ± 0.0   | 0.0 ± 0.0    |
| uct_random   | 129.6 ± 7.0  | 84.3 ± 14.6 | 124.3 ± 1.1  |
| uct_greedy   | 175.6 ± 10.2 | 127.8 ± 2.6 | 133.5 ± 2.9  |
| sh           | 154.3 ± 5.1  | 95.0 ± 3.7  | 92.6 ± 1.3   |
| nrpa         | 133.8 ± 4.7  | 110.2 ± 2.4 | 130.1 ± 11.4 |

### Tests appariés contre le glouton (Wilcoxon, correction de Holm)

| scenario   | controller   | reference   |   mean_diff |   rel_diff_pct |   wins |   n |      p |   p_holm | significant   |
|:-----------|:-------------|:------------|------------:|---------------:|-------:|----:|-------:|---------:|:--------------|
| asymmetric | fixed        | greedy      |      1.6128 |         8.771  |      6 |  30 | 0.001  |   0.0052 | True          |
| asymmetric | nrpa         | greedy      |      0.2693 |         1.4645 |     12 |  30 | 0.4045 |   0.4045 | False         |
| asymmetric | random       | greedy      |    153.91   |       837.001  |      0 |  30 | 0      |   0      | True          |
| asymmetric | sh           | greedy      |     -2.9488 |       -16.0365 |     30 |  30 | 0      |   0      | True          |
| asymmetric | uct_greedy   | greedy      |     -2.3544 |       -12.804  |     29 |  30 | 0      |   0      | True          |
| asymmetric | uct_random   | greedy      |     -2.0941 |       -11.3881 |     28 |  30 | 0      |   0      | True          |
| balanced   | fixed        | greedy      |      0.6623 |         3.4029 |     13 |  30 | 0.0803 |   0.1607 | False         |
| balanced   | nrpa         | greedy      |     -1.8958 |        -9.741  |     26 |  30 | 0      |   0      | True          |
| balanced   | random       | greedy      |      6.0277 |        30.9717 |      2 |  30 | 0      |   0      | True          |
| balanced   | sh           | greedy      |     -4.2075 |       -21.6192 |     30 |  30 | 0      |   0      | True          |
| balanced   | uct_greedy   | greedy      |     -3.3078 |       -16.9959 |     30 |  30 | 0      |   0      | True          |
| balanced   | uct_random   | greedy      |     -3.1716 |       -16.2962 |     29 |  30 | 0      |   0      | True          |
| peak       | fixed        | greedy      |     -4.2858 |       -11.4474 |     22 |  30 | 0.0093 |   0.0372 | True          |
| peak       | nrpa         | greedy      |    -11.5173 |       -30.7626 |     28 |  30 | 0      |   0      | True          |
| peak       | random       | greedy      |      4.3829 |        11.7067 |      9 |  30 | 0.0106 |   0.0372 | True          |
| peak       | sh           | greedy      |    -17.4176 |       -46.5223 |     30 |  30 | 0      |   0      | True          |
| peak       | uct_greedy   | greedy      |    -16.2684 |       -43.4528 |     30 |  30 | 0      |   0      | True          |
| peak       | uct_random   | greedy      |    -15.4944 |       -41.3855 |     30 |  30 | 0      |   0      | True          |

## Expérience : budget (30 graines)

### Attente moyenne selon le budget

|                              |   10.0 |   25.0 |   50.0 |   100.0 |   200.0 |   500.0 |   1000.0 |
|:-----------------------------|-------:|-------:|-------:|--------:|--------:|--------:|---------:|
| ('asymmetric', 'nrpa')       |  28.52 |  21.22 |  20.21 |   19.24 |   18.66 |   18.2  |    17.86 |
| ('asymmetric', 'sh')         |  16.75 |  16.57 |  15.83 |   15.49 |   15.44 |   15.33 |    15.41 |
| ('asymmetric', 'uct_greedy') |  21.39 |  17.12 |  16.24 |   16.33 |   16.03 |   15.92 |    15.88 |
| ('asymmetric', 'uct_random') |  20.89 |  17.22 |  16.35 |   16.16 |   16.29 |   15.7  |    16.02 |
| ('peak', 'nrpa')             |  28.37 |  26.6  |  26.07 |   25.42 |   25.92 |   25.5  |    26.07 |
| ('peak', 'sh')               |  22.66 |  22.14 |  20.8  |   19.75 |   20.02 |   20.15 |    20.02 |
| ('peak', 'uct_greedy')       |  29.88 |  25.61 |  23.8  |   21.31 |   21.17 |   21.94 |    20.92 |
| ('peak', 'uct_random')       |  27.95 |  24.13 |  22.87 |   22.08 |   21.94 |   21.12 |    21.59 |

## Expérience : uct_params (30 graines)

### UCT : attente moyenne selon c (lignes) et l'horizon (colonnes)

|   c |    20 |    40 |    60 |   120 |
|----:|------:|------:|------:|------:|
| 0.1 | 17.37 | 17.27 | 17.82 | 17.54 |
| 0.3 | 16.62 | 16.04 | 15.73 | 16.39 |
| 0.7 | 16.35 | 16.17 | 16.03 | 16.4  |
| 1.4 | 16.45 | 16.18 | 16.13 | 16.79 |
| 2.8 | 16.49 | 15.86 | 16.83 | 16.68 |

## Expérience : dp_gap (30 graines)

### Écart à l'optimum DP (%, attente moyenne)

| scenario   | controller   |   budget |   gap_pct |
|:-----------|:-------------|---------:|----------:|
| asymmetric | uct_random   |       25 |     25.08 |
| asymmetric | uct_random   |      100 |     10.34 |
| asymmetric | uct_random   |      400 |      5.59 |
| asymmetric | uct_greedy   |       25 |     25.97 |
| asymmetric | uct_greedy   |      100 |      7.35 |
| asymmetric | uct_greedy   |      400 |      4.27 |
| asymmetric | sh           |       25 |     10.11 |
| asymmetric | sh           |      100 |      4.78 |
| asymmetric | sh           |      400 |      4.48 |
| asymmetric | nrpa         |       25 |     57    |
| asymmetric | nrpa         |      100 |     34.46 |
| asymmetric | nrpa         |      400 |     28.93 |
| asymmetric | greedy       |      nan |     20.26 |
| asymmetric | fixed        |      nan |     47.07 |
| balanced   | uct_random   |       25 |     16.3  |
| balanced   | uct_random   |      100 |      5.68 |
| balanced   | uct_random   |      400 |      3.81 |
| balanced   | uct_greedy   |       25 |     19.14 |
| balanced   | uct_greedy   |      100 |      6.45 |
| balanced   | uct_greedy   |      400 |      0.94 |
| balanced   | sh           |       25 |     11.23 |
| balanced   | sh           |      100 |      3.2  |
| balanced   | sh           |      400 |      0.13 |
| balanced   | nrpa         |       25 |     31.19 |
| balanced   | nrpa         |      100 |     18.65 |
| balanced   | nrpa         |      400 |     20.26 |
| balanced   | greedy       |      nan |     23.89 |
| balanced   | fixed        |      nan |     56.12 |

## Expérience : rave (30 graines)

### UCT avec et sans RAVE (asymétrique)

| controller      |   budget |   mean |   ci |   n |
|:----------------|---------:|-------:|-----:|----:|
| uct_greedy      |       25 |  17.12 | 0.75 |  30 |
| uct_greedy      |      100 |  16.33 | 0.68 |  30 |
| uct_greedy      |      400 |  15.97 | 0.7  |  30 |
| uct_greedy_rave |       25 |  17.3  | 0.75 |  30 |
| uct_greedy_rave |      100 |  16.76 | 1.13 |  30 |
| uct_greedy_rave |      400 |  16.81 | 0.97 |  30 |
| uct_random      |       25 |  17.22 | 0.7  |  30 |
| uct_random      |      100 |  16.16 | 0.72 |  30 |
| uct_random      |      400 |  16.37 | 0.66 |  30 |
| uct_random_rave |       25 |  17.66 | 0.86 |  30 |
| uct_random_rave |      100 |  16.94 | 0.85 |  30 |
| uct_random_rave |      400 |  16.53 | 0.68 |  30 |

## Expérience : nrpa (30 graines)

### Variantes NRPA

| scenario   | variant     |   mean |   ci |   n |
|:-----------|:------------|-------:|-----:|----:|
| asymmetric | nrpa K=1    |  18.66 | 0.89 |  30 |
| asymmetric | nrpa K=4    |  18.1  | 0.77 |  30 |
| asymmetric | nrpa K=8    |  18.81 | 0.89 |  30 |
| asymmetric | nrpa_oracle |  12.87 | 0.47 |  30 |
| asymmetric | uct_greedy  |  16.03 | 0.62 |  30 |
| peak       | nrpa K=1    |  25.92 | 2.67 |  30 |
| peak       | nrpa K=4    |  23.2  | 2.18 |  30 |
| peak       | nrpa K=8    |  22.9  | 1.74 |  30 |
| peak       | nrpa_oracle |  14.58 | 0.83 |  30 |
| peak       | uct_greedy  |  21.17 | 1.48 |  30 |

## Expérience : lost_time (30 graines)

### Effet du temps perdu (asymétrique)

| controller   |   p_yellow |   mean |   ci |   n |
|:-------------|-----------:|-------:|-----:|----:|
| fixed        |          0 |  10.06 | 0.37 |  30 |
| fixed        |          2 |  20.78 | 2.47 |  30 |
| fixed        |          4 |  20    | 1.55 |  30 |
| greedy       |          0 |   8.7  | 0.33 |  30 |
| greedy       |          2 |  14.02 | 0.51 |  30 |
| greedy       |          4 |  18.39 | 0.88 |  30 |
| sh           |          0 |   8.5  | 0.29 |  30 |
| sh           |          2 |  12.64 | 0.52 |  30 |
| sh           |          4 |  15.44 | 0.61 |  30 |
| uct_greedy   |          0 |   8.73 | 0.39 |  30 |
| uct_greedy   |          2 |  12.8  | 0.52 |  30 |
| uct_greedy   |          4 |  16.03 | 0.62 |  30 |

## Expérience : robustness (30 graines)

### Robustesse à un modèle de demande faux (asymétrique)

| controller   |   demand_error |   mean |   ci |   n |
|:-------------|---------------:|-------:|-----:|----:|
| sh           |          -0.3  |  15.53 | 0.58 |  30 |
| sh           |          -0.15 |  15.8  | 0.85 |  30 |
| sh           |           0    |  15.44 | 0.61 |  30 |
| sh           |           0.15 |  15.45 | 0.52 |  30 |
| sh           |           0.3  |  15.39 | 0.62 |  30 |
| uct_greedy   |          -0.3  |  16.12 | 0.87 |  30 |
| uct_greedy   |          -0.15 |  15.86 | 0.66 |  30 |
| uct_greedy   |           0    |  16.03 | 0.62 |  30 |
| uct_greedy   |           0.15 |  16.2  | 0.7  |  30 |
| uct_greedy   |           0.3  |  17.05 | 1.07 |  30 |
