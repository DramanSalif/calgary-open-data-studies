#!/usr/bin/env python
"""Demo: which channels bring in Calgary's 311 requests, and how they compare.

Data   : "311 Service Requests", City of Calgary Open Data, dataset iahh-g8bj.
         Two snapshots are cached in inputs/: request counts by year and intake
         channel (aggregated on the portal), and the 2019 request rows.
Outputs: results.json and the charts, next to this script: figures/ in English
         and figures/fr/ in French.

    python build.py            # uses the cached snapshots in inputs/
    python build.py --refresh  # downloads them again

The question is an attribution one: when a channel looks better or worse, is it
the channel, or the mix of requests that arrive through it? 2019 is the analysis
year: the last full year before the pandemic, and before the City's channel coding
changed (from 2021 most Web and then Phone requests are recorded as "Other").
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import common as c  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

DATASET = "iahh-g8bj"
YEAR = 2019
CHANNELS = ["Phone", "Web", "App"]          # "Other" is shown, but not compared
MIN_SERVICE_ROWS = 30                       # services with fewer requests in a channel are skipped

# Chart text, per language.
TEXT = {
    "en": {
        "src": "Source: City of Calgary Open Data, 311 Service Requests ({dataset}). Demo analysis by Synaptiq Atelier.",
        "channels": {},
        "coding_note": "From 2021 the City records most\nWeb, then Phone, requests as \"Other\":\nchannel trends stop being comparable",
        "f1_title": "How Calgarians reach 311",
        "f1_sub": "Share of service requests by intake channel, by year requested",
        "days": lambda v, lang: f"{v:.0f} days",
        "days_diff": lambda v, lang: f"{v:+.1f} days",
        "a1_title": "As reported: median days to close",
        "a2_title": "Like for like: days vs the same service's median",
        "f2_title": "Is the channel slow, or is it the requests?",
        "f2_sub": "{year}, closed requests. Right: negative means faster than other channels on the same type of request",
        "all_requests": " All requests: {v}",
        "f3_title": "Which requests people send from the app",
        "f3_sub": "{year}, the 12 most-reported services: share submitted through the 311 app",
        "f2_left": 0.07,
        "f3_left": 0.38,
        "services": {},
    },
    "fr": {
        "src": "Source : Données ouvertes de la Ville de Calgary, 311 Service Requests ({dataset}). Analyse de démonstration de Synaptiq Atelier.",
        "channels": {"Phone": "Téléphone", "Web": "Web", "App": "Application", "Other": "Autre"},
        "coding_note": "À partir de 2021, la Ville enregistre la plupart\ndes demandes Web, puis téléphoniques, comme « Autre » :\nles tendances par canal ne sont plus comparables",
        "f1_title": "Comment la population de Calgary joint le 311",
        "f1_sub": "Part des demandes de service par canal de réception, selon l'année de la demande",
        # French puts "jour" in the singular below 2.
        "days": lambda v, lang: f"{c.num(v, 0, lang)} {'jour' if abs(v) < 2 else 'jours'}",
        "days_diff": lambda v, lang: f"{'+' if v >= 0 else '−'}{c.num(abs(v), 1, lang)} {'jour' if abs(v) < 2 else 'jours'}",
        "a1_title": "Chiffres bruts : délai médian de fermeture",
        "a2_title": "À travail égal : écart avec la médiane du service",
        "f2_title": "Le canal est-il lent, ou est-ce le type de demandes?",
        "f2_sub": "{year}, demandes fermées. À droite : une valeur négative signifie plus rapide que les autres canaux pour le même type de demande",
        "all_requests": " Toutes les demandes : {v}",
        "f3_title": "Les demandes que les gens envoient par l'application",
        "f3_sub": "{year}, les 12 services les plus signalés : part soumise par l'application 311",
        "f2_left": 0.11,
        "f3_left": 0.42,
        "services": {
            "311 Contact Us": "311 – Nous joindre (Contact Us)",
            "Corporate - Graffiti Concerns": "Ville – Graffitis",
            "CBS Inspection - Residential Improvement Project - RIP": "Inspection CBS – Rénovation résidentielle (RIP)",
            "WRS - Waste - Residential": "Déchets et recyclage – Déchets résidentiels",
            "Roads - Streetlight Maintenance": "Voirie – Entretien des lampadaires",
            "CBS Inspection - Commercial or Multi-Family": "Inspection CBS – Commercial ou multilogement",
            "Parks - Tree Concern - WAM": "Parcs – Préoccupation concernant un arbre (WAM)",
            "Bylaw - Snow and Ice on Sidewalk": "Règlements – Neige et glace sur le trottoir",
            "CBS Inspection - Electrical": "Inspection CBS – Électricité",
            "Finance - ONLINE TIPP Agreement Request": "Finances – Adhésion en ligne au TIPP",
            "WRS - Cart Management": "Déchets et recyclage – Gestion des bacs",
            "Finance - Property Tax Account Inquiry": "Finances – Compte d'impôt foncier (renseignements)",
        },
    },
}


def _short(label: str) -> str:
    return label if len(label) <= 56 else label[:54] + "…"


def draw(lang, r, share, raw, adj, within, d) -> None:
    """Draw the three charts in one language."""
    T = TEXT[lang]
    fig_dir = c.figures_dir(HERE, lang)
    src = T["src"].format(dataset=DATASET)
    name = lambda ch: T["channels"].get(ch, ch)  # noqa: E731

    # Figure 1: channel share by year, with the coding change marked.
    fig, ax = plt.subplots(figsize=(11, 5.4))
    years = share.index.astype(int)
    order = ["Phone", "Web", "App", "Other"]
    colors = {"Phone": c.SERIES[0], "Web": c.SERIES[1], "App": c.SERIES[2], "Other": c.INK_2}
    for ch in order:
        if ch not in share:
            continue
        ls = (0, (2, 2)) if ch == "Other" else "-"
        ax.plot(years, share[ch].values, color=colors[ch], ls=ls, marker="o", ms=6, mec=c.SURFACE, mew=2, label=name(ch))
    ax.axvspan(2020.5, years.max() + 0.5, color=c.GRID, alpha=0.6, lw=0)
    ax.text(2020.7, 0.97, T["coding_note"], fontsize=9.5, color=c.INK_2, va="top")
    ax.set_xlim(years.min() - 0.5, years.max() + 0.5)
    ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(c.pct_axis(lang))
    ax.set_xticks(years, [str(y) for y in years])
    ax.legend(loc="upper center", ncols=4, bbox_to_anchor=(0.32, 1.0))
    c.heading(fig, T["f1_title"], T["f1_sub"])
    fig.subplots_adjust(left=0.06, right=0.98, top=0.84, bottom=0.12)
    c.source_note(fig, src)
    c.save(fig, fig_dir, "01_channel_share")

    # Figure 2: raw versus mix-adjusted days to close, as two panels with their own scales.
    chs = [ch for ch in CHANNELS if ch in adj]
    raw_med = [float(raw.loc[ch, "median"]) for ch in chs]
    adj_diff = [adj[ch]["weighted_median_diff_days"] for ch in chs]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={"wspace": 0.35})
    y = np.arange(len(chs))
    a1.barh(y, raw_med, height=0.55, color=c.SERIES[0])
    for yi, v in zip(y, raw_med):
        a1.text(v + 0.05, yi, T["days"](v, lang), va="center", fontsize=9.5, color=c.INK)
    a1.set_xlim(0, max(raw_med) * 1.35)
    a1.set_title(T["a1_title"], fontsize=11.5, loc="left", pad=10)
    a2.barh(y, adj_diff, height=0.55, color=c.SERIES[0])
    for yi, v in zip(y, adj_diff):
        a2.text(v + (0.03 if v >= 0 else -0.03), yi, T["days_diff"](v, lang), va="center",
                ha="left" if v >= 0 else "right", fontsize=9.5, color=c.INK)
    a2.axvline(0, color=c.AXIS, lw=1)
    lim = max(abs(v) for v in adj_diff) * 1.8
    a2.set_xlim(-lim, lim)
    a2.set_title(T["a2_title"], fontsize=11.5, loc="left", pad=10)
    for a in (a1, a2):
        a.set_yticks(y, [name(ch) for ch in chs])
        a.invert_yaxis()
        a.grid(axis="y", visible=False)
        a.grid(axis="x", visible=True)
        if lang != "en":
            # Like matplotlib's default (0.25, -0.5, 1), with a decimal comma and a true minus sign.
            a.xaxis.set_major_formatter(FuncFormatter(lambda v, _pos=None: f"{v:g}".replace(".", ",").replace("-", "−")))
    c.heading(fig, T["f2_title"], T["f2_sub"].format(year=YEAR))
    fig.subplots_adjust(left=T["f2_left"], right=0.97, top=0.76, bottom=0.14)
    c.source_note(fig, src)
    c.save(fig, fig_dir, "02_days_to_close")

    # Figure 3: what share of each top service arrives by app.
    fig, ax = plt.subplots(figsize=(11, 5.6))
    app = within["App"].sort_values()
    yy = np.arange(len(app))
    ax.barh(yy, app.values, height=0.6, color=c.SERIES[2])
    for yi, v in zip(yy, app.values):
        ax.text(v + 0.005, yi, c.pct(v, 0, lang), va="center", fontsize=9, color=c.INK)
    app_all = float((d["source"] == "App").mean())
    ax.axvline(app_all, color=c.INK_2, lw=1.5, ls=(0, (6, 4)))
    ax.text(app_all, len(app) - 0.4, T["all_requests"].format(v=c.pct(app_all, 0, lang)), color=c.INK_2, fontsize=9.5, va="bottom")
    ax.set_yticks(yy, [_short(s if lang == "en" else T["services"][s]) for s in app.index])
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.xaxis.set_major_formatter(c.pct_axis(lang))
    c.heading(fig, T["f3_title"], T["f3_sub"].format(year=YEAR))
    fig.subplots_adjust(left=T["f3_left"], right=0.97, top=0.84, bottom=0.1)
    c.source_note(fig, src)
    c.save(fig, fig_dir, "03_app_share_by_service")


def load(refresh: bool):
    inputs = os.path.join(HERE, "inputs")
    yearly = c.fetch(DATASET, {
        "$select": "date_extract_y(requested_date) as year, source, count(*) as requests",
        "$where": "requested_date >= '2012-01-01' and requested_date < '2026-01-01'",
        "$group": "year, source",
        "$order": "year, source",
    }, inputs, "requests_by_year_channel", refresh)
    rows = c.fetch(DATASET, {
        "$select": "requested_date, closed_date, status_description, source, service_name",
        "$where": f"requested_date >= '{YEAR}-01-01' and requested_date < '{YEAR + 1}-01-01'",
        "$order": "service_request_id",
    }, inputs, f"requests_{YEAR}", refresh)
    return yearly, rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    c.style()
    yearly, rows = load(args.refresh)
    r = {"source": f"City of Calgary Open Data, 311 Service Requests ({DATASET})", "analysis_year": YEAR}

    # ---- Channel mix by year -------------------------------------------------------
    pivot = yearly.pivot_table(index="year", columns="source", values="requests", aggfunc="sum").fillna(0)
    share = pivot.div(pivot.sum(axis=1), axis=0)
    r["requests_by_year"] = {int(y): int(v) for y, v in pivot.sum(axis=1).items()}
    r["channel_share_by_year"] = {int(y): {k: float(v) for k, v in row.items()} for y, row in share.iterrows()}

    # ---- 2019 rows -------------------------------------------------------------------
    d = rows.copy()
    d["requested_date"] = pd.to_datetime(d["requested_date"])
    d["closed_date"] = pd.to_datetime(d["closed_date"])
    r["rows_2019"] = int(len(d))
    d = d[~d["status_description"].fillna("").str.contains("Duplicate|DELETED", case=False)]
    r["rows_2019_excl_duplicates"] = int(len(d))
    closed = d[d["status_description"].eq("Closed") & d["closed_date"].notna()].copy()
    closed["days"] = (closed["closed_date"] - closed["requested_date"]).dt.days
    closed = closed[closed["days"] >= 0]
    r["closed_2019"] = int(len(closed))
    r["share_closed_same_day"] = float((closed["days"] == 0).mean())

    by_channel = d["source"].value_counts()
    r["channel_counts_2019"] = {k: int(v) for k, v in by_channel.items()}

    # Raw comparison: median days to close per channel.
    raw = closed.groupby("source")["days"].agg(["median", "mean", "count"])
    r["raw_days_to_close"] = {k: {"median": float(v["median"]), "mean": float(v["mean"]), "closed": int(v["count"])}
                              for k, v in raw.iterrows()}

    # Mix-adjusted comparison: within each service, how a channel's median compares with
    # that service's median across all channels; then averaged over the channel's requests.
    svc_median = closed.groupby("service_name")["days"].median()
    cell = closed.groupby(["source", "service_name"])["days"].agg(["median", "count"]).reset_index()
    cell = cell[cell["count"] >= MIN_SERVICE_ROWS]
    cell["svc_median"] = cell["service_name"].map(svc_median)
    cell["diff_days"] = cell["median"] - cell["svc_median"]
    adj = {}
    for ch in CHANNELS + ["Other"]:
        sub = cell[cell["source"] == ch]
        if sub.empty:
            continue
        w = sub["count"]
        adj[ch] = {
            "weighted_median_diff_days": float(np.average(sub["diff_days"], weights=w)),
            "services_compared": int(len(sub)),
            "share_of_channel_requests_covered": float(w.sum() / raw.loc[ch, "count"]),
        }
    r["mix_adjusted_days_vs_service_median"] = adj

    # What each channel carries: top services by channel and how concentrated it is.
    top = {}
    for ch in CHANNELS:
        vc = d.loc[d["source"] == ch, "service_name"].value_counts()
        top[ch] = {"top5": [(k, int(v), float(v / vc.sum())) for k, v in vc.head(5).items()],
                   "top5_share": float(vc.head(5).sum() / vc.sum()),
                   "distinct_services": int(vc.size)}
    r["channel_top_services"] = top

    # Channel share within the most-reported services (for the "which channel suits which
    # request" table).
    vc_all = d["service_name"].value_counts()
    top_services = vc_all.head(12).index
    within = (d[d["service_name"].isin(top_services)]
              .groupby("service_name")["source"].value_counts(normalize=True).unstack().fillna(0))
    within = within.reindex(top_services)
    r["channel_share_within_top_services"] = {s: {k: float(v) for k, v in row.items()} for s, row in within.iterrows()}

    # Why the raw App number looks slow: its share of slow, seasonal work.
    slow = svc_median.sort_values(ascending=False)
    big_slow = [s for s in slow.index if vc_all.get(s, 0) >= 2000][:5]
    r["slow_high_volume_services"] = {s: {"median_days": float(svc_median[s]), "requests": int(vc_all[s]),
                                          "app_share": float(within.loc[s, "App"]) if s in within.index else
                                          float((d.loc[d["service_name"] == s, "source"] == "App").mean())}
                                      for s in big_slow}
    c.write_results(HERE, r)

    for lang in c.LANGS:
        draw(lang, r, share, raw, adj, within, d)

    print(f"{r['rows_2019']} rows in {YEAR}; raw {r['raw_days_to_close']}; adjusted {adj}")


if __name__ == "__main__":
    main()
