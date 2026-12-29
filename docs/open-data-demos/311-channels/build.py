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

CORRECTED 2026-12-28. The first version averaged, over services, the gap between a channel's
median and the service's median, and reported the app as 0.6 days faster. Three services made
most of that figure. The comparison is now: what would the phone's median be with the app's mix
of requests? See with_mix_of(). "Contact Us" messages are left out: see MESSAGES.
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
MIN_SERVICE_ROWS = 30                       # services with fewer closed requests in a channel are skipped
SLOW_DAYS = 7                               # a "slow" service: median of a week or more
# Messages, not service jobs: a third of the app's were never closed, and the phone has only 86.
MESSAGES = "311 Contact Us"

# Chart text, per language.
TEXT = {
    "en": {
        "src": "Source: City of Calgary Open Data, 311 Service Requests ({dataset}). Demo analysis by Synaptiq Atelier.",
        "channels": {},
        "coding_note": "From 2021 the City records most\nWeb, then Phone, requests as \"Other\":\nchannel trends stop being comparable",
        "f1_title": "How Calgarians reach 311",
        "f1_sub": "Share of service requests by intake channel, by year requested",
        "days": lambda v, lang: f"{v:.1f} days",
        "bars": ["Phone,\nas reported", "Phone, with the\napp's mix of requests", "App"],
        "f2_title": "The 311 app wasn't slower. It got slower kinds of requests.",
        "f2_sub": "Median days to close a 311 request in Calgary, {year}",
        "f2_note": "Closed requests in {n} service types with at least {m} in each channel. General \"Contact Us\" messages are left out.",
        "all_requests": " All requests: {v}",
        "f3_title": "Which requests people send from the app",
        "f3_sub": "{year}, the 12 most-reported services: share submitted through the 311 app",
        "f3_left": 0.38,
        "services": {},
    },
    "fr": {
        "src": "Source : Données ouvertes de la Ville de Calgary, 311 Service Requests ({dataset}). Analyse de démonstration de Synaptiq Atelier.",
        "channels": {"Phone": "Téléphone", "Web": "Web", "App": "Application", "Other": "Autre"},
        "coding_note": "À partir de 2021, la Ville enregistre la plupart\ndes demandes Web, puis téléphoniques, comme « Autre » :\nles tendances par canal ne sont plus comparables",
        "f1_title": "Comment la population de Calgary joint le 311",
        "f1_sub": "Part des demandes de service par canal de réception, selon l'année de la demande",
        "days": lambda v, lang: f"{c.num(v, 1, lang)} jours",
        "bars": ["Téléphone,\nchiffres bruts", "Téléphone, avec les\ndemandes de l'application", "Application"],
        "f2_title": "L'application 311 n'était pas plus lente : ses demandes l'étaient.",
        "f2_sub": "Délai médian de fermeture d'une demande 311 à Calgary, {year}, en jours",
        "f2_note": "Demandes fermées de {n} types de service comptant au moins {m} demandes par canal. Messages généraux « Contact Us » exclus.",
        "all_requests": " Toutes les demandes : {v}",
        "f3_title": "Les demandes que les gens envoient par l'application",
        "f3_sub": "{year}, les 12 services les plus signalés : part soumise par l'application 311",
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


def weighted_median(values: pd.Series, weights: pd.Series) -> float:
    order = np.argsort(values.to_numpy(), kind="stable")
    cumulative = weights.to_numpy()[order].cumsum()
    return float(values.to_numpy()[order][np.searchsorted(cumulative, cumulative[-1] / 2)])


def with_mix_of(closed: pd.DataFrame, target: str, other: str, column: str = "days", minimum: int = MIN_SERVICE_ROWS) -> dict:
    """Median days to close for ``other`` if it had received ``target``'s mix of services.

    Uses the services with at least ``minimum`` closed requests in both channels, and weights
    each of ``other``'s requests so that every service counts as much as it does in ``target``."""
    counts = closed.groupby(["service_name", "source"]).size().unstack(fill_value=0)
    services = counts.index[(counts[target] >= minimum) & (counts[other] >= minimum)]
    t = closed[(closed["source"] == target) & closed["service_name"].isin(services)]
    o = closed[(closed["source"] == other) & closed["service_name"].isin(services)]
    weights = o["service_name"].map(counts.loc[services, target] / counts.loc[services, other])
    return {"services": int(len(services)), "other_as_reported": float(o[column].median()),
            "other_with_target_mix": weighted_median(o[column], weights), "target": float(t[column].median()),
            "share_of_target_covered": float(len(t) / (closed["source"] == target).sum())}


def draw(lang, r, share, within, d) -> None:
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

    # Figure 2: phone as reported, phone with the app's mix of requests, and the app.
    m = r["phone_with_app_mix"]
    values = [m["other_as_reported"], m["other_with_target_mix"], m["target"]]
    fig, ax = plt.subplots(figsize=(12, 6.75))
    for y, v, color in zip((2, 1, 0), values, (c.AXIS, c.SERIES[0], c.SERIES[0])):
        ax.barh(y, v, height=0.56, color=color)
        ax.text(v + 0.06, y, T["days"](v, lang), va="center", fontsize=20, fontweight="bold", color=c.INK)
    ax.set_yticks((2, 1, 0), T["bars"], fontsize=16, color=c.INK)
    ax.set_xticks([])
    ax.set_xlim(0, max(values) * 1.2)
    ax.grid(visible=False)
    ax.spines["bottom"].set_visible(False)
    fig.text(0.03, 0.95, T["f2_title"], color=c.INK, fontsize=24, fontweight="bold", va="top")
    fig.text(0.03, 0.865, T["f2_sub"].format(year=YEAR), color=c.INK_2, fontsize=15, va="top")
    fig.text(0.03, 0.045, T["f2_note"].format(n=m["services"], m=MIN_SERVICE_ROWS) + "\n" + src, color=c.INK_2,
             fontsize=11.5, linespacing=1.4)
    fig.subplots_adjust(left=0.24, right=0.97, top=0.78, bottom=0.16)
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
    # Most rows carry a time of day; from November 2019 most carry only the date.
    closed["days"] = (closed["closed_date"] - closed["requested_date"]).dt.total_seconds() / 86400
    closed["calendar_days"] = (closed["closed_date"].dt.normalize() - closed["requested_date"].dt.normalize()).dt.days
    closed = closed[closed["days"] >= 0]
    r["closed_2019"] = int(len(closed))
    r["share_closed_within_24_hours"] = float((closed["days"] < 1).mean())
    r["share_requested_without_time"] = {
        name: float((x["requested_date"] == x["requested_date"].dt.normalize()).mean())
        for name, x in (("jan_oct", d[d["requested_date"].dt.month <= 10]), ("nov_dec", d[d["requested_date"].dt.month > 10]))}

    by_channel = d["source"].value_counts()
    r["channel_counts_2019"] = {k: int(v) for k, v in by_channel.items()}

    # "Contact Us" messages, by channel: how many there are and how many were never closed.
    msg = d[d["service_name"] == MESSAGES]
    r["messages"] = {ch: {"requests": int(n), "not_closed": int((msg.loc[msg["source"] == ch, "status_description"] != "Closed").sum())}
                     for ch, n in msg["source"].value_counts().items()}
    everything = closed
    closed = closed[closed["service_name"].notna() & (closed["service_name"] != MESSAGES)]

    # Raw comparison: median days to close per channel, without the messages.
    raw = closed.groupby("source")["days"].agg(["median", "mean", "count"])
    r["raw_days_to_close"] = {k: {"median": float(v["median"]), "mean": float(v["mean"]), "closed": int(v["count"])}
                              for k, v in raw.iterrows()}

    # Like for like: the phone's median with the app's mix of requests, and how far it depends on the choices.
    r["phone_with_app_mix"] = with_mix_of(closed, "App", "Phone")
    known = d[d["service_name"].notna()].copy()
    done = known["status_description"].eq("Closed") & known["closed_date"].notna()
    known["days"] = ((known["closed_date"] - known["requested_date"]).dt.total_seconds() / 86400).where(done, np.inf)
    r["phone_with_app_mix_checks"] = {
        "calendar_days": with_mix_of(closed, "App", "Phone", column="calendar_days"),
        "at_least_10_requests": with_mix_of(closed, "App", "Phone", minimum=10),
        "at_least_100_requests": with_mix_of(closed, "App", "Phone", minimum=100),
        "january_to_october": with_mix_of(closed[closed["requested_date"].dt.month <= 10], "App", "Phone"),
        "with_messages": with_mix_of(everything, "App", "Phone"),
        "with_messages_unclosed_as_open": with_mix_of(known[known["days"] >= 0], "App", "Phone")}

    svc_median = closed.groupby("service_name")["days"].median()
    slow_services = svc_median.index[svc_median >= SLOW_DAYS]
    r["share_in_slow_services"] = {ch: float(closed.loc[closed["source"] == ch, "service_name"].isin(slow_services).mean())
                                   for ch in CHANNELS}
    cell = closed[closed["source"].isin(["App", "Phone"])].groupby(["service_name", "source"])["days"].agg(["median", "count"]).unstack()
    cell = cell[(cell["count"] >= MIN_SERVICE_ROWS).all(axis=1)]
    gap = cell["median"]["App"] - cell["median"]["Phone"]
    r["app_vs_phone_by_service"] = {"app_faster": int((gap < 0).sum()), "app_slower": int((gap > 0).sum()), "same": int((gap == 0).sum())}
    r["service_medians"] = {s: {ch: float(v) for ch, v in cell["median"].loc[s].items()} for s in
                            ("Bylaw - Snow and Ice on Sidewalk", "Corporate - Graffiti Concerns", "Roads - Pothole Maintenance",
                             "Roads - Streetlight Maintenance")}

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
        draw(lang, r, share, within, d)

    print(f"{r['rows_2019']} rows in {YEAR}; raw {r['raw_days_to_close']}; like for like {r['phone_with_app_mix']}")


if __name__ == "__main__":
    main()
