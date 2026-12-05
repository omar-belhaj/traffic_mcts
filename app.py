"""Démo interactive : deux contrôleurs côte à côte sur EXACTEMENT le même trafic.

    streamlit run app.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from trafficmcts import Params, constant, get_scenario, run_episode

NAMES = {
    "fixed": "Feu fixe (Webster)", "random": "Aléatoire", "greedy": "Glouton (file la plus longue)",
    "uct_random": "UCT + rollout aléatoire", "uct_greedy": "UCT + rollout glouton",
    "uct_greedy_rave": "UCT-RAVE + rollout glouton", "sh": "Sequential Halving",
    "nrpa": "NRPA", "nrpa_oracle": "NRPA oracle (connaît le futur)",
}

st.set_page_config(page_title="Feux adaptatifs par Monte Carlo", layout="wide")
st.title("Contrôle adaptatif des feux par recherche Monte Carlo")
st.caption("Intersection à 4 branches, 2 phases (Nord-Sud / Est-Ouest). Les deux contrôleurs voient "
           "exactement les mêmes arrivées de véhicules (même graine).")

with st.sidebar:
    st.header("Trafic")
    scen_name = st.selectbox("Scénario", ["balanced", "asymmetric", "peak", "personnalisé"],
                             format_func=lambda s: {"balanced": "Équilibré", "asymmetric": "Asymétrique",
                                                    "peak": "Heure de pointe", "personnalisé": "Personnalisé"}[s])
    if scen_name == "personnalisé":
        ns = st.slider("Nord-Sud (véh/h par voie)", 50, 1000, 700, 50)
        ew = st.slider("Est-Ouest (véh/h par voie)", 50, 1000, 300, 50)
        scen_spec = ("custom", ns / 3600, ew / 3600)
    else:
        scen_spec = (scen_name,)
    duration = st.slider("Durée simulée (s)", 300, 1800, 900, 60)
    seed = st.number_input("Graine", 0, 10_000, 0)

    st.header("Contrôleurs")
    keys = list(NAMES)
    ctrl_a = st.selectbox("Contrôleur A", keys, index=keys.index("greedy"), format_func=NAMES.get)
    ctrl_b = st.selectbox("Contrôleur B", keys, index=keys.index("uct_greedy"), format_func=NAMES.get)

    st.header("Paramètres")
    budget = st.slider("Budget Monte Carlo (simulations / décision)", 10, 1000, 200, 10)
    horizon = st.slider("Horizon de planification (s)", 20, 120, 60, 10)
    yellow = st.slider("Temps perdu par changement (s)", 0, 4, 4)
    min_green = st.slider("Vert minimum (s)", 5, 30, 10, 5)
    run = st.button("Lancer la simulation", type="primary")


@st.cache_data(show_spinner=False)
def simulate_cached(ctrl, scen_spec, seed, duration, budget, horizon, yellow, min_green):
    scenario = constant(scen_spec[1], scen_spec[2]) if scen_spec[0] == "custom" else get_scenario(scen_spec[0])
    params = Params(yellow=yellow, min_green=min_green)
    return run_episode(ctrl, params, scenario, int(seed), duration=duration, warmup=0, record=True,
                       budget=budget, horizon=horizon)


if run:
    with st.spinner("Simulation en cours..."):
        args = (scen_spec, seed, duration, budget, horizon, yellow, min_green)
        st.session_state["res"] = (ctrl_a, ctrl_b, simulate_cached(ctrl_a, *args), simulate_cached(ctrl_b, *args))

if "res" not in st.session_state:
    st.info("Choisis les paramètres à gauche puis clique sur « Lancer la simulation ».")
    st.stop()

a_name, b_name, ra, rb = st.session_state["res"]

# --- Métriques -----------------------------------------------------------------------------
cols = st.columns(2)
for col, name, r, other in [(cols[0], a_name, ra, rb), (cols[1], b_name, rb, ra)]:
    with col:
        st.subheader(NAMES[name])
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Attente moy. (s)", f"{r['avg_wait']:.1f}", f"{r['avg_wait'] - other['avg_wait']:+.1f}",
                  delta_color="inverse")
        c2.metric("File moy. (véh)", f"{r['avg_queue']:.1f}", f"{r['avg_queue'] - other['avg_queue']:+.1f}",
                  delta_color="inverse")
        c3.metric("File max (véh)", r["max_lane_queue"])
        c4.metric("Temps / décision", f"{r['decision_ms_mean']:.0f} ms")

# --- Animation -----------------------------------------------------------------------------
TEMPLATE = (Path(__file__).parent / "trafficmcts" / "intersection.html").read_text(encoding="utf-8")


def pack(r):
    # par seconde : [files, phase, en_transition, départs par voie]
    return [[list(h[1]), h[2], int(h[3]), list(h[4])] for h in r["history"]]


payload = json.dumps({"a": {"name": NAMES[a_name], "h": pack(ra)}, "b": {"name": NAMES[b_name], "h": pack(rb)}},
                     separators=(",", ":"))
html = TEMPLATE.replace("__DATA__", payload)
st.subheader("Simulation")
if hasattr(st, "iframe"):  # Streamlit récent
    st.iframe(html, height=600)
else:  # anciennes versions
    components.html(html, height=600)

# --- Courbes -------------------------------------------------------------------------------
st.subheader("Véhicules en attente au cours du temps")
T = min(len(ra["history"]), len(rb["history"]))
df = pd.DataFrame({
    NAMES[a_name]: [sum(h[1]) for h in ra["history"][:T]],
    NAMES[b_name] + " " if a_name == b_name else NAMES[b_name]: [sum(h[1]) for h in rb["history"][:T]],
}, index=pd.Index(range(T), name="temps (s)"))
st.line_chart(df.rolling(15, min_periods=1).mean(), color=["#257de0", "#f47230"],
              x_label="temps (s)", y_label="véhicules en attente (moyenne glissante 15 s)")

with st.expander("Comment lire cette démo"):
    st.markdown(
        "- Chaque **voiture** est un véhicule en attente ; au-delà de la place visible, une pastille indique le nombre restant. "
        "Les voitures qui traversent sont celles qui partent pendant la seconde en cours.\n"
        "- À chaque changement de phase, 4 s sont perdues (jaune + rouge) : personne ne passe.\n"
        "- Le **glouton** donne le vert à la phase la plus chargée dès que possible ; il change souvent "
        "et paie ce temps perdu. **MCTS** simule des centaines de futurs possibles avant chaque décision "
        "et peut choisir d'attendre que la file au vert se vide.\n"
        "- Le **retard cumulé** (véh·s) est exactement la somme des temps d'attente : c'est le coût optimisé."
    )
