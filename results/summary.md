# Résumé des résultats

Valeurs : moyenne ± IC 95 % sur les graines. Métrique principale : attente moyenne par véhicule (s).

## Expérience : main (5 graines)

### Attente moyenne (s)

| controller   | asymmetric   | balanced   | peak       |
|:-------------|:-------------|:-----------|:-----------|
| fixed        | 23.5 ± 8.1   | 20.1 ± 6.3 | 22.7 ± 4.9 |
| random       | 95.0 ± 30.6  | 22.8 ± 5.0 | 24.9 ± 8.1 |
| greedy       | 19.2 ± 2.3   | 18.9 ± 3.0 | 22.7 ± 6.0 |
| uct_random   | 17.1 ± 3.2   | 16.5 ± 2.4 | 18.7 ± 5.4 |
| uct_greedy   | 16.8 ± 2.6   | 16.9 ± 2.9 | 19.3 ± 3.9 |
| sh           | 15.5 ± 1.4   | 16.0 ± 3.5 | 17.3 ± 2.9 |
| nrpa         | 18.1 ± 4.9   | 17.9 ± 1.7 | 21.2 ± 4.7 |

### File moyenne (véh)

| controller   | asymmetric   | balanced   | peak       |
|:-------------|:-------------|:-----------|:-----------|
| fixed        | 16.1 ± 6.0   | 12.6 ± 4.4 | 13.5 ± 3.4 |
| random       | 65.0 ± 20.5  | 14.3 ± 4.1 | 14.9 ± 5.6 |
| greedy       | 13.2 ± 2.0   | 11.8 ± 2.7 | 13.5 ± 4.3 |
| uct_random   | 11.8 ± 2.6   | 10.3 ± 2.2 | 11.2 ± 3.9 |
| uct_greedy   | 11.6 ± 2.0   | 10.5 ± 2.5 | 11.5 ± 2.9 |
| sh           | 10.6 ± 1.3   | 9.9 ± 2.7  | 10.3 ± 2.3 |
| nrpa         | 12.5 ± 3.7   | 11.0 ± 1.5 | 12.6 ± 3.4 |

### File max par voie (véh)

| controller   | asymmetric   | balanced   | peak        |
|:-------------|:-------------|:-----------|:------------|
| fixed        | 18.4 ± 6.1   | 14.6 ± 7.1 | 17.8 ± 3.3  |
| random       | 68.2 ± 19.2  | 16.6 ± 5.5 | 23.2 ± 13.2 |
| greedy       | 15.0 ± 3.5   | 12.4 ± 4.0 | 17.6 ± 5.7  |
| uct_random   | 12.0 ± 3.2   | 12.2 ± 2.7 | 17.0 ± 6.9  |
| uct_greedy   | 12.6 ± 1.4   | 12.0 ± 4.6 | 18.6 ± 4.7  |
| sh           | 13.2 ± 1.8   | 12.0 ± 2.0 | 15.6 ± 4.0  |
| nrpa         | 16.4 ± 5.5   | 12.6 ± 2.6 | 18.8 ± 5.9  |

### Attente max (s)

| controller   | asymmetric   | balanced    | peak        |
|:-------------|:-------------|:------------|:------------|
| fixed        | 92.4 ± 15.8  | 71.8 ± 31.5 | 83.4 ± 20.5 |
| random       | 254.8 ± 61.5 | 85.0 ± 23.8 | 96.2 ± 54.0 |
| greedy       | 85.2 ± 28.3  | 65.0 ± 19.0 | 78.0 ± 15.8 |
| uct_random   | 105.2 ± 23.2 | 65.6 ± 13.6 | 79.0 ± 34.6 |
| uct_greedy   | 115.0 ± 21.4 | 64.8 ± 9.8  | 76.4 ± 18.5 |
| sh           | 88.8 ± 22.7  | 56.2 ± 15.0 | 66.8 ± 9.9  |
| nrpa         | 81.6 ± 29.2  | 65.8 ± 10.0 | 84.8 ± 20.6 |

### Débit (véh/h)

| controller   | asymmetric     | balanced       | peak           |
|:-------------|:---------------|:---------------|:---------------|
| fixed        | 2358.7 ± 81.9  | 2134.1 ± 156.8 | 1962.2 ± 96.6  |
| random       | 1906.6 ± 166.5 | 2126.4 ± 147.9 | 1939.2 ± 69.4  |
| greedy       | 2371.2 ± 103.3 | 2138.9 ± 167.0 | 1949.8 ± 87.1  |
| uct_random   | 2371.2 ± 81.1  | 2158.1 ± 173.2 | 2001.6 ± 101.2 |
| uct_greedy   | 2377.9 ± 94.8  | 2156.2 ± 169.2 | 2005.4 ± 115.8 |
| sh           | 2384.6 ± 102.7 | 2160.0 ± 172.8 | 2009.3 ± 120.4 |
| nrpa         | 2375.0 ± 88.2  | 2153.3 ± 173.1 | 1979.5 ± 112.9 |

### Temps par décision (ms)

| controller   | asymmetric   | balanced   | peak       |
|:-------------|:-------------|:-----------|:-----------|
| fixed        | 0.0 ± 0.0    | 0.0 ± 0.0  | 0.0 ± 0.0  |
| random       | 0.0 ± 0.0    | 0.0 ± 0.0  | 0.0 ± 0.0  |
| greedy       | 0.0 ± 0.0    | 0.0 ± 0.0  | 0.0 ± 0.0  |
| uct_random   | 39.8 ± 3.6   | 37.5 ± 1.4 | 37.2 ± 1.9 |
| uct_greedy   | 41.5 ± 2.7   | 39.4 ± 1.7 | 37.4 ± 1.3 |
| sh           | 27.4 ± 1.3   | 27.0 ± 1.5 | 24.8 ± 0.7 |
| nrpa         | 32.8 ± 2.0   | 30.3 ± 1.3 | 28.0 ± 1.2 |

### Tests appariés contre le glouton (Wilcoxon, correction de Holm)

| scenario   | controller   | reference   |   mean_diff |   rel_diff_pct |   wins |   n |      p |   p_holm | significant   |
|:-----------|:-------------|:------------|------------:|---------------:|-------:|----:|-------:|---------:|:--------------|
| asymmetric | fixed        | greedy      |      4.2325 |        21.9908 |      1 |   5 | 0.1875 |        1 | False         |
| asymmetric | nrpa         | greedy      |     -1.1167 |        -5.8021 |      3 |   5 | 0.4375 |        1 | False         |
| asymmetric | random       | greedy      |     75.7581 |       393.621  |      0 |   5 | 0.0625 |        1 | False         |
| asymmetric | sh           | greedy      |     -3.7802 |       -19.6409 |      5 |   5 | 0.0625 |        1 | False         |
| asymmetric | uct_greedy   | greedy      |     -2.441  |       -12.6828 |      5 |   5 | 0.0625 |        1 | False         |
| asymmetric | uct_random   | greedy      |     -2.1223 |       -11.027  |      5 |   5 | 0.0625 |        1 | False         |
| balanced   | fixed        | greedy      |      1.1573 |         6.114  |      3 |   5 | 1      |        1 | False         |
| balanced   | nrpa         | greedy      |     -1.0429 |        -5.5097 |      3 |   5 | 0.4375 |        1 | False         |
| balanced   | random       | greedy      |      3.828  |        20.2237 |      0 |   5 | 0.0625 |        1 | False         |
| balanced   | sh           | greedy      |     -2.9162 |       -15.4062 |      5 |   5 | 0.0625 |        1 | False         |
| balanced   | uct_greedy   | greedy      |     -2.0119 |       -10.629  |      5 |   5 | 0.0625 |        1 | False         |
| balanced   | uct_random   | greedy      |     -2.3822 |       -12.5855 |      5 |   5 | 0.0625 |        1 | False         |
| peak       | fixed        | greedy      |      0.0592 |         0.2609 |      2 |   5 | 1      |        1 | False         |
| peak       | nrpa         | greedy      |     -1.4834 |        -6.5378 |      3 |   5 | 0.3125 |        1 | False         |
| peak       | random       | greedy      |      2.2219 |         9.793  |      1 |   5 | 0.1875 |        1 | False         |
| peak       | sh           | greedy      |     -5.3741 |       -23.6857 |      5 |   5 | 0.0625 |        1 | False         |
| peak       | uct_greedy   | greedy      |     -3.3824 |       -14.9077 |      5 |   5 | 0.0625 |        1 | False         |
| peak       | uct_random   | greedy      |     -3.9767 |       -17.5271 |      5 |   5 | 0.0625 |        1 | False         |

## Expérience : budget (5 graines)

### Attente moyenne selon le budget

|                              |   10.0 |   25.0 |   50.0 |   100.0 |   200.0 |   500.0 |   1000.0 |
|:-----------------------------|-------:|-------:|-------:|--------:|--------:|--------:|---------:|
| ('asymmetric', 'nrpa')       |  30.72 |  22.35 |  19.71 |   20.07 |   18.13 |   18.25 |    19.72 |
| ('asymmetric', 'sh')         |  17.01 |  18.15 |  17.27 |   15.99 |   15.47 |   15.88 |    15.7  |
| ('asymmetric', 'uct_greedy') |  21.32 |  17.99 |  16.81 |   16.84 |   16.81 |   16.17 |    16.49 |
| ('asymmetric', 'uct_random') |  21.47 |  18.67 |  17.88 |   17.04 |   17.12 |   16.13 |    16.27 |
| ('peak', 'nrpa')             |  20.76 |  20.74 |  19.12 |   20.41 |   21.21 |   20.57 |    20.85 |
| ('peak', 'sh')               |  21.78 |  19.47 |  18.32 |   18.4  |   17.32 |   18.43 |    17.99 |
| ('peak', 'uct_greedy')       |  20.28 |  20.15 |  19.29 |   19.15 |   19.31 |   18.17 |    18.95 |
| ('peak', 'uct_random')       |  21.64 |  21.23 |  19.17 |   19.36 |   18.71 |   19.54 |    18.27 |

## Expérience : uct_params (5 graines)

### UCT : attente moyenne selon c (lignes) et l'horizon (colonnes)

|   c |    20 |    40 |    60 |   120 |
|----:|------:|------:|------:|------:|
| 0.1 | 18.54 | 18    | 18.01 | 20.1  |
| 0.3 | 15.87 | 15.82 | 17.57 | 16.67 |
| 0.7 | 16.85 | 16.66 | 16.81 | 16.22 |
| 1.4 | 16.95 | 17.26 | 17.85 | 16.54 |
| 2.8 | 16.74 | 17.05 | 17.5  | 17.22 |

## Expérience : dp_gap (5 graines)

### Écart à l'optimum DP (%, attente moyenne)

| scenario   | controller   |   budget |   gap_pct |
|:-----------|:-------------|---------:|----------:|
| asymmetric | uct_random   |       25 |     35.51 |
| asymmetric | uct_random   |      100 |     15.02 |
| asymmetric | uct_random   |      400 |      4.97 |
| asymmetric | uct_greedy   |       25 |     39.63 |
| asymmetric | uct_greedy   |      100 |     13.39 |
| asymmetric | uct_greedy   |      400 |     13.69 |
| asymmetric | sh           |       25 |     18.65 |
| asymmetric | sh           |      100 |      6.4  |
| asymmetric | sh           |      400 |      8.45 |
| asymmetric | nrpa         |       25 |     57.86 |
| asymmetric | nrpa         |      100 |     46.03 |
| asymmetric | nrpa         |      400 |     36.97 |
| asymmetric | greedy       |      nan |     31.17 |
| asymmetric | fixed        |      nan |     77.59 |
| balanced   | uct_random   |       25 |     18.92 |
| balanced   | uct_random   |      100 |      9.34 |
| balanced   | uct_random   |      400 |      3.38 |
| balanced   | uct_greedy   |       25 |     30.88 |
| balanced   | uct_greedy   |      100 |      2.17 |
| balanced   | uct_greedy   |      400 |      0.69 |
| balanced   | sh           |       25 |      6.84 |
| balanced   | sh           |      100 |     -2.05 |
| balanced   | sh           |      400 |     15.96 |
| balanced   | nrpa         |       25 |     21.81 |
| balanced   | nrpa         |      100 |     32.53 |
| balanced   | nrpa         |      400 |     29.22 |
| balanced   | greedy       |      nan |     19.54 |
| balanced   | fixed        |      nan |     59.84 |

## Expérience : rave (5 graines)

### UCT avec et sans RAVE (asymétrique)

| controller      |   budget |   mean |   ci |   n |
|:----------------|---------:|-------:|-----:|----:|
| uct_greedy      |       25 |  17.99 | 4.04 |   5 |
| uct_greedy      |      100 |  16.84 | 2.93 |   5 |
| uct_greedy      |      400 |  16.77 | 1.98 |   5 |
| uct_greedy_rave |       25 |  17.2  | 2.44 |   5 |
| uct_greedy_rave |      100 |  15.86 | 1.57 |   5 |
| uct_greedy_rave |      400 |  16.75 | 2.29 |   5 |
| uct_random      |       25 |  18.67 | 2.41 |   5 |
| uct_random      |      100 |  17.04 | 1.72 |   5 |
| uct_random      |      400 |  16.2  | 1.74 |   5 |
| uct_random_rave |       25 |  17.23 | 2.62 |   5 |
| uct_random_rave |      100 |  16.44 | 2.75 |   5 |
| uct_random_rave |      400 |  17.1  | 3.17 |   5 |

## Expérience : nrpa (5 graines)

### Variantes NRPA

| scenario   | variant     |   mean |   ci |   n |
|:-----------|:------------|-------:|-----:|----:|
| asymmetric | nrpa K=1    |  18.13 | 4.86 |   5 |
| asymmetric | nrpa K=4    |  17.34 | 2.39 |   5 |
| asymmetric | nrpa K=8    |  18.58 | 3.06 |   5 |
| asymmetric | nrpa_oracle |  12.98 | 1.52 |   5 |
| asymmetric | uct_greedy  |  16.81 | 2.59 |   5 |
| peak       | nrpa K=1    |  21.21 | 4.69 |   5 |
| peak       | nrpa K=4    |  19.79 | 5.49 |   5 |
| peak       | nrpa K=8    |  20.37 | 5.53 |   5 |
| peak       | nrpa_oracle |  14.19 | 2.22 |   5 |
| peak       | uct_greedy  |  19.31 | 3.87 |   5 |

## Expérience : lost_time (5 graines)

### Effet du temps perdu (asymétrique)

| controller   |   p_yellow |   mean |   ci |   n |
|:-------------|-----------:|-------:|-----:|----:|
| fixed        |          0 |  11.17 | 2.21 |   5 |
| fixed        |          2 |  19.89 | 7.99 |   5 |
| fixed        |          4 |  23.48 | 8.09 |   5 |
| greedy       |          0 |   9.16 | 2.01 |   5 |
| greedy       |          2 |  15.2  | 2.77 |   5 |
| greedy       |          4 |  19.25 | 2.31 |   5 |
| sh           |          0 |   8.97 | 1.84 |   5 |
| sh           |          2 |  13.86 | 2.87 |   5 |
| sh           |          4 |  15.47 | 1.37 |   5 |
| uct_greedy   |          0 |   9.31 | 1.81 |   5 |
| uct_greedy   |          2 |  13.55 | 2.42 |   5 |
| uct_greedy   |          4 |  16.81 | 2.59 |   5 |

## Expérience : robustness (5 graines)

### Robustesse à un modèle de demande faux (asymétrique)

| controller   |   demand_error |   mean |   ci |   n |
|:-------------|---------------:|-------:|-----:|----:|
| sh           |          -0.3  |  16.33 | 2.09 |   5 |
| sh           |          -0.15 |  15.94 | 1.97 |   5 |
| sh           |           0    |  15.47 | 1.37 |   5 |
| sh           |           0.15 |  15.46 | 1.4  |   5 |
| sh           |           0.3  |  16.06 | 1.01 |   5 |
| uct_greedy   |          -0.3  |  16.13 | 2.02 |   5 |
| uct_greedy   |          -0.15 |  15.99 | 2.99 |   5 |
| uct_greedy   |           0    |  16.81 | 2.59 |   5 |
| uct_greedy   |           0.15 |  16.32 | 2.2  |   5 |
| uct_greedy   |           0.3  |  16.85 | 1.28 |   5 |
