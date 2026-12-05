"""MCTS / UCT en boucle ouverte (open-loop), avec option RAVE.

Boucle ouverte : les nœuds de l'arbre correspondent à des SÉQUENCES D'ACTIONS, pas à
des états. À chaque itération on tire un nouveau futur (arrivées aléatoires) et on
rejoue la séquence dessus : la valeur d'un nœud est donc une moyenne sur l'aléa.
C'est le choix standard quand les transitions sont stochastiques (un arbre sur les
états exploserait : presque chaque tirage donne un état différent).

Une itération :
  1. sélection   : descendre l'arbre avec UCB1 (valeurs normalisées dans [0, 1]) ;
  2. expansion   : ajouter un enfant non encore essayé ;
  3. rollout     : finir l'horizon avec une politique (aléatoire ou gloutonne) ;
  4. rétropropagation du retour G = -coût.
Décision finale : l'action racine la plus visitée.

RAVE (option) : chaque nœud garde aussi des statistiques AMAF (« all moves as first ») :
une action est créditée si elle a été jouée n'importe où plus bas dans la simulation.
Ici l'hypothèse de RAVE (« une action vaut à peu près la même chose quel que soit le
moment ») est discutable : c'est justement ce que l'expérience RAVE teste.
"""
from __future__ import annotations

import math
import random

from .core import Params, legal_actions, simulate
from .model import PlannerModel, make_rollout_policy, play_policy


class Node:
    __slots__ = ("children", "N", "W", "amaf_N", "amaf_W")

    def __init__(self):
        self.children = {}
        self.N = 0
        self.W = 0.0
        self.amaf_N = {}
        self.amaf_W = {}


class UCTController:
    def __init__(self, params: Params, model: PlannerModel, n_sims: int = 200, horizon: int = 60,
                 c: float = 0.7, rollout: str = "greedy", gamma: float = 1.0, rave: bool = False,
                 rave_k: float = 300.0, terminal_weight: float = 0.0, seed: int = 0):
        self.params = params
        self.model = model
        self.n_sims = n_sims
        dI = params.decision_interval
        self.horizon = max(dI, dI * round(horizon / dI))
        self.c = c
        self.gamma = gamma
        self.rave = rave
        self.rave_k = rave_k
        self.terminal_weight = terminal_weight
        self.prng = random.Random(seed)
        self.rollout_name = rollout
        self.policy = make_rollout_policy(rollout, params, self.prng)
        self.name = f"uct_{rollout}" + ("_rave" if rave else "")
        self.last_stats = None  # statistiques de la racine à la dernière décision (pour l'analyse)

    # ------------------------------------------------------------------------------------
    def act(self, env) -> int:
        p = self.params
        s0 = env.state
        legal0 = legal_actions(s0, p)
        if len(legal0) == 1:  # décision forcée : pas besoin de chercher
            return legal0[0]

        H, dI, gamma = self.horizon, p.decision_interval, self.gamma
        root = Node()
        self.gmin, self.gmax = math.inf, -math.inf

        for _ in range(self.n_sims):
            arr, u = self.model.sample(s0.t, H)
            s = s0.copy()
            node, path, acts = root, [root], []
            k, cost, disc = 0, 0.0, 1.0

            # 1-2. sélection + expansion
            while k < H:
                legal = legal_actions(s, p)
                untried = [a for a in legal if a not in node.children]
                if untried:
                    a = untried[0] if len(untried) == 1 else self.prng.choice(untried)
                    child = Node()
                    node.children[a] = child
                else:
                    a = self._select(node, legal)
                    child = node.children[a]
                cost += disc * simulate(s, a, dI, arr, u, k, p)
                disc *= gamma
                k += dI
                acts.append(a)
                path.append(child)
                node = child
                if untried:
                    break

            # 3. rollout
            c_roll, disc = play_policy(s, k, H, arr, u, p, self.policy, gamma, disc,
                                       acts if self.rave else None)
            cost += c_roll + disc * self.terminal_weight * sum(s.q)

            # 4. rétropropagation
            G = -cost
            if G < self.gmin:
                self.gmin = G
            if G > self.gmax:
                self.gmax = G
            for n in path:
                n.N += 1
                n.W += G
            if self.rave:
                for d, n in enumerate(path):
                    for a in set(acts[d:]):
                        n.amaf_N[a] = n.amaf_N.get(a, 0) + 1
                        n.amaf_W[a] = n.amaf_W.get(a, 0.0) + G

        self.last_stats = {a: (ch.N, ch.W / ch.N) for a, ch in root.children.items()}
        best = max(root.children.items(), key=lambda kv: (kv[1].N, kv[1].W / kv[1].N))
        return best[0]

    # ------------------------------------------------------------------------------------
    def _norm(self, v: float) -> float:
        span = self.gmax - self.gmin
        return 0.5 if span <= 0 else (v - self.gmin) / span

    def _select(self, node: Node, legal) -> int:
        log_n = math.log(node.N)
        best_a, best_score = None, -math.inf
        for a in legal:
            ch = node.children[a]
            q = self._norm(ch.W / ch.N)
            if self.rave:
                na = node.amaf_N.get(a, 0)
                if na:
                    q_amaf = self._norm(node.amaf_W[a] / na)
                    beta = math.sqrt(self.rave_k / (3 * ch.N + self.rave_k))
                    q = (1 - beta) * q + beta * q_amaf
            score = q + self.c * math.sqrt(log_n / ch.N)
            if score > best_score:
                best_a, best_score = a, score
        return best_a
