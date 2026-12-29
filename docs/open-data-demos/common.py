"""Shared helpers for the open-data demo case studies.

Each demo folder holds a ``build.py`` that downloads a snapshot of one City of
Calgary open dataset, computes the figures quoted in its write-up and draws the
charts. This module carries what they share: the Socrata download with a local
cache, and the chart style.

Chart colours are the validated categorical slots from the dataviz palette
(blue, orange, aqua: checked for colour-blind separation and contrast on white).
Charts are static PNGs on a white surface, so a legend or direct labels carry
series identity, and every number is also in the write-up's tables.

Every chart is drawn once per language in ``LANGS``: English into ``figures/``
and French into ``figures/fr/``, with the number formats of each language
(``8.9M`` and ``14%`` in English, ``8,9 M`` and ``14 %`` in French).

Dependencies: pandas, numpy, matplotlib (standard library for the download).
"""
from __future__ import annotations

import io
import json
import os
import time
import urllib.parse
import urllib.request

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter, PercentFormatter  # noqa: E402

PORTAL = "https://data.calgary.ca/resource"
USER_AGENT = "open-data-demo/1.0"

# Validated categorical slots, in fixed order (never cycled).
SERIES = ["#257de0", "#f47230", "#00b894"]
INK = "#191919"
INK_2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
SURFACE = "#ffffff"


def fetch(dataset_id: str, params: dict, cache_dir: str, name: str, refresh: bool = False) -> pd.DataFrame:
    """Download a SoQL query result as CSV, caching it under ``cache_dir/name.csv.gz``.

    The cached, gzipped CSV is the snapshot the write-up's numbers come from. Pass
    ``refresh=True`` (``--refresh`` on the command line) to pull the portal again.
    Large results are paged with $limit/$offset.
    """
    os.makedirs(cache_dir, exist_ok=True)
    path = os.path.join(cache_dir, f"{name}.csv.gz")
    if os.path.exists(path) and not refresh:
        return pd.read_csv(path)

    page, offset, frames = 50000, 0, []
    while True:
        q = dict(params)
        q.setdefault("$order", ":id")
        q["$limit"], q["$offset"] = page, offset
        url = f"{PORTAL}/{dataset_id}.csv?{urllib.parse.urlencode(q)}"
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    body = r.read().decode("utf-8")
                break
            except OSError:
                if attempt == 3:
                    raise
                time.sleep(2 ** attempt)
        frame = pd.read_csv(io.StringIO(body))
        frames.append(frame)
        if len(frame) < page:
            break
        offset += page
    df = pd.concat(frames, ignore_index=True)
    df.to_csv(path, index=False, compression={"method": "gzip", "mtime": 0})
    with open(os.path.join(cache_dir, f"{name}.query.json"), "w", encoding="utf-8") as f:
        json.dump({"dataset": dataset_id, "params": params,
                   "downloaded": time.strftime("%Y-%m-%d")}, f, indent=2)
    return df


def style() -> None:
    plt.rcParams.update({
        "font.family": ["Segoe UI", "DejaVu Sans", "sans-serif"],
        "font.size": 11,
        "text.color": INK,
        "axes.edgecolor": AXIS,
        "axes.labelcolor": INK_2,
        "axes.titlecolor": INK,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 14,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 1,
        "xtick.color": INK_2,
        "ytick.color": INK_2,
        "ytick.left": False,
        "lines.linewidth": 2,
        "lines.solid_capstyle": "round",
        "lines.solid_joinstyle": "round",
        "legend.frameon": False,
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
    })


def heading(fig, title: str, sub: str = "") -> None:
    """Title and a secondary-ink subtitle, left-aligned at the top of the figure.

    Leave about 15% of the figure height free at the top (subplots_adjust top=0.85).
    """
    fig.text(0.012, 0.975, title, color=INK, fontsize=15, fontweight="bold", ha="left", va="top")
    if sub:
        fig.text(0.012, 0.915, sub, color=INK_2, fontsize=10.5, ha="left", va="top")


def source_note(fig, text: str) -> None:
    fig.text(0.01, 0.01, text, color=INK_2, fontsize=8.5, ha="left", va="bottom")


def save(fig, out_dir: str, name: str) -> str:
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{name}.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def millions(x, _pos=None) -> str:
    return f"{x / 1e6:.0f}M" if x else "0"


# --- Languages -------------------------------------------------------------------

LANGS = ("en", "fr")
NBSP = "\u00a0"
MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "fr": ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."],
}


def figures_dir(here: str, lang: str) -> str:
    """``figures/`` for English, ``figures/<lang>/`` for any other language."""
    return os.path.join(here, "figures") if lang == "en" else os.path.join(here, "figures", lang)


def month_year(period, lang: str, sep: str = " ") -> str:
    """``Apr 2020`` / ``avr. 2020`` for a pandas Period or Timestamp."""
    return f"{MONTHS[lang][period.month - 1]}{sep}{period.year}"


def num(x, decimals: int = 0, lang: str = "en") -> str:
    """``3,277`` and ``8.9`` in English; ``3 277`` and ``8,9`` in French."""
    text = f"{x:,.{decimals}f}"
    if lang == "fr":
        text = text.replace(",", "\x00").replace(".", ",").replace("\x00", NBSP)
    return text


def pct(x, decimals: int = 0, lang: str = "en") -> str:
    """``14%`` in English, ``14 %`` in French, for a share between 0 and 1."""
    if lang == "en":
        return f"{x:.{decimals}%}"
    return num(x * 100, decimals, lang) + NBSP + "%"


def mln(x, decimals: int = 1, lang: str = "en") -> str:
    """Millions: ``8.9M`` in English, ``8,9 M`` in French."""
    if lang == "en":
        return f"{x / 1e6:.{decimals}f}M"
    return num(x / 1e6, decimals, lang) + NBSP + "M"


def pct_axis(lang: str):
    """Axis formatter for shares between 0 and 1."""
    if lang == "en":
        return PercentFormatter(1, decimals=0)
    return FuncFormatter(lambda v, _pos=None: pct(v, 0, lang))


def int_axis(lang: str):
    return FuncFormatter(lambda v, _pos=None: num(v, 0, lang))


def millions_axis(lang: str):
    if lang == "en":
        return FuncFormatter(millions)
    return FuncFormatter(lambda v, _pos=None: (num(v / 1e6, 0, lang) + NBSP + "M") if v else "0")


def write_results(out_dir: str, results: dict) -> None:
    with open(os.path.join(out_dir, "results.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, default=float)
