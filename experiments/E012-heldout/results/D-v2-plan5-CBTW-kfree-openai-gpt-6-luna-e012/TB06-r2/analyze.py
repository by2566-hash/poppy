import duckdb
import matplotlib.pyplot as plt
import pandas as pd


YEARS = list(range(2013, 2026))
BOROUGHS = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"}


def prepare_groups(plan_id):
    column = "borough" if plan_id in (1, 3) else "zip_code"
    data = duckdb.connect().execute(
        f"""
        SELECT crash_date, {column} AS location
        FROM read_parquet('data/crashes.parquet')
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        """
    ).df()
    data["year"] = pd.to_datetime(data["crash_date"]).dt.year
    data["location"] = data["location"].astype("string").str.strip()
    if plan_id in (1, 3):
        data["location"] = data["location"].str.upper()
        data = data[data["location"].isin(BOROUGHS)]
    else:
        data = data[data["location"].str.fullmatch(r"\d{5}", na=False)]
        data = data[~data["location"].isin(["00000", "99999"])]
    return data


def calculate(plan_id):
    data = prepare_groups(plan_id)
    counts = data.groupby(["location", "year"], observed=True).size().rename("crash_count")
    locations = sorted(data["location"].unique())
    grid = pd.MultiIndex.from_product([locations, YEARS], names=["location", "year"])
    annual = counts.reindex(grid, fill_value=0).reset_index()
    annual["prior_count"] = annual.groupby("location")["crash_count"].shift(1)
    annual["change"] = annual["crash_count"] - annual["prior_count"]
    changes = annual.dropna(subset=["prior_count"]).copy()
    metric_column = "largest_positive_annual_increase"
    if plan_id == 3:
        changes["change_percent"] = 100 * changes["change"] / changes["prior_count"]
        metric_column = "largest_positive_annual_increase_percent"
        positive = changes[changes["change_percent"] > 0]
    else:
        positive = changes[changes["change"] > 0]
    if positive.empty:
        maxima = pd.DataFrame(columns=["location", "from_year", "to_year", "count_before", "count_after", metric_column])
    else:
        selection_metric = "change_percent" if plan_id == 3 else "change"
        indices = positive.groupby("location")[selection_metric].idxmax()
        maxima = positive.loc[indices, ["location", "year", "prior_count", "crash_count", selection_metric]].copy()
        maxima = maxima.rename(columns={
            "year": "to_year",
            "prior_count": "count_before",
            "crash_count": "count_after",
            selection_metric: metric_column,
        })
        maxima["from_year"] = maxima["to_year"].astype(int) - 1
        maxima["count_before"] = maxima["count_before"].astype(int)
        maxima["count_after"] = maxima["count_after"].astype(int)
        if plan_id == 3:
            maxima[metric_column] = maxima[metric_column].astype(float)
        else:
            maxima[metric_column] = maxima[metric_column].astype(int)
        maxima = maxima[["location", "from_year", "to_year", "count_before", "count_after", metric_column]]
    maxima = maxima.sort_values([metric_column, "location"], ascending=[False, True]).reset_index(drop=True)
    return maxima


def plot(plan_id, maxima):
    location_label = "borough" if plan_id in (1, 3) else "ZIP code"
    shown = maxima.head(5 if plan_id == 1 else 15).copy()
    if plan_id == 3:
        shown = maxima.head(5).copy()
    shown["interval"] = shown["from_year"].astype(int).astype(str) + "–" + shown["to_year"].astype(int).astype(str)
    shown["axis_label"] = shown["location"].astype(str) + "  (" + shown["interval"] + ")"
    shown = shown.iloc[::-1].reset_index(drop=True)
    shown.to_csv(f"out/values_{plan_id}.csv", index=False)

    fig_height = 4.8 if plan_id in (1, 3) else 8.1
    fig, ax = plt.subplots(figsize=(10.5, fig_height))
    fig.subplots_adjust(left=0.25, right=0.96, bottom=0.19, top=0.83)
    metric_column = "largest_positive_annual_increase_percent" if plan_id == 3 else "largest_positive_annual_increase"
    bars = ax.barh(shown["axis_label"], shown[metric_column], color="#286A8E")
    if plan_id == 3:
        labels = [f"{value:.1f}%" for value in shown[metric_column]]
        ax.set_xlabel("Increase relative to same borough's prior-year crash count")
    else:
        labels = [f"{int(value):,}" for value in shown[metric_column]]
        ax.set_xlabel("Increase in crash rows from prior year")
    ax.bar_label(bars, labels=labels, padding=4, fontsize=9)
    ax.set_ylabel(location_label.title())
    if plan_id in (1, 3):
        chart_group = "recognized NYC boroughs"
        if plan_id == 3:
            limitation = "Only recognized boroughs are counted; borough completeness varies over time. Percentage growth uses prior-year crash counts, not exposure."
        else:
            limitation = "Only crashes with a recognized borough are counted; borough completeness varies over time. Counts are not exposure-adjusted."
    else:
        chart_group = "valid five-digit ZIP codes (top 15 shown)"
        limitation = "Only crashes with a valid ZIP code are counted; ZIP completeness varies over time. Counts are not exposure-adjusted."
    measure_title = "Largest one-year percentage increase in police-reported motor vehicle crash counts" if plan_id == 3 else "Largest one-year increase in police-reported motor vehicle crash counts"
    ax.set_title(
        measure_title + "\n" + f"{chart_group}, complete calendar years 2013–2025",
        loc="left",
        fontsize=13,
        pad=16,
    )
    fig.text(0.02, 0.025, limitation, ha="left", va="bottom", fontsize=8, color="#444444")
    ax.grid(axis="x", alpha=0.22)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    xmax = float(shown[metric_column].max()) if len(shown) else 1
    ax.set_xlim(0, xmax * 1.18)
    fig.savefig(f"out/option_{plan_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


for plan_id in (1, 2, 3):
    ranked = calculate(plan_id)
    plot(plan_id, ranked)
