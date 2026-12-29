#!/usr/bin/env python
"""Demo: the health of Calgary's business-licence base, from one open-data snapshot.

Data   : "Calgary Business Licenses", City of Calgary Open Data, dataset vdjc-pybd
         (active licences only; the snapshot is cached in inputs/). Trade names and
         addresses are not downloaded: the analysis does not need them.
Outputs: results.json and the charts, next to this script: figures/ in English
         and figures/fr/ in French.

    python build.py            # uses the cached snapshot in inputs/
    python build.py --refresh  # downloads the dataset again

A customer-health view of a subscription base, where the "subscription" is the
annual licence: who is in the base, how old it is, what renewal work is coming,
and which sectors and communities are adding the most new businesses. What a
single snapshot cannot give, true churn, is stated rather than estimated: the
portal keeps no history, and most lapsed licences are no longer listed.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import common as c  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

DATASET = "vdjc-pybd"
IN_RENEWAL = ["Pending Renewal", "Renewal Invoiced", "Renewal Notification Sent"]
CURRENT = ["Licensed", "Renewal Licensed"]
# The City gives every business created before its records began one shared
# anniversary date; in this snapshot that bucket sits at 2001-06-01.
LEGACY_DATE = pd.Timestamp("2001-06-01", tz="UTC")
MIN_GROUP = 100

# Chart text, per language.
TEXT = {
    "en": {
        "src": "Source: City of Calgary Open Data, Calgary Business Licenses ({dataset}), snapshot {date}. Demo analysis by Synaptiq Atelier.",
        "f1_title": "Today's licensed businesses, by the year they started",
        "f1_sub": "Active licences on {date} by first-issue year, {first} on; {legacy} older businesses share a legacy date and are left out",
        "in_renewal": "Already in the renewal cycle",
        "not_started": "Not started yet",
        "f2_title": "Renewals coming due in the next 12 months",
        "f2_sub": "Active licences by expiry month, split by where each one is in the renewal cycle",
        "all_licences": " All licences: {v}",
        "f3_title": "Where the new businesses are",
        "f3_sub": "The {n} most common licence types: share of active licences first issued in the last two years",
        "f3_left": 0.40,
        "types": {},
    },
    "fr": {
        "src": "Source : Données ouvertes de la Ville de Calgary, Calgary Business Licenses ({dataset}), instantané du {date}. Analyse de démonstration de Synaptiq Atelier.",
        "f1_title": "Les entreprises titulaires d'un permis aujourd'hui, selon leur année de début",
        "f1_sub": "Permis actifs au {date} selon l'année de première délivrance, depuis {first}; {legacy} entreprises plus anciennes partagent une date héritée et sont exclues",
        "in_renewal": "Déjà en cycle de renouvellement",
        "not_started": "Pas encore commencé",
        "f2_title": "Renouvellements à venir dans les 12 prochains mois",
        "f2_sub": "Permis actifs selon le mois d'expiration et l'étape du cycle de renouvellement",
        "all_licences": " Tous les permis : {v}",
        "f3_title": "Où sont les nouvelles entreprises",
        "f3_sub": "Les {n} types de permis les plus courants : part des permis actifs délivrés pour la première fois au cours des deux dernières années",
        "f3_left": 0.40,
        "types": {
            "RETAIL DEALER - PREMISES": "Détaillant – local",
            "FOOD SERVICE - PREMISES (SEATING)": "Restauration – local (avec places assises)",
            "FOOD SERVICE - PREMISES": "Restauration – local",
            "PERSONAL SERVICE": "Service personnel",
            "WHOLESALER": "Grossiste",
            "CONTRACTOR (NO PROVINCIAL LICENCE REQUIRED)": "Entrepreneur (aucun permis provincial requis)",
            "MANUFACTURER": "Fabricant",
            "ALCOHOL BEVERAGE SALES (RESTAURANT)": "Vente de boissons alcoolisées (restaurant)",
            "MOTOR VEHICLE REPAIR AND SERVICE (1)": "Réparation et entretien de véhicules (1)",
            "CONTRACTOR": "Entrepreneur",
            "FOOD SERVICE - PREMISES (NO SEATING)": "Restauration – local (sans places assises)",
            "OUTDOOR PATIO": "Terrasse extérieure",
            "MASSAGE CENTRE (COMMERCIAL)": "Centre de massage (commercial)",
            "TOBACCO RETAILER": "Détaillant de tabac",
        },
    },
}


def _type_label(name: str, lang: str) -> str:
    if lang == "en":
        return name.title() if len(name) <= 52 else name[:50].title() + "…"
    return TEXT[lang]["types"][name]


def draw(lang, r, T, by_year, pipe, top_types) -> None:
    """Draw the three charts in one language. ``T`` is the snapshot date."""
    L = TEXT[lang]
    fig_dir = c.figures_dir(HERE, lang)
    date = str(T.date())
    src = L["src"].format(dataset=DATASET, date=date)

    # Figure 1: active licences by start year.
    fig, ax = plt.subplots(figsize=(11, 5.2))
    chart_years = by_year[by_year.index > LEGACY_DATE.year]  # the legacy year holds only stragglers
    yrs = chart_years.index.astype(int)
    ax.bar(yrs, chart_years.values, width=0.62, color=c.SERIES[0])
    last_full = T.year - 1 if T.month < 12 or T.day < 31 else T.year
    for y in (yrs.min(), last_full, T.year):
        if y in chart_years.index:
            ax.text(y, chart_years[y] + 30, c.num(chart_years[y], 0, lang), ha="center", fontsize=9, color=c.INK)
    ax.set_xticks([y for y in yrs if y % 2 == 0])
    ax.yaxis.set_major_formatter(c.int_axis(lang))
    c.heading(fig, L["f1_title"], L["f1_sub"].format(date=date, first=yrs.min(), legacy=c.num(r["legacy_anniversary_licences"], 0, lang)))
    fig.subplots_adjust(left=0.07, right=0.98, top=0.84, bottom=0.12)
    c.source_note(fig, src)
    c.save(fig, fig_dir, "01_age_profile")

    # Figure 2: renewal workload, stacked with a surface gap.
    fig, ax = plt.subplots(figsize=(11, 5.2))
    x = np.arange(len(pipe))
    a = pipe["In renewal"].values
    b = pipe["Not started"].values
    ax.bar(x, a, width=0.62, color=c.SERIES[1], label=L["in_renewal"], edgecolor=c.SURFACE, linewidth=1)
    ax.bar(x, b, width=0.62, bottom=a, color=c.SERIES[0], label=L["not_started"], edgecolor=c.SURFACE, linewidth=1)
    for xi, tot in zip(x, a + b):
        ax.text(xi, tot + 25, c.num(tot, 0, lang), ha="center", fontsize=9, color=c.INK)
    ax.set_xticks(x, [c.month_year(m, lang, "\n") for m in pipe.index])
    ax.yaxis.set_major_formatter(c.int_axis(lang))
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncols=2)
    c.heading(fig, L["f2_title"], L["f2_sub"])
    fig.subplots_adjust(left=0.07, right=0.98, top=0.78, bottom=0.14)
    c.source_note(fig, src)
    c.save(fig, fig_dir, "02_renewal_pipeline")

    # Figure 3: share of young businesses by licence type.
    fig, ax = plt.subplots(figsize=(11, 6))
    t3 = top_types.sort_values("under2")
    yy = np.arange(len(t3))
    ax.barh(yy, t3["under2"].values, height=0.6, color=c.SERIES[0])
    for yi, v in zip(yy, t3["under2"].values):
        ax.text(v + 0.005, yi, c.pct(v, 0, lang), va="center", fontsize=9, color=c.INK)
    ax.axvline(r["share_under_2_years"], color=c.INK_2, lw=1.5, ls=(0, (6, 4)))
    ax.text(r["share_under_2_years"], len(t3) - 0.4, L["all_licences"].format(v=c.pct(r["share_under_2_years"], 0, lang)), color=c.INK_2, fontsize=9.5, va="bottom")
    ax.set_yticks(yy, [_type_label(s, lang) for s in t3.index])
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.xaxis.set_major_formatter(c.pct_axis(lang))
    c.heading(fig, L["f3_title"], L["f3_sub"].format(n=len(t3)))
    fig.subplots_adjust(left=L["f3_left"], right=0.97, top=0.86, bottom=0.09)
    c.source_note(fig, src)
    c.save(fig, fig_dir, "03_new_by_type")


def load(refresh: bool):
    inputs = os.path.join(HERE, "inputs")
    df = c.fetch(DATASET, {"$select": "getbusid, comdistnm, licencetypes, first_iss_dt, exp_dt, jobstatusdesc"},
                 inputs, "licences", refresh)
    with open(os.path.join(inputs, "licences.query.json"), encoding="utf-8") as f:
        snapshot = pd.Timestamp(json.load(f)["downloaded"], tz="UTC")
    return df, snapshot


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    c.style()
    d, T = load(args.refresh)
    d["first"] = pd.to_datetime(d["first_iss_dt"], utc=True)
    d["exp"] = pd.to_datetime(d["exp_dt"], utc=True)
    d["legacy"] = d["first"].dt.normalize() == LEGACY_DATE
    d["age_years"] = (T - d["first"]).dt.days / 365.25
    d["start_year"] = d["first"].dt.year

    r = {"source": f"City of Calgary Open Data, Calgary Business Licenses ({DATASET})",
         "snapshot_date": str(T.date()), "active_licences": int(len(d)),
         "communities": int(d["comdistnm"].nunique())}
    r["status_counts"] = {k: int(v) for k, v in d["jobstatusdesc"].value_counts().items()}
    in_ren = d["jobstatusdesc"].isin(IN_RENEWAL)
    overdue = in_ren & (d["exp"] < T)
    r["share_current"] = float(d["jobstatusdesc"].isin(CURRENT).mean())
    r["share_in_renewal_window"] = float(in_ren.mean())
    r["overdue_in_renewal"] = int(overdue.sum())
    expired = d[d["exp"] < T]
    r["past_expiry"] = int(len(expired))
    r["past_expiry_by_status"] = {k: int(v) for k, v in expired["jobstatusdesc"].value_counts().items()}
    r["past_expiry_median_days"] = float((T - expired["exp"]).dt.days.median())
    # How far ahead of expiry each renewal stage starts: days left, for 95% of the licences in it.
    left = (d["exp"] - T).dt.days
    r["days_to_expiry_95th_percentile"] = {k: float(left[d["jobstatusdesc"] == k].quantile(0.95))
                                           for k in ("Pending Renewal", "Renewal Invoiced")}
    r["expiring_after_12_months"] = int((d["exp"] >= T + pd.DateOffset(months=12)).sum())
    r["moving"] = int((d["jobstatusdesc"] == "Move in Progress").sum())
    r["legacy_anniversary_licences"] = int(d["legacy"].sum())

    # Age profile: when today's active businesses first got their licence.
    known = d[~d["legacy"] & d["first"].notna()]
    r["median_age_years_known_start"] = float(known["age_years"].median())
    r["median_age_years_all"] = float(d["age_years"].median())
    r["share_under_2_years"] = float((d["age_years"] < 2).mean())
    r["share_under_1_year"] = float((d["age_years"] < 1).mean())
    r["share_under_5_years"] = float((d["age_years"] < 5).mean())
    r["share_10_plus_years"] = float((d["age_years"] >= 10).mean())
    by_year = known["start_year"].value_counts().sort_index()
    r["active_by_start_year"] = {int(y): int(v) for y, v in by_year.items()}

    # Renewal workload: licences expiring in each of the next 12 months, and how many of
    # those are already in the renewal cycle.
    horizon = d[(d["exp"] >= T) & (d["exp"] < T + pd.DateOffset(months=12))].copy()
    horizon["month"] = horizon["exp"].dt.tz_localize(None).dt.to_period("M")
    pipe = (horizon.assign(stage=np.where(horizon["jobstatusdesc"].isin(IN_RENEWAL), "In renewal", "Not started"))
            .groupby(["month", "stage"]).size().unstack(fill_value=0))
    for col in ("In renewal", "Not started"):
        if col not in pipe:
            pipe[col] = 0
    r["renewals_due_by_month"] = {str(m): {k: int(v) for k, v in row.items()} for m, row in pipe.iterrows()}
    r["renewals_due_next_90_days"] = int(((d["exp"] >= T) & (d["exp"] < T + pd.Timedelta(days=90))).sum())
    peak = pipe.sum(axis=1)
    r["busiest_renewal_month"] = str(peak.idxmax())
    r["busiest_renewal_month_count"] = int(peak.max())
    r["quietest_renewal_month"] = str(peak.idxmin())
    r["quietest_renewal_month_count"] = int(peak.min())

    # Sectors: one business can hold several licence types; it counts under each.
    types = d.assign(t=d["licencetypes"].fillna("").str.split(r",\s*\n|\n")).explode("t")
    types["t"] = types["t"].str.strip()
    types = types[types["t"] != ""]
    r["distinct_licence_types"] = int(types["t"].nunique())
    r["share_with_multiple_types"] = float(d["licencetypes"].fillna("").str.contains("\n").mean())
    tg = types.groupby("t").agg(licences=("getbusid", "size"),
                                under2=("age_years", lambda s: float((s < 2).mean())),
                                median_age=("age_years", "median"))
    first_year = types[types["t"] == "CONTRACTOR (NO PROVINCIAL LICENCE REQUIRED)"]["start_year"].value_counts()
    r["contractors_no_provincial_licence_by_start_year"] = {str(y): int(first_year[y]) for y in range(2022, 2027)}
    r["types_share_under_1_year"] = {k: float((g["age_years"] < 1).mean()) for k, g in types.groupby("t") if len(g) >= 900}
    tg = tg[tg["licences"] >= MIN_GROUP].sort_values("licences", ascending=False)
    r["types_compared"] = int(len(tg))
    top_types = tg.head(14)
    r["top_types"] = {k: {"licences": int(v["licences"]), "share_under_2_years": float(v["under2"]),
                          "median_age_years": float(v["median_age"])} for k, v in top_types.iterrows()}

    # Communities with enough licences to compare.
    cg = d.groupby("comdistnm").agg(licences=("getbusid", "size"),
                                    under2=("age_years", lambda s: float((s < 2).mean())),
                                    median_age=("age_years", "median"))
    cg = cg[cg["licences"] >= MIN_GROUP]
    r["communities_compared"] = int(len(cg))
    r["largest_communities"] = {k: {"licences": int(v["licences"]), "share_under_2_years": float(v["under2"])}
                                for k, v in cg.sort_values("licences", ascending=False).head(8).iterrows()}
    r["newest_communities"] = {k: {"licences": int(v["licences"]), "share_under_2_years": float(v["under2"])}
                               for k, v in cg.sort_values("under2", ascending=False).head(8).iterrows()}
    r["most_established_communities"] = {k: {"licences": int(v["licences"]), "median_age_years": float(v["median_age"])}
                                         for k, v in cg.sort_values("median_age", ascending=False).head(8).iterrows()}
    c.write_results(HERE, r)

    for lang in c.LANGS:
        draw(lang, r, T, by_year, pipe, top_types)

    print(f"{r['active_licences']} licences on {r['snapshot_date']}; median age {r['median_age_years_all']:.1f}y; under 2y {r['share_under_2_years']:.0%}")


if __name__ == "__main__":
    main()
