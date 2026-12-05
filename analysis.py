"""Analyse des résultats : figures (results/figures/*.png), tableaux et tests statistiques.

    python analysis.py            # analyse tout ce qui existe dans results/

Statistiques :
  - moyenne ± intervalle de confiance à 95 % (loi de Student) sur les graines ;
  - test de Wilcoxon signé APPARIÉ (même graine = même trafic) contre le contrôleur glouton,
    avec correction de Holm pour les comparaisons multiples.
"""
from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

RES = os.environ.get("RESULTS_DIR", "results")
FIG = os.path.join(RES, "figures")
METRIC = "avg_wait"

# Couleur = identité du contrôleur, identique dans toutes les figures
COLORS = {
    "fixed": "#8a8a8a", "random": "#c2c2c2", "greedy": "#257de0",
    "uct_random": "#f47230", "uct_greedy": "#00b894", "sh": "#f2a600",
    "nrpa": "#ee7fac", "nrpa_oracle": "#6a4ce2", "dp": "#191919",
    "uct_random_rave": "#ec4647", "uct_greedy_rave": "#008a17",
}
LABELS = {
    "fixed": "Feu fixe (Webster)", "random": "Aléatoire", "greedy": "Glouton",
    "uct_random": "UCT + rollout aléatoire", "uct_greedy": "UCT + rollout glouton",
    "sh": "Sequential Halving", "nrpa": "NRPA", "nrpa_oracle": "NRPA oracle",
    "dp": "Optimum (DP)", "uct_random_rave": "UCT-RAVE + rollout aléatoire",
    "uct_greedy_rave": "UCT-RAVE + rollout glouton",
}
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"

plt.rcParams.update({
    "figure.dpi": 130, "savefig.bbox": "tight", "font.size": 10,
    "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK2, "axes.titlecolor": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "xtick.color": INK2, "ytick.color": INK2,
    "legend.frameon": False, "lines.linewidth": 2, "lines.markersize": 6,
})


def ci95(x) -> float:
    x = np.asarray(x, dtype=float)
    return 0.0 if len(x) < 2 else stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))


def summarize(df, by, metric=METRIC):
    g = df.groupby(by)[metric]
    return g.agg(mean="mean", ci=ci95, n="count").reset_index()


def holm(pvals):
    p = np.asarray(pvals, dtype=float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def paired_tests(df, reference="greedy", metric=METRIC):
    """Wilcoxon apparié (par graine) de chaque contrôleur contre `reference`, par scénario."""
    rows = []
    for sc, d in df.groupby("scenario"):
        piv = d.pivot_table(index="seed", columns="controller", values=metric)
        if reference not in piv:
            continue
        for c in piv.columns:
            if c == reference:
                continue
            diff = (piv[c] - piv[reference]).dropna()
            if len(diff) < 5 or np.allclose(diff, 0):
                continue
            p = stats.wilcoxon(diff).pvalue
            rel = 100 * diff.mean() / piv[reference].mean()
            rows.append(dict(scenario=sc, controller=c, reference=reference, mean_diff=diff.mean(),
                             rel_diff_pct=rel, wins=int((diff < 0).sum()), n=len(diff), p=p))
    out = pd.DataFrame(rows)
    if len(out):
        out["p_holm"] = holm(out["p"])
        out["significant"] = out["p_holm"] < 0.05
    return out


def save(fig, name):
    os.makedirs(FIG, exist_ok=True)
    path = os.path.join(FIG, name)
    fig.savefig(path)
    plt.close(fig)
    print("  figure :", path)


def budget_axis(ax, values):
    """Axe log avec graduations lisibles aux budgets testés."""
    from matplotlib.ticker import NullLocator, ScalarFormatter
    ax.set_xscale("log")
    ax.set_xticks(sorted(set(values)))
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_locator(NullLocator())


def legend_below(ax, ncol=4):
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=ncol)


# --- Expériences ----------------------------------------------------------------------------

def analyze_main(df, md):
    order = [c for c in ["fixed", "random", "greedy", "uct_random", "uct_greedy", "sh", "nrpa"]
             if c in df.controller.unique()]
    scen = [s for s in ["balanced", "asymmetric", "peak"] if s in df.scenario.unique()]
    s = summarize(df, ["scenario", "controller"])
    fig, ax = plt.subplots(figsize=(9, 4))
    w = 0.8 / len(order)
    for i, c in enumerate(order):
        d = s[s.controller == c].set_index("scenario").reindex(scen)
        x = np.arange(len(scen)) + (i - (len(order) - 1) / 2) * w
        ax.bar(x, d["mean"], w * 0.9, yerr=d["ci"], color=COLORS[c], label=LABELS[c],
               error_kw=dict(ecolor=INK2, lw=1, capsize=2))
    ax.set_xticks(range(len(scen)), scen)
    ax.set_ylabel("Attente moyenne par véhicule (s)")
    ax.set_title("Comparaison principale (budget 200 simulations, horizon 60 s)")
    ax.grid(axis="x", visible=False)
    legend_below(ax)
    save(fig, "main_avg_wait.png")

    for metric, title in [("avg_wait", "Attente moyenne (s)"), ("avg_queue", "File moyenne (véh)"),
                          ("max_lane_queue", "File max par voie (véh)"), ("max_wait", "Attente max (s)"),
                          ("throughput_vph", "Débit (véh/h)"), ("decision_ms_mean", "Temps par décision (ms)")]:
        t = summarize(df, ["scenario", "controller"], metric)
        t["val"] = t["mean"].map("{:.1f}".format) + " ± " + t["ci"].map("{:.1f}".format)
        piv = t.pivot(index="controller", columns="scenario", values="val").reindex(order)
        md.append(f"\n### {title}\n\n" + piv.to_markdown())

    tests = paired_tests(df, "greedy")
    if len(tests):
        tests.to_csv(os.path.join(RES, "main_tests_vs_greedy.csv"), index=False)
        md.append("\n### Tests appariés contre le glouton (Wilcoxon, correction de Holm)\n\n"
                  + tests.round(4).to_markdown(index=False))


def analyze_budget(df, md):
    methods = [c for c in ["uct_random", "uct_greedy", "sh", "nrpa"] if c in df.controller.unique()]
    scen = sorted(df.scenario.unique())
    for metric, fname, ylabel in [(METRIC, "budget_avg_wait.png", "Attente moyenne (s)"),
                                  ("decision_ms_mean", "budget_decision_time.png", "Temps par décision (ms)")]:
        fig, axes = plt.subplots(1, len(scen), figsize=(5 * len(scen), 3.8), sharey=(metric != METRIC))
        axes = np.atleast_1d(axes)
        for ax, sc in zip(axes, scen):
            d = df[df.scenario == sc]
            for c in methods:
                s = summarize(d[d.controller == c], "budget", metric)
                ax.errorbar(s["budget"], s["mean"], yerr=s["ci"], color=COLORS[c], label=LABELS[c],
                            marker="o", capsize=2)
            if metric == METRIC and "greedy" in d.controller.unique():
                g = d[d.controller == "greedy"][metric].mean()
                ax.axhline(g, color=COLORS["greedy"], ls="--", lw=1.5, label="Glouton")
            budget_axis(ax, d["budget"].dropna())
            ax.set_xlabel("Budget (simulations par décision)")
            ax.set_ylabel(ylabel)
            ax.set_title(sc)
        legend_below(axes[0], ncol=5)
        save(fig, fname)
    s = summarize(df[df.controller.isin(methods)], ["scenario", "controller", "budget"])
    md.append("\n### Attente moyenne selon le budget\n\n"
              + s.pivot_table(index=["scenario", "controller"], columns="budget", values="mean").round(2).to_markdown())


def analyze_uct_params(df, md):
    s = summarize(df, ["c", "horizon"])
    piv = s.pivot(index="c", columns="horizon", values="mean")
    fig, ax = plt.subplots(figsize=(5.5, 4))
    im = ax.imshow(piv.values, cmap="Blues", aspect="auto")
    ax.set_xticks(range(piv.shape[1]), piv.columns)
    ax.set_yticks(range(piv.shape[0]), piv.index)
    ax.set_xlabel("Horizon (s)")
    ax.set_ylabel("Constante d'exploration c")
    ax.grid(False)
    vmid = np.nanmean(piv.values)
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            v = piv.values[i, j]
            ax.text(j, i, f"{v:.1f}", ha="center", va="center", color="white" if v > vmid else INK, fontsize=9)
    fig.colorbar(im, ax=ax, label="Attente moyenne (s)")
    ax.set_title("UCT + rollout glouton (asymétrique, 200 sim.)")
    save(fig, "uct_params_heatmap.png")
    md.append("\n### UCT : attente moyenne selon c (lignes) et l'horizon (colonnes)\n\n" + piv.round(2).to_markdown())


def analyze_dp_gap(df, md):
    scen = sorted(df.scenario.unique())
    fig, axes = plt.subplots(1, len(scen), figsize=(5 * len(scen), 3.8), sharey=True)
    axes = np.atleast_1d(axes)
    rows = []
    for ax, sc in zip(axes, scen):
        d = df[df.scenario == sc]
        opt = d[d.controller == "dp"].set_index("seed")[METRIC]
        for c in ["uct_random", "uct_greedy", "sh", "nrpa"]:
            dc = d[d.controller == c]
            if dc.empty:
                continue
            pts = []
            for b, db in dc.groupby("budget"):
                gap = 100 * (db.set_index("seed")[METRIC] - opt) / opt
                pts.append((b, gap.mean(), ci95(gap.dropna())))
                rows.append(dict(scenario=sc, controller=c, budget=b, gap_pct=gap.mean()))
            pts = np.array(pts)
            ax.errorbar(pts[:, 0], pts[:, 1], yerr=pts[:, 2], color=COLORS[c], label=LABELS[c], marker="o", capsize=2)
        for c in ["greedy", "fixed"]:
            if c in d.controller.unique():
                gap = 100 * (d[d.controller == c].set_index("seed")[METRIC] - opt) / opt
                ax.axhline(gap.mean(), color=COLORS[c], ls="--", lw=1.5, label=LABELS[c])
                rows.append(dict(scenario=sc, controller=c, budget=None, gap_pct=gap.mean()))
        ax.axhline(0, color=INK, lw=1)
        budget_axis(ax, d["budget"].dropna())
        ax.set_xlabel("Budget (simulations par décision)")
        ax.set_ylabel("Écart à l'optimum (%)")
        ax.set_title(f"{sc} — modèle réduit")
    legend_below(axes[0], ncol=3)
    save(fig, "dp_gap.png")
    md.append("\n### Écart à l'optimum DP (%, attente moyenne)\n\n" + pd.DataFrame(rows).round(2).to_markdown(index=False))


def analyze_lines(df, md, xcol, fname, xlabel, title, logx=False):
    fig, ax = plt.subplots(figsize=(6, 3.8))
    for c in df.controller.unique():
        d = df[df.controller == c]
        if d[xcol].isna().all():
            ax.axhline(d[METRIC].mean(), color=COLORS.get(c, INK2), ls="--", lw=1.5, label=LABELS.get(c, c))
            continue
        s = summarize(d, xcol)
        ax.errorbar(s[xcol], s["mean"], yerr=s["ci"], color=COLORS.get(c, INK2), label=LABELS.get(c, c),
                    marker="o", capsize=2)
    if logx:
        budget_axis(ax, df[xcol].dropna())
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Attente moyenne (s)")
    ax.set_title(title)
    legend_below(ax, ncol=2)
    save(fig, fname)
    s = summarize(df, ["controller", xcol])
    md.append(f"\n### {title}\n\n" + s.round(2).to_markdown(index=False))


def analyze_nrpa(df, md):
    df = df.copy()
    df["variant"] = df.controller
    m = df.controller == "nrpa"
    df.loc[m, "variant"] = "nrpa K=" + df.loc[m, "n_scenarios"].astype(int).astype(str)
    variants = ["nrpa_oracle", "nrpa K=1", "nrpa K=4", "nrpa K=8", "uct_greedy"]
    variants = [v for v in variants if v in df.variant.unique()]
    scen = sorted(df.scenario.unique())
    s = summarize(df, ["scenario", "variant"])
    fig, ax = plt.subplots(figsize=(8, 3.8))
    w = 0.8 / len(variants)
    shades = {"nrpa K=1": "#ee7fac", "nrpa K=4": "#e24d8b", "nrpa K=8": "#b8336a"}
    for i, v in enumerate(variants):
        d = s[s.variant == v].set_index("scenario").reindex(scen)
        x = np.arange(len(scen)) + (i - (len(variants) - 1) / 2) * w
        col = COLORS.get(v, shades.get(v, INK2))
        ax.bar(x, d["mean"], w * 0.9, yerr=d["ci"], color=col, label=LABELS.get(v, v),
               error_kw=dict(ecolor=INK2, lw=1, capsize=2))
    ax.set_xticks(range(len(scen)), scen)
    ax.set_ylabel("Attente moyenne (s)")
    ax.set_title("NRPA : futur connu vs futurs échantillonnés (≈200 simulations)")
    ax.grid(axis="x", visible=False)
    legend_below(ax, ncol=5)
    save(fig, "nrpa_variants.png")
    md.append("\n### Variantes NRPA\n\n" + s.round(2).to_markdown(index=False))


def main():
    md = ["# Résumé des résultats\n", "Valeurs : moyenne ± IC 95 % sur les graines. Métrique principale : attente moyenne par véhicule (s)."]
    files = {n: os.path.join(RES, f"{n}.csv") for n in
             ["main", "budget", "uct_params", "dp_gap", "rave", "nrpa", "lost_time", "robustness"]}
    for name, path in files.items():
        if not os.path.exists(path):
            continue
        print(f"[{name}]")
        df = pd.read_csv(path)
        md.append(f"\n## Expérience : {name} ({df.seed.nunique()} graines)")
        if name == "main":
            analyze_main(df, md)
        elif name == "budget":
            analyze_budget(df, md)
        elif name == "uct_params":
            analyze_uct_params(df, md)
        elif name == "dp_gap":
            analyze_dp_gap(df, md)
        elif name == "rave":
            analyze_lines(df, md, "budget", "rave.png", "Budget (simulations par décision)",
                          "UCT avec et sans RAVE (asymétrique)", logx=True)
        elif name == "nrpa":
            analyze_nrpa(df, md)
        elif name == "lost_time":
            analyze_lines(df, md, "p_yellow", "lost_time.png", "Temps perdu par changement (s)",
                          "Effet du temps perdu (asymétrique)")
        elif name == "robustness":
            analyze_lines(df, md, "demand_error", "robustness.png", "Erreur du modèle de demande (+0.3 = surestime de 30 %)",
                          "Robustesse à un modèle de demande faux (asymétrique)")
    with open(os.path.join(RES, "summary.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print("Résumé :", os.path.join(RES, "summary.md"))


if __name__ == "__main__":
    main()
