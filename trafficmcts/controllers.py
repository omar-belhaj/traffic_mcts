"""Fabrique de contrôleurs : un nom + des options -> un objet avec une méthode act(env)."""
from __future__ import annotations

from .baselines import FixedTimeController, GreedyController, RandomController, webster_greens
from .core import Params
from .dp import DPController, DPSolver
from .model import PlannerModel
from .nrpa import NRPAController
from .scenarios import Scenario
from .sequential_halving import SequentialHalvingController
from .uct import UCTController

CONTROLLERS = [
    "fixed", "random", "greedy",
    "uct_random", "uct_greedy", "uct_random_rave", "uct_greedy_rave",
    "sh", "nrpa", "nrpa_oracle", "dp",
]

_DP_CACHE = {}


def make_controller(name: str, params: Params, scenario: Scenario, seed: int, duration: int = 1800,
                    budget: int = 200, horizon: int = 60, demand_error: float = 0.0, **kw):
    """Construit un contrôleur.

    budget : nombre de simulations (rollouts) par décision, unité commune à toutes les
             méthodes Monte Carlo pour que la comparaison soit équitable.
    seed   : graine du planificateur, distincte de celle du trafic réel.
    """
    planner_seed = seed * 7919 + 17
    model = PlannerModel(params, scenario, demand_error=demand_error, seed=planner_seed)

    if name == "fixed":
        return FixedTimeController(params, kw.get("greens") or webster_greens(params, scenario, duration))
    if name == "random":
        return RandomController(params, seed=planner_seed)
    if name == "greedy":
        return GreedyController(params, threshold=kw.get("threshold", 0.0))

    if name.startswith("uct_"):
        rollout = "random" if name.startswith("uct_random") else "greedy"
        return UCTController(params, model, n_sims=budget, horizon=horizon, c=kw.get("c", 0.7),
                             rollout=rollout, gamma=kw.get("gamma", 1.0), rave=name.endswith("_rave"),
                             rave_k=kw.get("rave_k", 300.0), seed=planner_seed)
    if name == "sh":
        return SequentialHalvingController(params, model, budget=budget, horizon=horizon,
                                           max_wait=kw.get("max_wait", 4), rollout=kw.get("rollout", "greedy"),
                                           seed=planner_seed)
    if name in ("nrpa", "nrpa_oracle"):
        oracle = name == "nrpa_oracle"
        K = 1 if oracle else kw.get("n_scenarios", 1)
        level = kw.get("level", 2)
        # même budget en simulations : N^level playouts × K scénarios ≈ budget
        N = kw.get("iterations") or max(2, round((budget / K) ** (1 / level)))
        return NRPAController(params, model, level=level, iterations=N, horizon=horizon,
                              alpha=kw.get("alpha", 1.0), n_scenarios=K, oracle=oracle, seed=planner_seed)
    if name == "dp":
        key = (params, scenario.name, kw.get("q_max", 40))
        if key not in _DP_CACHE:
            _DP_CACHE[key] = DPSolver(params, scenario, q_max=kw.get("q_max", 40))
        return DPController(_DP_CACHE[key])
    raise ValueError(f"Contrôleur inconnu : {name}. Disponibles : {CONTROLLERS}")
