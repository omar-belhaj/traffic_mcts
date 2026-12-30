# Adaptive Traffic Signal Control with Monte Carlo Search

*Contrôle adaptatif des feux de circulation par recherche Monte Carlo*

**[English](#english) · [Français](#français)**

![Animation: greedy controller (left) and Sequential Halving (right) on exactly the same traffic](docs/demo.gif)

*Peak hour, 5 minutes of simulation (t = 1000 to 1300 s, seed 0), identical vehicle arrivals on both sides.
Indicators (average wait, average queue, maximum queue) are computed live over the excerpt shown; time per
decision is the mean of the full run.*
*Heure de pointe, 5 minutes de simulation (t = 1000 à 1300 s, graine 0), mêmes arrivées de véhicules des deux côtés.
Les indicateurs (attente moyenne, file moyenne, file maximale) sont calculés en direct sur l'extrait affiché ;
le temps par décision est la moyenne du run complet.*

---

## English

Project for the **Monte Carlo Search and Games** course (M2 AI, Université Paris Dauphine–PSL).

**Research question:** at an intersection with random traffic, does Monte Carlo search (UCT, Sequential
Halving, NRPA) reduce waiting time compared with classic strategies, and how do the simulation budget, the
rollout policy and the accuracy of the demand model affect this result?

The greedy controller switches phases often and pays the lost time at every switch; Sequential Halving
simulates hundreds of possible futures before each decision and keeps the green when it pays off.

### Results

30 seeds per configuration, 30-min episodes (first 5 min of warm-up excluded), budget of 200 simulations per
decision unless stated otherwise. Values: average waiting time per vehicle (s), mean ± 95% CI.
Tests: paired Wilcoxon test against the greedy controller, Holm correction.

![Average waiting time per vehicle by controller and scenario](docs/main_avg_wait.png)

| Controller | Balanced | Asymmetric | Peak hour |
|---|---|---|---|
| Fixed-time (Webster) | 20.1 ± 1.0 | 20.0 ± 1.6 | 33.2 ± 3.3 |
| Random | 25.5 ± 1.2 | 172.3 ± 14.9 | 41.8 ± 4.1 |
| Greedy | 19.5 ± 1.4 | 18.4 ± 0.9 | 37.4 ± 3.9 |
| UCT + random rollout | 16.3 ± 0.6 | 16.3 ± 0.6 | 21.9 ± 1.6 |
| UCT + greedy rollout | 16.2 ± 0.5 | 16.0 ± 0.6 | 21.2 ± 1.5 |
| **Sequential Halving** | **15.3 ± 0.6** | **15.4 ± 0.6** | **20.0 ± 1.6** |
| NRPA | 17.6 ± 0.6 | 18.7 ± 0.9 | 25.9 ± 2.7 |

#### Key findings

1. **Monte Carlo planning beats classic strategies.** Compared with the greedy controller, Sequential Halving
   reduces waiting time by **22%** (balanced), **16%** (asymmetric) and **47%** (peak), winning on 30 out of
   30 seeds in every scenario. UCT is 11 to 43% better. All these differences are significant (p < 0.001).
2. **The gain is largest under heavy load.** At peak hour, the greedy controller switches too often and
   accumulates lost time: it becomes worse than fixed-time control. Monte Carlo methods halve the waiting time.
3. **Monte Carlo methods are close to the optimum.** On the reduced model, with 400 simulations, the gap to the
   optimal policy (dynamic programming) is **0.1 to 4.5%** for Sequential Halving and 0.9 to 4.3% for UCT,
   versus 20 to 24% for the greedy controller and 47 to 56% for fixed-time control.
4. **The advantage comes from anticipating lost time.** With no lost time at phase changes, all methods
   perform the same (8.5 to 8.7 s). With 2 s then 4 s of lost time, the advantage of Sequential Halving over the
   greedy controller grows to 10% then 16%.
5. **Diminishing returns of the budget.** UCT and Sequential Halving plateau at around 50 to 100 simulations per
   decision; Sequential Halving is already effective with 10 simulations. Computation time (90 to 180 ms per
   decision) stays far below the 5 s between two decisions.
6. **NRPA suffers from uncertainty about the future.** Given the true future (oracle), NRPA reaches 12.9 s
   (asymmetric) and 14.6 s (peak), far better than every other method. With randomly sampled futures, it falls
   to 18–26 s, below UCT. Averaging over 4 or 8 futures helps at peak hour (25.9 → 22.9 s), not in the asymmetric scenario.
7. **Negative results.** A heuristic rollout brings almost nothing over a random rollout (≤ 0.7 s difference);
   RAVE never improves UCT and slightly degrades it, consistent with the fact that the value of "switch" strongly
   depends on when it is played.
8. **Robustness.** With a demand model off by ±30%, Sequential Halving does not move (15.4 to 15.8 s); UCT
   degrades a little when it overestimates demand (17.1 s at +30%) but remains better than the greedy controller.
9. **UCT parameters.** Performance is stable for c between 0.3 and 2.8 and a horizon between 20 and 120 s; only
   too little exploration (c = 0.1) clearly degrades results.

**Limitation: fairness.** In asymmetric traffic, UCT sometimes makes the lightly loaded direction wait a long
time (maximum wait 112 to 117 s versus 87 s for the greedy controller): it optimizes the average at the expense
of extreme cases. Throughput is identical for all reasonable controllers: demand stays below capacity, so the
gain is in waiting time, not in the number of vehicles served.

| Budget | Gap to the optimum |
|---|---|
| ![Waiting time vs budget](docs/budget_avg_wait.png) | ![Gap to the DP optimum](docs/dp_gap.png) |

### Installation

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q                                   # checks everything works (~1 s)
```

### Usage

```bash
# 1. Experiments (results in results/*.csv)
python experiments.py all --quick        # quick version: 5 seeds, 15-min episodes
python experiments.py all                # full version: 30 seeds, 30-min episodes
python experiments.py main --seeds 30    # a single experiment

# 2. Analysis (figures in results/figures/, tables in results/summary.md)
python analysis.py

# 3. Interactive demo
streamlit run app.py
```

### The model

- 4-way intersection (N, S, E, W), one lane per approach, **2 phases**: North-South / East-West.
- Discrete time (1 s). **Poisson** arrivals; on green, a vehicle leaves with probability 0.5 per second (≈ 1,800 veh/h/lane).
- **One decision every 5 s**: *keep* or *switch* the phase.
- Constraints: **10 s minimum green**; each switch costs **4 s of lost time** (yellow + all-red) with no departures.
- **Cost** = number of waiting vehicles summed over every second = total delay (veh·s).

This is a stochastic Markov decision process. Lost time creates a short-term/long-term trade-off: switching
too early wastes capacity, switching too late lets the other queue grow. This is what makes anticipation
(and therefore planning) useful.

**Scenarios**: `balanced` (540 veh/h/lane everywhere), `asymmetric` (900 vs 290 veh/h/lane),
`peak` (peak hour: demand rises then falls).

### Controllers

| Name | Description |
|---|---|
| `fixed` | Fixed-time plan, green durations computed with Webster's formula |
| `random` | Keeps or switches at random (lower bound) |
| `greedy` | Gives green to the most loaded phase as soon as possible |
| `uct_random` / `uct_greedy` | Open-loop MCTS-UCT, random / greedy rollout |
| `uct_*_rave` | UCT + RAVE (hypothesis test) |
| `sh` | Sequential Halving over macro-actions "wait k×5 s then switch" |
| `nrpa` | Rolling-horizon NRPA over K sampled futures |
| `nrpa_oracle` | NRPA that knows the true future (unattainable bound) |
| `dp` | Exact optimal policy (value iteration), reduced model only |

All Monte Carlo methods get the same **budget** (number of simulations per decision).

### Experimental rigor

- **Common random numbers**: for a given seed, every controller sees exactly the same arrivals → **paired** comparisons.
- The planner uses its **own** random generator (it never sees the true future, except the oracle).
- 5-min warm-up excluded from metrics; the waiting time of vehicles still queued at the end is counted.
- Means ± 95% CI; **paired Wilcoxon test** against the greedy controller with **Holm correction**.

### Experiments

| Experiment | Question |
|---|---|
| `main` | Does MCTS beat classic methods, and in which scenarios? |
| `budget` | Effect of the number of simulations on quality and computation time |
| `uct_params` | Sensitivity of UCT to the exploration constant and the horizon |
| `dp_gap` | Gap to the exact optimum (reduced 2-queue model) |
| `rave` | Does RAVE help when an action's value depends on timing? |
| `nrpa` | NRPA with known future vs sampled futures (1, 4, 8 scenarios) |
| `lost_time` | Control: does the advantage vanish without lost time? |
| `robustness` | Effect of a wrong demand model (±15%, ±30%) |

### Project structure

```
trafficmcts/
  core.py               rules: parameters, state, legal actions, second-by-second simulation
  scenarios.py          demand profiles
  env.py                "real world" simulator + vehicle tracking + metrics
  model.py              planners' internal model + rollout policies
  baselines.py          fixed-time (Webster), random, greedy
  uct.py                open-loop MCTS-UCT (+ RAVE)
  sequential_halving.py Sequential Halving over macro-actions
  nrpa.py               rolling-horizon NRPA
  dp.py                 exact dynamic programming (reduced model)
  controllers.py        controller factory
  runner.py             runs one episode
experiments.py          runs the experiments
analysis.py             figures, tables, statistical tests
app.py                  Streamlit demo
tests/                  consistency tests
docs/                   README images
```

### Known limitations

- A single intersection (no network, no left turns).
- The planner knows the arrival distribution (except in the `robustness` experiment).
- DP is exact only for the reduced model with stationary demand, with queues truncated at 40 vehicles.

Future work: SUMO as the "real world", multiple intersections, GNRPA (heuristic bias in NRPA).

---

## Français

Projet du cours **Monte Carlo Search and Games** (M2 IA, Université Paris Dauphine–PSL).

**Question étudiée :** sur une intersection à trafic aléatoire, la recherche Monte Carlo
(UCT, Sequential Halving, NRPA) réduit-elle le temps d'attente par rapport aux stratégies
classiques, et comment le budget de simulations, la politique de rollout et l'exactitude du
modèle de demande influencent-ils ce résultat ?

Le glouton change souvent de phase et paie le temps perdu à chaque changement ; Sequential Halving simule
des centaines de futurs possibles avant chaque décision et garde le vert quand c'est rentable.

### Résultats

30 graines par configuration, épisodes de 30 min (5 min de warm-up exclues), budget de 200 simulations
par décision sauf mention contraire. Valeurs : attente moyenne par véhicule (s), moyenne ± IC 95 %.
Tests : Wilcoxon apparié contre le glouton, correction de Holm.

![Attente moyenne par véhicule selon le contrôleur et le scénario](docs/main_avg_wait.png)

| Contrôleur | Équilibré | Asymétrique | Heure de pointe |
|---|---|---|---|
| Feu fixe (Webster) | 20,1 ± 1,0 | 20,0 ± 1,6 | 33,2 ± 3,3 |
| Aléatoire | 25,5 ± 1,2 | 172,3 ± 14,9 | 41,8 ± 4,1 |
| Glouton | 19,5 ± 1,4 | 18,4 ± 0,9 | 37,4 ± 3,9 |
| UCT + rollout aléatoire | 16,3 ± 0,6 | 16,3 ± 0,6 | 21,9 ± 1,6 |
| UCT + rollout glouton | 16,2 ± 0,5 | 16,0 ± 0,6 | 21,2 ± 1,5 |
| **Sequential Halving** | **15,3 ± 0,6** | **15,4 ± 0,6** | **20,0 ± 1,6** |
| NRPA | 17,6 ± 0,6 | 18,7 ± 0,9 | 25,9 ± 2,7 |

#### Principaux constats

1. **La planification Monte Carlo bat les stratégies classiques.** Par rapport au glouton, Sequential Halving
   réduit l'attente de **22 %** (équilibré), **16 %** (asymétrique) et **47 %** (pointe), en gagnant sur
   30 graines sur 30 dans chaque scénario. UCT fait de 11 à 43 % de mieux. Toutes ces différences sont significatives (p < 0,001).
2. **Le gain est maximal sous forte charge.** En heure de pointe, le glouton change trop souvent de phase et
   accumule le temps perdu : il devient pire que le feu fixe. Les méthodes Monte Carlo divisent l'attente par deux.
3. **Les méthodes Monte Carlo sont proches de l'optimum.** Sur le modèle réduit, à 400 simulations, l'écart à
   la politique optimale (programmation dynamique) est de **0,1 à 4,5 %** pour Sequential Halving et de 0,9 à 4,3 %
   pour UCT, contre 20 à 24 % pour le glouton et 47 à 56 % pour le feu fixe.
4. **L'avantage vient de l'anticipation du temps perdu.** Sans temps perdu au changement de phase, toutes les
   méthodes se valent (8,5 à 8,7 s). Avec 2 s puis 4 s perdues, l'avantage de Sequential Halving sur le glouton
   passe à 10 % puis 16 %.
5. **Rendements décroissants du budget.** UCT et Sequential Halving plafonnent vers 50 à 100 simulations par
   décision ; Sequential Halving est déjà efficace à 10 simulations. Le temps de calcul (90 à 180 ms par
   décision) reste très inférieur aux 5 s entre deux décisions.
6. **NRPA souffre de l'incertitude sur le futur.** Avec le vrai futur (oracle), NRPA atteint 12,9 s
   (asymétrique) et 14,6 s (pointe), bien mieux que toutes les autres méthodes. Avec des futurs tirés au hasard,
   il tombe à 18 à 26 s, en dessous d'UCT. Moyenner sur 4 ou 8 futurs aide en pointe (25,9 → 22,9 s), pas en asymétrique.
7. **Résultats négatifs.** Le rollout heuristique n'apporte presque rien par rapport au rollout aléatoire
   (≤ 0,7 s d'écart) ; RAVE n'améliore jamais UCT et le dégrade légèrement, ce qui est cohérent avec le fait
   que la valeur de « changer » dépend fortement du moment.
8. **Robustesse.** Avec un modèle de demande faux de ±30 %, Sequential Halving ne bouge pas (15,4 à 15,8 s) ;
   UCT se dégrade un peu quand il surestime la demande (17,1 s à +30 %) mais reste meilleur que le glouton.
9. **Paramètres d'UCT.** Les performances sont stables pour c entre 0,3 et 2,8 et un horizon entre 20 et 120 s ;
   seule une exploration trop faible (c = 0,1) dégrade nettement les résultats.

**Limite : l'équité.** En trafic asymétrique, UCT fait parfois attendre longtemps la direction peu chargée
(attente maximale 112 à 117 s contre 87 s pour le glouton) : il optimise la moyenne au détriment des cas extrêmes.
Le débit, lui, est identique pour tous les contrôleurs raisonnables : la demande reste sous la capacité,
le gain porte sur l'attente et non sur le nombre de véhicules servis.

| Budget | Écart à l'optimum |
|---|---|
| ![Attente selon le budget](docs/budget_avg_wait.png) | ![Écart à l'optimum DP](docs/dp_gap.png) |

### Installation

```bash
python -m venv .venv && source .venv/bin/activate     # Windows : .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q                                   # vérifie que tout fonctionne (~1 s)
```

### Utilisation

```bash
# 1. Expériences (résultats dans results/*.csv)
python experiments.py all --quick        # version rapide : 5 graines, épisodes de 15 min
python experiments.py all                # version complète : 30 graines, épisodes de 30 min
python experiments.py main --seeds 30    # une seule expérience

# 2. Analyse (figures dans results/figures/, tableaux dans results/summary.md)
python analysis.py

# 3. Démo interactive
streamlit run app.py
```

### Le modèle

- Intersection à 4 branches (N, S, E, O), une voie par branche, **2 phases** : Nord-Sud / Est-Ouest.
- Temps discret (1 s). Arrivées **Poisson** ; au vert, un véhicule part avec probabilité 0,5 par seconde (≈ 1 800 véh/h/voie).
- **Une décision toutes les 5 s** : *garder* ou *changer* de phase.
- Contraintes : **vert minimum 10 s** ; chaque changement coûte **4 s de temps perdu** (jaune + rouge), sans aucun départ.
- **Coût** = somme des véhicules en attente à chaque seconde = retard total (véh·s).

C'est un processus de décision markovien stochastique. Le temps perdu crée un arbitrage entre
court et long terme : changer trop tôt gaspille de la capacité, trop tard fait grossir l'autre file.
C'est ce qui rend l'anticipation (donc la planification) utile.

**Scénarios** : `balanced` (540 véh/h/voie partout), `asymmetric` (900 vs 290 véh/h/voie),
`peak` (heure de pointe : la demande monte puis redescend).

### Les contrôleurs

| Nom | Description |
|---|---|
| `fixed` | Plan fixe, durées de vert calculées par la formule de Webster |
| `random` | Garde ou change au hasard (plancher) |
| `greedy` | Donne le vert à la phase la plus chargée dès que possible |
| `uct_random` / `uct_greedy` | MCTS-UCT en boucle ouverte, rollout aléatoire / glouton |
| `uct_*_rave` | UCT + RAVE (test d'hypothèse) |
| `sh` | Sequential Halving sur des macro-actions « attendre k×5 s puis changer » |
| `nrpa` | NRPA en horizon glissant sur K futurs échantillonnés |
| `nrpa_oracle` | NRPA qui connaît le vrai futur (borne non réalisable) |
| `dp` | Politique optimale exacte (itération de valeur), modèle réduit seulement |

Toutes les méthodes Monte Carlo reçoivent le même **budget** (nombre de simulations par décision).

### Rigueur expérimentale

- **Nombres aléatoires communs** : pour une graine donnée, tous les contrôleurs voient exactement les mêmes arrivées → comparaisons **appariées**.
- Le planificateur utilise son **propre** générateur aléatoire (il ne voit jamais le vrai futur, sauf l'oracle).
- Warm-up de 5 min exclu des métriques ; l'attente des véhicules encore en file à la fin est comptée.
- Moyennes ± IC 95 % ; test de **Wilcoxon apparié** contre le glouton avec **correction de Holm**.

### Expériences

| Expérience | Question |
|---|---|
| `main` | MCTS fait-il mieux que les méthodes classiques, et dans quels scénarios ? |
| `budget` | Effet du nombre de simulations sur la qualité et le temps de calcul |
| `uct_params` | Sensibilité d'UCT à la constante d'exploration et à l'horizon |
| `dp_gap` | Écart à l'optimum exact (modèle réduit à 2 files) |
| `rave` | RAVE aide-t-il quand la valeur d'une action dépend du moment ? |
| `nrpa` | NRPA avec futur connu vs futurs échantillonnés (1, 4, 8 scénarios) |
| `lost_time` | Contrôle : l'avantage disparaît-il sans temps perdu ? |
| `robustness` | Effet d'un modèle de demande faux (±15 %, ±30 %) |

### Structure

```
trafficmcts/
  core.py               règles : paramètres, état, actions légales, simulation seconde par seconde
  scenarios.py          profils de demande
  env.py                simulateur « monde réel » + suivi des véhicules + métriques
  model.py              modèle interne des planificateurs + politiques de rollout
  baselines.py          feu fixe (Webster), aléatoire, glouton
  uct.py                MCTS-UCT en boucle ouverte (+ RAVE)
  sequential_halving.py Sequential Halving sur macro-actions
  nrpa.py               NRPA en horizon glissant
  dp.py                 programmation dynamique exacte (modèle réduit)
  controllers.py        fabrique de contrôleurs
  runner.py             exécution d'un épisode
experiments.py          lancement des expériences
analysis.py             figures, tableaux, tests statistiques
app.py                  démo Streamlit
tests/                  tests de cohérence
docs/                   images du README
```

### Limites connues

- Une seule intersection (pas de réseau, pas de tourne-à-gauche).
- Le planificateur connaît la loi des arrivées (sauf dans l'expérience `robustness`).
- La DP n'est exacte que pour le modèle réduit à demande stationnaire, avec files tronquées à 40 véhicules.

Pistes : SUMO comme « monde réel », plusieurs intersections, GNRPA (biais heuristique dans NRPA).
