"""Simulateur « monde réel » : suit chaque véhicule et calcule les métriques.

Nombres aléatoires communs : toutes les arrivées et tous les tirages de départ
sont générés à l'avance à partir de la graine. Deux contrôleurs lancés avec la même
graine voient donc exactement le même trafic : la comparaison est appariée.
"""
from __future__ import annotations

from collections import deque

import numpy as np

from .core import Params, TrafficState, legal_actions, simulate
from .scenarios import Scenario


class Tracker:
    """Suit les véhicules (horodatage d'arrivée en file FIFO) et l'historique des files."""

    def __init__(self, n_lanes: int, warmup: int, record: bool = False):
        self.lanes = [deque() for _ in range(n_lanes)]
        self.warmup = warmup
        self.waits = []  # attentes des véhicules partis (arrivés après le warm-up)
        self.n_arrived = 0
        self.n_departed = 0
        self.queue_sum = 0  # somme des files (véh·s) après le warm-up
        self.n_seconds = 0
        self.max_lane_queue = 0
        self.record = record
        self.history = []  # (t, files, phase, en_transition, départs par voie) par seconde
        self._dep = [0] * n_lanes  # départs de la seconde en cours (pour l'animation)

    def arrive(self, lane, n, t):
        dq = self.lanes[lane]
        for _ in range(n):
            dq.append(t)
        if t >= self.warmup:
            self.n_arrived += n

    def depart(self, lane, t):
        self._dep[lane] += 1
        a = self.lanes[lane].popleft()
        if a >= self.warmup:
            self.waits.append(t - a)
            self.n_departed += 1

    def second(self, s: TrafficState):
        if s.t >= self.warmup:
            tot = sum(s.q)
            self.queue_sum += tot
            self.n_seconds += 1
            m = max(s.q)
            if m > self.max_lane_queue:
                self.max_lane_queue = m
        if self.record:
            self.history.append((s.t, tuple(s.q), s.phase, s.yellow > 0, tuple(self._dep)))
        self._dep = [0] * len(self._dep)


class TrafficEnv:
    def __init__(self, params: Params, scenario: Scenario, seed: int, duration: int = 1800,
                 warmup: int = 300, horizon_buffer: int = 600, record: bool = False):
        self.params = params
        self.scenario = scenario
        self.seed = seed
        self.duration = duration
        self.warmup = warmup
        rng = np.random.default_rng(seed)
        T = duration + horizon_buffer  # marge pour que l'oracle puisse regarder au-delà de la fin
        rates = scenario.rates_matrix(params, 0, T)
        self._arr = rng.poisson(rates).tolist()
        self._u = rng.random(rates.shape).tolist()
        # départ : vert depuis assez longtemps pour pouvoir changer, files vides
        self.state = TrafficState([0] * params.n_lanes, phase=0, tip=params.min_green, yellow=0, t=0)
        self.tracker = Tracker(params.n_lanes, warmup, record)
        self.n_switches = 0

    # --- interface pour les contrôleurs -------------------------------------------------
    def legal_actions(self) -> tuple:
        return legal_actions(self.state, self.params)

    @property
    def done(self) -> bool:
        return self.state.t >= self.duration

    def future_exogenous(self, horizon: int):
        """Arrivées et tirages futurs RÉELS. Réservé au contrôleur « oracle » (borne, non réalisable)."""
        t = self.state.t
        return self._arr[t:t + horizon], self._u[t:t + horizon]

    # --- dynamique ----------------------------------------------------------------------
    def step(self, action: int) -> int:
        legal = self.legal_actions()
        if action not in legal:
            raise ValueError(f"Action {action} illégale dans l'état {self.state} (légales : {legal})")
        if action == 1:
            self.n_switches += 1
        p = self.params
        return simulate(self.state, action, p.decision_interval, self._arr, self._u, self.state.t, p, self.tracker)

    # --- métriques ----------------------------------------------------------------------
    def metrics(self) -> dict:
        tr = self.tracker
        t_end = self.state.t
        # véhicules encore en file à la fin : on compte leur attente jusqu'ici (sinon biais favorable)
        remaining = [t_end - a for dq in tr.lanes for a in dq if a >= self.warmup]
        all_waits = tr.waits + remaining
        horizon_h = max(tr.n_seconds, 1) / 3600
        return {
            "avg_wait": float(np.mean(all_waits)) if all_waits else 0.0,
            "avg_wait_departed": float(np.mean(tr.waits)) if tr.waits else 0.0,
            "max_wait": float(max(all_waits)) if all_waits else 0.0,
            "avg_queue": tr.queue_sum / max(tr.n_seconds, 1),
            "max_lane_queue": tr.max_lane_queue,
            "total_delay": tr.queue_sum,
            "throughput_vph": tr.n_departed / horizon_h,
            "final_queue": sum(self.state.q),
            "n_arrived": tr.n_arrived,
            "n_switches": self.n_switches,
        }
