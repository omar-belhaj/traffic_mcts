"""Programmation dynamique exacte sur le modèle réduit (2 files, une par phase).

But : obtenir la MEILLEURE politique possible pour ce modèle, afin de mesurer
l'écart à l'optimum des méthodes Monte Carlo.

Hypothèses (nécessaires pour que le calcul soit exact et faisable) :
  - Params.reduced() : une seule voie par phase ;
  - demande stationnaire (scénarios balanced / asymmetric) ;
  - files tronquées à q_max (les arrivées au-delà sont perdues ; choisir q_max assez grand) ;
  - critère actualisé (gamma par décision proche de 1).

Astuce : connaissant l'action, le calendrier vert/rouge des 5 prochaines secondes est
déterministe et les deux files évoluent INDÉPENDAMMENT. Le noyau de transition se
factorise : E[V(q0', q1')] = (K0 · V · K1ᵀ)[q0, q1], ce qui rend l'itération de valeur
très rapide (produits de matrices 41×41).
"""
from __future__ import annotations

import math

import numpy as np

from .core import KEEP, SWITCH, Params, legal_actions
from .scenarios import Scenario

CAP = "cap"  # « vert minimum atteint » : au-delà, le temps exact de vert n'a plus d'importance


def _poisson_pmf(lam: float, n: int) -> np.ndarray:
    pmf = np.array([math.exp(-lam) * lam ** a / math.factorial(a) for a in range(n + 1)])
    pmf[-1] += max(0.0, 1.0 - pmf.sum())  # masse de queue regroupée
    return pmf


class DPSolver:
    def __init__(self, params: Params, scenario: Scenario, q_max: int = 40, gamma: float = 0.995,
                 tol: float = 1e-3, max_iter: int = 20000):
        if any(len(ph) != 1 for ph in params.phases):
            raise ValueError("La DP exige le modèle réduit : Params.reduced()")
        if not scenario.stationary:
            raise ValueError("La DP exige une demande stationnaire")
        if params.max_green is not None:
            raise ValueError("La DP ne gère pas max_green")
        self.params, self.Q, self.gamma = params, q_max, gamma
        D, Y = params.decision_interval, params.yellow
        lam = scenario.phase_rates(0)

        # temps de vert possibles au moment d'une décision
        t_switch = D - Y if Y > 0 else D
        self.buckets = []
        t = t_switch
        while t < params.min_green:
            self.buckets.append(t)
            t += D
        self.buckets.append(CAP)

        # noyaux par voie et par calendrier : G = vert 5 s, R = rouge 5 s, S = vert après transition
        patterns = {"G": [1] * D, "R": [0] * D, "S": [0] * Y + [1] * (D - Y)}
        self.K, self.c = [], []
        for lane in range(2):
            R1, G1 = self._one_second(lam[lane], params.sat_flow)
            Ks, cs = {}, {}
            for name, pat in patterns.items():
                M = np.eye(q_max + 1)
                ec = np.zeros(q_max + 1)
                qv = np.arange(q_max + 1, dtype=float)
                for g in pat:
                    M = M @ (G1 if g else R1)
                    ec += M @ qv
                Ks[name], cs[name] = M, ec
            self.K.append(Ks)
            self.c.append(cs)

        self.iterations = self._value_iteration(tol, max_iter)

    # ------------------------------------------------------------------------------------
    def _one_second(self, lam: float, sat: float):
        Q = self.Q
        pmf = _poisson_pmf(lam, Q)
        R = np.zeros((Q + 1, Q + 1))
        G = np.zeros((Q + 1, Q + 1))
        for q in range(Q + 1):
            for a, pa in enumerate(pmf):
                q2 = min(q + a, Q)
                R[q, q2] += pa
                if q2 > 0:
                    G[q, q2 - 1] += pa * sat
                    G[q, q2] += pa * (1 - sat)
                else:
                    G[q, 0] += pa
        return R, G

    def bucket(self, tip: int):
        return tip if tip < self.params.min_green else CAP

    def _next_bucket(self, b, action):
        D, Y = self.params.decision_interval, self.params.yellow
        if action == SWITCH:
            return self.bucket(D - Y if Y > 0 else D)
        return CAP if b == CAP else self.bucket(b + D)

    def _q_value(self, V, ph, b, action):
        if action == KEEP:
            pat = ("G", "R") if ph == 0 else ("R", "G")
            nph = ph
        else:
            pat = ("R", "S") if ph == 0 else ("S", "R")
            nph = 1 - ph
        K0, K1 = self.K[0][pat[0]], self.K[1][pat[1]]
        cost = self.c[0][pat[0]][:, None] + self.c[1][pat[1]][None, :]
        return cost + self.gamma * K0 @ V[(nph, self._next_bucket(b, action))] @ K1.T

    def _value_iteration(self, tol, max_iter) -> int:
        shape = (self.Q + 1, self.Q + 1)
        V = {(ph, b): np.zeros(shape) for ph in (0, 1) for b in self.buckets}
        for it in range(1, max_iter + 1):
            newV, delta = {}, 0.0
            for (ph, b) in V:
                qk = self._q_value(V, ph, b, KEEP)
                newV[(ph, b)] = np.minimum(qk, self._q_value(V, ph, b, SWITCH)) if b == CAP else qk
                delta = max(delta, float(np.abs(newV[(ph, b)] - V[(ph, b)]).max()))
            V = newV
            if delta < tol:
                break
        self.V = V
        # politique : changer si Q(changer) < Q(garder), seulement quand c'est permis
        self.switch = {ph: self._q_value(V, ph, CAP, SWITCH) < self._q_value(V, ph, CAP, KEEP) for ph in (0, 1)}
        return it


class DPController:
    """Applique la politique optimale calculée par DPSolver."""

    name = "dp_optimal"

    def __init__(self, solver: DPSolver):
        self.solver = solver

    def act(self, env) -> int:
        s, sol = env.state, self.solver
        legal = legal_actions(s, sol.params)
        if len(legal) == 1:
            return legal[0]
        q0, q1 = (min(x, sol.Q) for x in s.q)
        return SWITCH if sol.switch[s.phase][q0, q1] else KEEP
