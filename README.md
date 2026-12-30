# Contrôle adaptatif des feux de circulation par recherche Monte Carlo

Projet du cours **Monte Carlo Search and Games** (M2 IA, Université Paris Dauphine–PSL).

**Question étudiée :** sur une intersection à trafic aléatoire, la recherche Monte Carlo
(UCT, Sequential Halving, NRPA) réduit-elle le temps d'attente par rapport aux stratégies
classiques, et comment le budget de simulations, la politique de rollout et l'exactitude du
modèle de demande influencent-ils ce résultat ?

![Animation : contrôleur glouton (à gauche) et Sequential Halving (à droite) sur exactement le même trafic](docs/demo.gif)

*Heure de pointe, 5 minutes de simulation (t = 1000 à 1300 s, graine 0), mêmes arrivées de véhicules des deux côtés.
Le glouton change souvent de phase et paie le temps perdu à chaque changement ; Sequential Halving simule
des centaines de futurs possibles avant chaque décision et garde le vert quand c'est rentable.
Les indicateurs (attente moyenne, file moyenne, file maximale) sont calculés en direct sur l'extrait affiché ;
le temps par décision est la moyenne du run complet. Résultats sur l'ensemble des graines : voir [Résultats](#résultats).*

## Résultats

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

### Principaux constats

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

## Installation

```bash
python -m venv .venv && source .venv/bin/activate     # Windows : .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q                                   # vérifie que tout fonctionne (~1 s)
```

## Utilisation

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

Pour analyser les résultats rapides : `python experiments.py all --quick --out results`.

## Le modèle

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

## Les contrôleurs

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

## Rigueur expérimentale

- **Nombres aléatoires communs** : pour une graine donnée, tous les contrôleurs voient exactement les mêmes arrivées → comparaisons **appariées**.
- Le planificateur utilise son **propre** générateur aléatoire (il ne voit jamais le vrai futur, sauf l'oracle).
- Warm-up de 5 min exclu des métriques ; l'attente des véhicules encore en file à la fin est comptée.
- Moyennes ± IC 95 % ; test de **Wilcoxon apparié** contre le glouton avec **correction de Holm**.

## Expériences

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

## Structure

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

## Limites connues

- Une seule intersection (pas de réseau, pas de tourne-à-gauche).
- Le planificateur connaît la loi des arrivées (sauf dans l'expérience `robustness`).
- La DP n'est exacte que pour le modèle réduit à demande stationnaire, avec files tronquées à 40 véhicules.

Pistes : SUMO comme « monde réel », plusieurs intersections, GNRPA (biais heuristique dans NRPA).
