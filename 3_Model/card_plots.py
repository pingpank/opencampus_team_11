"""Comparison plots for every card decision, in the style of Lennard's plots in `plots_for_testing/`.

For each card, one PNG per product group, saved in `plots_for_testing/<card folder>/`:

  1. What the new inputs add to the forecast, day by day (in €). For 0/1 flags this is the jump on flagged days;
     for numbers (last year's turnover, temperature, ...) it is measured from their training average.
  2. Forecast of the card's model vs. actual turnover in the validation year, with its MAPE.
  3. Forecast of the previous best model vs. actual turnover, with its MAPE.

Usage (from 3_Model/):

    import card_plots
    card_plots.plot_all_cards()          # every card in CARDS
    card_plots.plot_card("card5")        # one card

Each card is compared with the best model at the time it was decided (experiments/LOG.md). The models are refitted
here from their input lists, so the plot can show what each input learned; checks/test_pipeline.py makes sure the
refitted forecasts are identical to the pipeline functions used in the card notebooks.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write files only, no window
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.linear_model import LinearRegression  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "2_BaselineModel"))
sys.path.append(str(ROOT / "0_DataPreparation"))
import pipeline as pl  # noqa: E402

PLOTS_DIR = ROOT / "plots_for_testing"

# Colors: slots 1 and 2 of the validated default palette (dataviz skill), as in Lennard's plots.
NEW_COLOR, BEST_COLOR = "#257de0", "#f47230"
ACTUAL_COLOR, ZERO_COLOR = "#a6a6a6", "#b3b3b3"
TEXT, TEXT_2, GRID = "#1a1a1a", "#595959", "#e6e6e6"

CARD2 = pl.CARD2_CALENDAR + [pl.PREV_YEAR_INPUT]  # card 2 since 2026-12-14: weekday, trend, wave, last year
CARD3 = CARD2 + pl.holiday_columns()

# Every card decision: its inputs, the previous best it was compared with, and the verdict (experiments/LOG.md).
CARDS = {
    "card1": dict(title="Weekday, month, trend", inputs=pl.BASELINE_INPUTS),
    "card2": dict(title="+ last year's turnover, wave instead of months", inputs=CARD2, base="card1", verdict="adopted",
                  folder="card2_previous_year"),
    "card3": dict(title="+ holiday flags", inputs=CARD3, base="card2", verdict="adopted", folder="card3_holidays"),
    "card4": dict(title="+ weather", inputs=CARD3 + pl.WEATHER_COLS, base="card3", verdict="rejected",
                  folder="card4_weather"),
    "card5": dict(title="+ Kiel Week", inputs=CARD3 + ["kiwo"], base="card3", verdict="rejected",
                  folder="card5_kiel_week"),
    "card6": dict(title="+ gift days", inputs=CARD3 + pl.GIFT_DAY_COLS, base="card3", verdict="rejected",
                  folder="card6_gift_days"),
    "card7": dict(title="+ other short-term events", inputs=CARD3 + pl.OTHER_SHORT_TERM_COLS, base="card3",
                  verdict="rejected", folder="card7_short_term_events"),
    "card8": dict(title="+ school holidays", inputs=CARD3 + pl.SCHOOL_VACATION_COLS, base="card3",
                  verdict="rejected", folder="card8_school_holidays"),
}
DECIDED = [c for c in CARDS if "base" in CARDS[c]]

# Turnover axis of the two forecast panels. "auto": per product group, from the 1st to the 99th percentile of the
# group's actual turnover in the validation year, plus a margin, so normal days fill the panel and outliers are cut
# off (each panel says how many days are cut off). The same group gets the same axis in every card.
# A (low, high) tuple fixes the axis; None shows everything.
YLIM = "auto"
YLIM_QUANTILES = (0.01, 0.99)


def auto_ylim(actual, quantiles=YLIM_QUANTILES, margin=0.08):
    """Axis range covering the central part of `actual`, widened by `margin` and rounded outwards to tens."""
    lo, hi = actual.quantile(quantiles[0]), actual.quantile(quantiles[1])
    pad = margin * (hi - lo)
    return max(0, 10 * ((lo - pad) // 10)), 10 * -((-(hi + pad)) // 10)

FILE_NAMES = {1: "bread", 2: "rolls", 3: "croissants", 4: "confectionery", 5: "cakes", 6: "seasonal_bread"}


# --- Model ------------------------------------------------------------------------------------------

def _prepare(rows, inputs):
    """Add the derived input columns a card needs (previous-year input, school-vacation flags)."""
    if set(pl.SCHOOL_VACATION_COLS) & set(inputs):
        rows = pl.add_school_vacation(rows)
    return pl.add_prev_year_input(rows, "mixed")


def fit_card(card, train, rows):
    """Refit `card` (one linear regression per group) on `train` and forecast `rows`.

    Returns (forecast, contribution): `contribution` is what the inputs new in this card add to each forecast (€),
    0/1 flags counted from 0, other inputs from their training mean."""
    spec = CARDS[card]
    inputs = spec["inputs"]
    new = [c for c in inputs if c not in CARDS[spec["base"]]["inputs"]] if "base" in spec else []
    tr, ro = _prepare(train, inputs), _prepare(rows, inputs)
    forecast = pd.Series(float("nan"), index=rows.index)
    contribution = pd.Series(0.0, index=rows.index)
    for g in pl.GROUPS:
        t, r = tr[tr["Warengruppe"] == g], ro[ro["Warengruppe"] == g]
        if not len(r):
            continue
        model = LinearRegression().fit(t[inputs], t["Umsatz"])
        forecast[r.index] = model.predict(r[inputs])
        coef = pd.Series(model.coef_, index=inputs)
        for col in new:
            binary = set(t[col].unique()) <= {0, 1}
            centre = 0 if binary else t[col].mean()
            contribution[r.index] += coef[col] * (r[col] - centre)
    return forecast, contribution


# --- Plots ------------------------------------------------------------------------------------------

def _style(ax, title):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=TEXT)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(ZERO_COLOR)
    ax.tick_params(colors=TEXT_2, labelsize=9, length=0)


def _cut_note(ax, d, column, low, high):
    """Write how many days (actual or forecast) fall outside the axis, so cut-off outliers stay visible as a number."""
    values = d[["Umsatz", column]]
    above = int((values > high).any(axis=1).sum())
    below = int((values < low).any(axis=1).sum())
    parts = [f"{above} days above {high:.0f} €"] * bool(above) + [f"{below} days below {low:.0f} €"] * bool(below)
    if parts:
        ax.text(0.995, 0.97, "cut off: " + ", ".join(parts), transform=ax.transAxes, ha="right", va="top",
                fontsize=9, color=TEXT_2)


def _forecast_panel(ax, d, column, color, label, mape):
    ax.plot(d["Datum"], d["Umsatz"], color=ACTUAL_COLOR, linewidth=1, label="actual turnover 2017/18")
    ax.plot(d["Datum"], d[column], color=color, linewidth=2, label=f"forecast: {label}")
    ax.set_ylabel("Turnover (€)", color=TEXT_2)
    ax.set_ylim(bottom=0)
    ax.legend(loc="upper left", frameon=False, fontsize=9, labelcolor=TEXT)
    _style(ax, f"{label}: MAPE {mape:.2f} %")


def plot_card(card, out_dir=PLOTS_DIR, table=None, ylim=YLIM):
    """Write one PNG per product group for `card` into out_dir/<card folder>/. Returns the list of files.
    `ylim`: turnover axis of both forecast panels: "auto" (default, outliers cut off), a (low, high) tuple, or None
    (show everything)."""
    spec, base = CARDS[card], CARDS[card]["base"]
    table = pl.build_table() if table is None else table
    train, valid = pl.split(table)
    preds = valid[pl.KEY + ["Umsatz"]].copy()
    preds["new"], preds["contribution"] = fit_card(card, train, valid)
    preds["best"], _ = fit_card(base, train, valid)
    scores = pl.mape_table(preds, ["new", "best"])

    folder = Path(out_dir) / spec["folder"]
    folder.mkdir(parents=True, exist_ok=True)
    new_label = f"{card.replace('card', 'Card ')} ({spec['title']})"
    best_label = f"{base.replace('card', 'Card ')} (previous best)"
    files = []
    for g in pl.GROUPS:
        d = preds[preds["Warengruppe"] == g].sort_values("Datum")
        fig, axes = plt.subplots(3, 1, figsize=(12, 12), sharex=True,
                                 gridspec_kw={"height_ratios": [1, 1.3, 1.3], "hspace": 0.35})
        fig.suptitle(
            f"{g} {pl.GROUP_NAMES[g]} · validation year 08/2017 – 07/2018 · {new_label} vs {base.replace('card', 'card ')}"
            f" · {spec['verdict']} (overall MAPE {scores.loc['overall', 'new']:.2f} % vs "
            f"{scores.loc['overall', 'best']:.2f} %)",
            x=0.01, y=0.995, ha="left", fontsize=11, color=TEXT_2)
        fig.subplots_adjust(top=0.94)

        ax = axes[0]
        ax.axhline(0, color=ZERO_COLOR, linewidth=1)
        ax.plot(d["Datum"], d["contribution"], color=NEW_COLOR, linewidth=2)
        ax.set_ylabel("€ per day", color=TEXT_2)
        _style(ax, "What the new inputs add to the forecast")

        _forecast_panel(axes[1], d, "new", NEW_COLOR, new_label, scores.loc[g, "new"])
        _forecast_panel(axes[2], d, "best", BEST_COLOR, best_label, scores.loc[g, "best"])
        if ylim == "auto":
            low, high = auto_ylim(d["Umsatz"])
        elif ylim is None:
            low, high = 0, max(d["Umsatz"].max(), d[["new", "best"]].max().max()) * 1.05
        else:
            low, high = ylim
        for ax, column in [(axes[1], "new"), (axes[2], "best")]:
            ax.set_ylim(low, high)  # same scale in both panels, so the two forecasts can be compared by eye
            _cut_note(ax, d, column, low, high)

        short = d["Datum"].max() - d["Datum"].min() < pd.Timedelta(days=120)  # seasonal bread: ~2 months
        axes[2].xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO) if short else mdates.MonthLocator())
        axes[2].xaxis.set_major_formatter(mdates.DateFormatter("%d %b" if short else "%b %y"))
        axes[2].set_xlim(d["Datum"].min() - pd.Timedelta(days=3), d["Datum"].max() + pd.Timedelta(days=3))

        path = folder / f"group_{g}_{FILE_NAMES[g]}.png"
        fig.savefig(path, dpi=100, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        files.append(path)
    return files


def plot_all_cards(out_dir=PLOTS_DIR, ylim=YLIM):
    """Write the plots for every decided card (cards 2-8). Returns {card: [files]}."""
    table = pl.build_table()
    return {card: plot_card(card, out_dir, table, ylim) for card in DECIDED}
