#!/usr/bin/env python
"""Demo: forecasting Calgary Transit ridership from the City's open data.

Data   : "Calgary Transit Ridership (2007 - 2025)", City of Calgary Open Data,
         dataset iema-jbc4 (monthly; the snapshot is cached in inputs/).
Outputs: results.json and the charts, next to this script: figures/ in English
         and figures/fr/ in French.

    python build.py            # uses the cached snapshot in inputs/
    python build.py --refresh  # downloads the dataset again

The question: how much transit demand to plan for, month by month, in the next
18 months. Three forecasting methods are scored on a 12-month hold-out
(Jul 2024 - Jun 2025) and the best one projects Jul 2025 - Dec 2026.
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

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
PRODUCTS = {
    "Monthly passes (adult & youth)": ["adult_monthly_pass_ridership", "youth_monthly_pass_ridership"],
    "Low-income passes": ["adult_low_income_monthly_pass_ridership", "youth_low_income_monthly_pass_ridership",
                          "seniors_low_income_pass_ridership"],
    "U-Pass (post-secondary)": ["u_pass_ridership"],
    "Senior passes": ["seniors_regular_pass_ridership"],
    "Cash & single tickets": ["adult_cash_single_ticket_ride_ridership", "youth_cash_single_ticket_ride_ridership"],
    "Day passes": ["adult_day_pass_ridership", "youth_day_pass_ridership"],
    "Ticket books": ["adult_book_of_tickets_ridership", "youth_book_of_tickets_ridership"],
}
TRAIN_END = "2024-06"
TEST = ("2024-07", "2025-06")

# Chart text, per language. The figures quoted come from results.json.
TEXT = {
    "en": {
        "src": "Source: City of Calgary Open Data, Calgary Transit Ridership (iema-jbc4). Demo analysis by Synaptiq Atelier.",
        "avg19": "2019 monthly average, {v}",
        "trough": "{month}: {rides} rides,\n{share} of the same month in 2019",
        "f1_title": "Calgary Transit ridership, monthly",
        "f1_sub": "{start} to {end}, rides per month",
        "same_month": "Same month in 2019",
        "f2_title": "How far ridership has recovered",
        "f2_sub": "Each month's ridership as a share of the same calendar month in 2019",
        "pre": "2010 to 2019",
        "post": "2023 and 2024",
        "f3_title": "The seasonal shape of demand",
        "f3_sub": "Monthly ridership relative to its year's monthly average (1.00 = an average month)",
        "actual": "Actual",
        "holdout": "Hold-out forecast (error {err})",
        "forecast": "Forecast",
        "f4_title": "Ridership forecast to December 2026",
        "f4_sub": "{method} method; the band is the range of the hold-out year's monthly errors",
        "f5_title": "Who rides, by fare product",
        "f5_sub": "Share of fare-product ridership, 2019 and 2024",
        "f5_left": 0.24,
        "methods": {},
    },
    "fr": {
        "src": "Source : Données ouvertes de la Ville de Calgary, Calgary Transit Ridership (iema-jbc4). Analyse de démonstration de Synaptiq Atelier.",
        "avg19": "Moyenne mensuelle\nde 2019 : {v}",
        "trough": "{month} : {rides} de déplacements,\n{share} du même mois en 2019",
        "f1_title": "Achalandage mensuel de Calgary Transit",
        "f1_sub": "De {start} à {end}, déplacements par mois",
        "same_month": "Même mois en 2019",
        "f2_title": "Où en est la reprise de l'achalandage",
        "f2_sub": "L'achalandage de chaque mois en proportion du même mois civil de 2019",
        "pre": "De 2010 à 2019",
        "post": "2023 et 2024",
        "f3_title": "La forme saisonnière de la demande",
        "f3_sub": "Achalandage mensuel par rapport à la moyenne mensuelle de son année (1,00 = un mois moyen)",
        "actual": "Réel",
        "holdout": "Prévision sur l'année mise de côté (erreur de {err})",
        "forecast": "Prévision",
        "f4_title": "Prévision de l'achalandage jusqu'en décembre 2026",
        "f4_sub": "Méthode {method}; la bande couvre l'écart des erreurs mensuelles de l'année mise de côté",
        "f5_title": "Qui prend le transport en commun, selon le titre de transport",
        "f5_sub": "Part de l'achalandage par titre de transport, 2019 et 2024",
        "f5_left": 0.33,
        "methods": {"Seasonal naive": "naïve saisonnière", "Level × season": "niveau × saison",
                    "Trend × season": "tendance × saison"},
        "products": {
            "Monthly passes (adult & youth)": "Laissez-passer mensuels (adultes et jeunes)",
            "Low-income passes": "Laissez-passer à faible revenu",
            "U-Pass (post-secondary)": "U-Pass (études postsecondaires)",
            "Senior passes": "Laissez-passer pour aînés",
            "Cash & single tickets": "Comptant et billets à l'unité",
            "Day passes": "Laissez-passer d'un jour",
            "Ticket books": "Carnets de billets",
        },
    },
}


def load(refresh: bool) -> pd.DataFrame:
    df = c.fetch("iema-jbc4", {}, os.path.join(HERE, "inputs"), "ridership", refresh)
    df["month_num"] = df["month"].map({m: i + 1 for i, m in enumerate(MONTHS)})
    df["period"] = pd.PeriodIndex.from_fields(year=df["year"], month=df["month_num"], freq="M")
    df = df.dropna(subset=["ridership"]).sort_values("period").set_index("period")
    return df


def seasonal_index(s: pd.Series, years) -> pd.Series:
    """Each calendar month's ridership relative to its year's monthly mean, averaged over years."""
    sub = s[s.index.year.isin(years)]
    rel = sub / sub.groupby(sub.index.year).transform("mean")
    return rel.groupby(rel.index.month).mean()


def forecasts(s: pd.Series, origin: pd.Period, horizon: int, idx: pd.Series) -> dict:
    """Three methods, all using only data up to and including ``origin``."""
    hist = s[s.index <= origin]
    steps = pd.period_range(origin + 1, periods=horizon, freq="M")
    out = {}
    # 1. Seasonal naive: the same calendar month in the latest observed year.
    def same_month(p):
        while p > origin:
            p -= 12
        return hist[p]
    out["Seasonal naive"] = pd.Series([same_month(p) for p in steps], index=steps)
    # 2. Level x season: trailing-12-month mean, shaped by the seasonal index, no trend.
    level = hist.iloc[-12:].mean()
    out["Level × season"] = pd.Series([level * idx[p.month] for p in steps], index=steps)
    # 3. Trend x season: a straight line through the deseasonalised recovery-era series
    #    (Sep 2022 on, once schools and offices were back), shaped by the seasonal index.
    rec = hist[hist.index >= pd.Period("2022-09", "M")]
    deseas = rec / np.array([idx[p.month] for p in rec.index])
    x = np.arange(len(deseas))
    slope, intercept = np.polyfit(x, deseas.values, 1)
    xf = np.arange(len(deseas), len(deseas) + horizon)
    out["Trend × season"] = pd.Series((intercept + slope * xf) * np.array([idx[p.month] for p in steps]),
                                      index=steps)
    return out


def mape(actual: pd.Series, pred: pd.Series) -> float:
    return float((abs(pred - actual) / actual).mean() * 100)


def draw(lang, r, s, base, trough, recovery, pre, post, bt, fwd, lo, hi, mix, best_method, first, last) -> None:
    """Draw the five charts in one language."""
    T = TEXT[lang]
    fig_dir = c.figures_dir(HERE, lang)
    src = T["src"]

    # Figure 1: the whole series.
    fig, ax = plt.subplots(figsize=(11, 5.4))
    x = s.index.to_timestamp()
    ax.plot(x, s.values, color=c.SERIES[0])
    avg19 = base.mean()
    ax.axhline(avg19, color=c.INK_2, lw=1.5, ls=(0, (6, 4)))
    ax.text(pd.Timestamp("2020-11-01"), avg19 * 1.01, T["avg19"].format(v=c.mln(avg19, 1, lang)), color=c.INK_2, va="bottom", ha="left", fontsize=9.5)
    tx = trough.to_timestamp()
    ax.plot([tx], [s[trough]], "o", ms=8, color=c.SERIES[0], mec=c.SURFACE, mew=2)
    ax.annotate(T["trough"].format(month=c.month_year(trough, lang), rides=c.mln(s[trough], 1, lang), share=c.pct(recovery[trough], 0, lang)),
                (tx, s[trough]), xytext=(-14, -2), textcoords="offset points", ha="right", va="center", fontsize=9.5, color=c.INK)
    ax.set_ylim(0, None)
    ax.yaxis.set_major_formatter(c.millions_axis(lang))
    c.heading(fig, T["f1_title"], T["f1_sub"].format(start=c.month_year(first, lang), end=c.month_year(last, lang)))
    fig.subplots_adjust(left=0.06, right=0.98, top=0.84, bottom=0.12)
    c.source_note(fig, src)
    c.save(fig, fig_dir, "01_monthly_ridership")

    # Figure 2: recovery against 2019.
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(recovery.index.to_timestamp(), recovery.values, color=c.SERIES[0])
    ax.axhline(1, color=c.INK_2, lw=1.5, ls=(0, (6, 4)))
    # Placed in mid-2020, where the line is far below it (at January 2020 they overlap).
    ax.text(pd.Timestamp("2020-06-01"), 1.01, T["same_month"], color=c.INK_2, fontsize=9.5, va="bottom")
    ax.yaxis.set_major_formatter(c.pct_axis(lang))
    ax.set_ylim(0, max(1.2, recovery.max() + 0.05))
    c.heading(fig, T["f2_title"], T["f2_sub"])
    fig.subplots_adjust(left=0.07, right=0.98, top=0.84, bottom=0.12)
    c.source_note(fig, src)
    c.save(fig, fig_dir, "02_recovery_vs_2019")

    # Figure 3: seasonality before and after.
    fig, ax = plt.subplots(figsize=(11, 5))
    m = np.arange(1, 13)
    for i, (lab, ser) in enumerate(((T["pre"], pre), (T["post"], post))):
        ax.plot(m, ser.values, color=c.SERIES[i], marker="o", ms=7, mec=c.SURFACE, mew=2, label=lab)
    ax.axhline(1, color=c.INK_2, lw=1.5, ls=(0, (6, 4)))
    ax.set_xticks(m, c.MONTHS[lang])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: c.num(v, 2, lang)))
    ax.legend(loc="lower left", ncols=2)
    c.heading(fig, T["f3_title"], T["f3_sub"])
    fig.subplots_adjust(left=0.07, right=0.98, top=0.84, bottom=0.12)
    c.source_note(fig, src)
    c.save(fig, fig_dir, "03_seasonality")

    # Figure 4: backtest and forward forecast.
    fig, ax = plt.subplots(figsize=(11, 5.4))
    hist = s[s.index >= pd.Period("2022-01", "M")]
    ax.plot(hist.index.to_timestamp(), hist.values, color=c.SERIES[0], label=T["actual"])
    ax.plot(bt.index.to_timestamp(), bt.values, color=c.SERIES[1], ls=(0, (2, 2)),
            label=T["holdout"].format(err=c.pct(r["best"]["mape_pct"] / 100, 1, lang)))
    joined = pd.concat([s.iloc[-1:], fwd])  # start the forecast line at the last actual month
    ax.plot(joined.index.to_timestamp(), joined.values, color=c.SERIES[1], label=T["forecast"])
    fx = fwd.index.to_timestamp()
    ax.fill_between(fx, fwd.values * (1 + lo), fwd.values * (1 + hi), color=c.SERIES[1], alpha=0.10, lw=0)
    ax.set_ylim(0, None)
    ax.yaxis.set_major_formatter(c.millions_axis(lang))
    ax.legend(loc="lower right")
    c.heading(fig, T["f4_title"], T["f4_sub"].format(method=T["methods"].get(best_method, best_method)))
    fig.subplots_adjust(left=0.06, right=0.98, top=0.84, bottom=0.12)
    c.source_note(fig, src)
    c.save(fig, fig_dir, "04_forecast")

    # Figure 5: fare mix, 2019 versus 2024.
    fig, ax = plt.subplots(figsize=(11, 5.4))
    names = sorted(PRODUCTS, key=lambda k: mix[2024][k])
    yy = np.arange(len(names))
    h = 0.36
    for i, y in enumerate((2019, 2024)):
        vals = [mix[y][k] for k in names]
        ax.barh(yy + (h / 2 + 0.02) * (1 if i == 0 else -1), vals, height=h, color=c.SERIES[i], label=str(y))
        for yi, v in zip(yy, vals):
            ax.text(v + 0.004, yi + (h / 2 + 0.02) * (1 if i == 0 else -1), c.pct(v, 0, lang), va="center", fontsize=9, color=c.INK)
    ax.set_yticks(yy, [k if lang == "en" else T["products"][k] for k in names])
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.xaxis.set_major_formatter(c.pct_axis(lang))
    ax.legend(loc="lower right")
    c.heading(fig, T["f5_title"], T["f5_sub"])
    fig.subplots_adjust(left=T["f5_left"], right=0.97, top=0.84, bottom=0.12)
    c.source_note(fig, src)
    c.save(fig, fig_dir, "05_fare_mix")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    c.style()

    df = load(args.refresh)
    s = df["ridership"].astype(float)
    first, last = s.index.min(), s.index.max()
    full_years = [y for y in range(first.year, last.year + 1) if (s.index.year == y).sum() == 12]
    annual = s.groupby(s.index.year).sum()

    r = {"source": "City of Calgary Open Data, Calgary Transit Ridership (iema-jbc4)",
         "first_month": str(first), "last_month": str(last), "months": int(len(s))}
    r["annual_ridership"] = {int(y): float(annual[y]) for y in full_years}
    peak_year = int(annual[full_years].idxmax())
    r["peak_year"] = peak_year
    r["peak_year_ridership"] = float(annual[peak_year])

    # Shock and recovery, against the same calendar month of 2019.
    base = s[s.index.year == 2019]
    base_by_month = pd.Series(base.values, index=base.index.month)
    rec = s[s.index >= pd.Period("2020-01", "M")]
    recovery = pd.Series([v / base_by_month[p.month] for p, v in rec.items()], index=rec.index)
    trough = recovery.idxmin()
    r["trough_month"] = str(trough)
    r["trough_share_of_2019"] = float(recovery[trough])
    first_90 = recovery[(recovery.index > trough) & (recovery >= 0.90)]
    first_100 = recovery[(recovery.index > trough) & (recovery >= 1.00)]
    r["first_month_at_90pct"] = str(first_90.index[0]) if len(first_90) else None
    r["first_month_at_100pct"] = str(first_100.index[0]) if len(first_100) else None
    r["months_at_or_above_2019_since_trough"] = int((recovery[recovery.index > trough] >= 1).sum())
    r["recovery_2024_vs_2019"] = float(annual[2024] / annual[2019])
    h1 = lambda y: s[(s.index.year == y) & (s.index.month <= 6)].sum()  # noqa: E731
    r["h1_2025_vs_h1_2024"] = float(h1(2025) / h1(2024))
    r["h1_2025_vs_h1_2019"] = float(h1(2025) / h1(2019))
    r["recovery_by_month"] = {str(p): float(v) for p, v in recovery.items()}

    # Seasonality: before the pandemic versus after the recovery.
    pre = seasonal_index(s, range(2010, 2020))
    post = seasonal_index(s, [2023, 2024])
    r["seasonal_index_2010_2019"] = {MONTHS[m - 1]: float(v) for m, v in pre.items()}
    r["seasonal_index_2023_2024"] = {MONTHS[m - 1]: float(v) for m, v in post.items()}
    r["seasonal_peak_trough_ratio_pre"] = float(pre.max() / pre.min())
    r["seasonal_peak_trough_ratio_post"] = float(post.max() / post.min())

    # Mode split and fare-product mix (boardings / product ridership are separate measures).
    b = df[["ctrain_boarding_passengers", "bus_boarding_passengers"]].astype(float).dropna()
    by = b.groupby(b.index.year).sum()
    ctrain_share = by["ctrain_boarding_passengers"] / by.sum(axis=1)
    r["ctrain_share_of_boardings"] = {int(y): float(ctrain_share[y]) for y in by.index if y in full_years}
    mix = {}
    for y in (2019, 2024):
        row = df[df.index.year == y]
        tot = {k: float(row[cols].astype(float).sum().sum()) for k, cols in PRODUCTS.items()}
        denom = sum(tot.values())
        mix[y] = {k: v / denom for k, v in tot.items()}
    r["fare_mix_share"] = {str(y): v for y, v in mix.items()}

    # Backtest on the hold-out year, using the seasonal index the method could know at the
    # time (pre-pandemic profile; the 2023 shape is too short a record to rely on alone).
    origin = pd.Period(TRAIN_END, "M")
    test = s[(s.index >= pd.Period(TEST[0], "M")) & (s.index <= pd.Period(TEST[1], "M"))]
    idx_known = seasonal_index(s, [2023])
    blend = (pre + idx_known) / 2
    back = {}
    for label, ix in (("pre-pandemic", pre), ("2023 only", idx_known), ("blend", blend)):
        fc = forecasts(s, origin, len(test), ix)
        back[label] = {k: mape(test, v[test.index]) for k, v in fc.items()}
    r["backtest_mape_pct"] = back
    best_profile, best_method = min(((p, m) for p in back for m in back[p]), key=lambda pm: back[pm[0]][pm[1]])
    r["best"] = {"profile": best_profile, "method": best_method, "mape_pct": back[best_profile][best_method]}
    profiles = {"pre-pandemic": pre, "2023 only": idx_known, "blend": blend}
    bt = forecasts(s, origin, len(test), profiles[best_profile])[best_method][test.index]
    err = (test - bt) / bt
    r["backtest_monthly_error_pct"] = {str(p): float(v * 100) for p, v in err.items()}

    # Forward forecast from the last observed month. The band is the hold-out's worst
    # under- and over-forecast, applied as a relative range: an honest, empirical width.
    final_profile = {"pre-pandemic": pre, "2023 only": post, "blend": (pre + post) / 2}[best_profile]
    horizon = (pd.Period("2026-12", "M") - last).n
    fwd = forecasts(s, last, horizon, final_profile)[best_method]
    lo, hi = float(err.min()), float(err.max())
    r["forecast"] = {str(p): float(v) for p, v in fwd.items()}
    r["forecast_band_pct"] = [lo * 100, hi * 100]
    fy = lambda y: float(fwd[fwd.index.year == y].sum())  # noqa: E731
    r["forecast_2026_total"] = fy(2026)
    r["forecast_2026_vs_2024"] = fy(2026) / float(annual[2024])
    r["forecast_2026_peak_month"] = str(fwd[fwd.index.year == 2026].idxmax())
    r["forecast_2026_low_month"] = str(fwd[fwd.index.year == 2026].idxmin())
    c.write_results(HERE, r)

    for lang in c.LANGS:
        draw(lang, r, s, base, trough, recovery, pre, post, bt, fwd, lo, hi, mix, best_method, first, last)

    print(f"{r['months']} months, {r['first_month']} to {r['last_month']}; best: {r['best']}")


if __name__ == "__main__":
    main()
