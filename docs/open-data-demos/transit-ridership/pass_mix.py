"""How the mix of Calgary Transit passes changed, 2014 to 2024.

Prints the ridership figures quoted in the post "Calgary's transit passes didn't
disappear. The mix changed." and draws its chart, transit-pass-mix.png, next to
this script. It uses the snapshot in inputs/, the same one as build.py.

Shares are of the rides the City assigns to a type of fare. The data counts rides,
not people, so it cannot show whether the same riders changed passes.

    python docs/open-data-demos/transit-ridership/pass_mix.py

The April 2017 price change marked on the chart is not in the data. Source:
https://globalnews.ca/news/3723049/city-of-calgary-sells-70k-sliding-scale-low-income-transit-passes-in-first-3-months
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
BLUE, ORANGE, INK, MUTED = "#257de0", "#f47230", "#191919", "#666666"

FARES = {
    "regular": ["adult_monthly_pass", "youth_monthly_pass"],
    "low_income": ["adult_low_income_monthly_pass", "youth_low_income_monthly_pass", "seniors_low_income_pass"],
    "other_passes": ["u_pass", "seniors_regular_pass"],
    "cash": ["adult_cash_single_ticket_ride", "youth_cash_single_ticket_ride"],
    "books": ["adult_book_of_tickets", "youth_book_of_tickets"],
    "day_passes": ["adult_day_pass", "youth_day_pass"],
}
FIRST_HALF = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
LAST_QUARTER = ["Oct", "Nov", "Dec"]


def load():
    """Monthly rides, in millions, by group of fares."""
    raw = pd.read_csv(HERE / "inputs" / "ridership.csv.gz").dropna(subset=["ridership"])
    rides = raw[["year", "month"]].copy()
    for group, columns in FARES.items():
        rides[group] = raw[[f"{c}_ridership" for c in columns]].sum(axis=1) / 1e6
    rides["total"] = rides[list(FARES)].sum(axis=1)
    rides["all_passes"] = rides[["regular", "low_income", "other_passes"]].sum(axis=1)
    rides["pay_per_ride"] = rides["cash"] + rides["books"]
    # Adult and youth only: these are the monthly passes whose price changed in April 2017.
    rides["low_income_monthly"] = raw[[f"{c}_ridership" for c in FARES["low_income"][:2]]].sum(axis=1) / 1e6
    return rides


def shares(totals):
    return 100 * totals.drop(columns="total").div(totals["total"], axis=0)


def report(rides, yearly, share):
    columns = ["regular", "low_income", "all_passes", "cash", "books", "pay_per_ride"]
    print("Share of fare-product rides, %\n", share.loc[2014:2024, columns].round(1).to_string())
    print("\nMillions of rides\n", yearly.loc[[2016, 2019, 2024], columns[:3]].round(1).to_string())
    change = yearly.loc[2019] - yearly.loc[2016]
    print(f"\n2016 to 2019, millions: low-income {change.low_income:+.1f}, regular {change.regular:+.1f}")
    print(f"All passes, 2024 against 2019: {100 * (yearly.all_passes[2024] / yearly.all_passes[2019] - 1):+.0f}%")
    q4 = rides[rides.month.isin(LAST_QUARTER)].groupby("year").low_income_monthly.sum()
    print(f"Adult and youth low-income, Oct-Dec: 2016 {q4[2016]:.1f}M, 2017 {q4[2017]:.1f}M ({100 * (q4[2017] / q4[2016] - 1):+.0f}%)")
    half = shares(rides[rides.month.isin(FIRST_HALF)].drop(columns="month").groupby("year").sum()).loc[2025]
    print(f"First half of 2025: low-income {half.low_income:.0f}%, regular {half.regular:.0f}%")


def draw(share):
    plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=125, facecolor="white")
    for group, color, gap in (("regular", BLUE, 1.8), ("low_income", ORANGE, -3.4)):
        ax.plot(share.index, share[group], color=color, lw=2.5, marker="o", ms=8, mec="white", mew=2)
        for year in (2014, 2019, 2024):
            ax.text(year, share[group][year] + gap, f"{share[group][year]:.0f}%", ha="center",
                    fontsize=15, weight="bold", color=INK)
    for height, label, color in ((50, "Regular monthly passes (adult and youth)", BLUE),
                                 (17, "Low-income passes\n(adult, youth and senior)", ORANGE)):
        ax.plot([2020.15], [height], "o", ms=9, color=color)
        ax.text(2020.3, height, label, fontsize=14, color=INK, va="center")
    ax.plot([2017, 2017], [0, 16], color=MUTED, lw=1.2, ls=(0, (5, 4)))
    ax.text(2017.12, 5, "April 2017: low-income pass\nprices start to depend on income",
            fontsize=12.5, color=MUTED, va="center")

    ax.set_xlim(2013.6, 2024.5)
    ax.set_ylim(0, 64)
    ax.set_xticks(range(2014, 2025))
    ax.set_yticks(range(0, 61, 20), [f"{v}%" for v in range(0, 61, 20)])
    ax.grid(axis="y", color="#e7e7e7")
    ax.set_axisbelow(True)
    ax.tick_params(length=0, labelsize=13, labelcolor=MUTED)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#c2c2c2")
    fig.subplots_adjust(left=0.06, right=0.97, top=0.8, bottom=0.17)

    fig.text(0.03, 0.92, "Calgary's transit passes didn't disappear. The mix changed.",
             fontsize=25, weight="bold", color=INK)
    fig.text(0.03, 0.86, f"Share of fare-product ridership. All passes together: {share.all_passes[2014]:.0f}% in 2014, "
             f"{share.all_passes[2024]:.0f}% in 2024", fontsize=15, color=MUTED)
    fig.text(0.03, 0.035, "Data: City of Calgary open data (Calgary Transit Ridership). University passes and regular "
             "senior passes are not drawn.\nAnalysis: Dramane Salifou, Synaptiq Atelier. Not a City of Calgary publication.",
             fontsize=12, color=MUTED, linespacing=1.4)
    fig.savefig(HERE / "transit-pass-mix.png", facecolor="white")


if __name__ == "__main__":
    rides = load()
    yearly = rides.drop(columns="month").groupby("year").sum()
    share = shares(yearly)
    report(rides, yearly, share)
    draw(share.loc[2014:2024])
