# Contrôle adaptatif des feux de circulation par recherche Monte Carlo

Projet du cours **Monte Carlo Search and Games** (M2 IA, Université Paris Dauphine–PSL).

**Question étudiée :** sur une intersection à trafic aléatoire, la recherche Monte Carlo
(UCT, Sequential Halving, NRPA) réduit-elle le temps d'attente par rapport aux stratégies
classiques, et comment le budget de simulations, la politique de rollout et l'exactitude du
modèle de demande influencent-ils ce résultat ?

![Démo : contrôleur glouton (à gauche) et UCT (à droite) sur exactement le même trafic](docs/demo.png)

*Démo Streamlit : deux contrôleurs côte à côte sur le même trafic. Le glouton change souvent de phase et paie
le temps perdu à chaque changement ; UCT simule des centaines de futurs possibles avant chaque décision.*

## Aperçu des résultats

![Attente moyenne par véhicule selon le contrôleur et le scénario](docs/main_avg_wait.png)

*Résultats préliminaires (5 graines, épisodes de 15 min) : les méthodes Monte Carlo réduisent l'attente
moyenne d'environ 10 à 25 % par rapport au contrôleur glouton. Figure à mettre à jour avec le run complet (30 graines).*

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
