import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import PowerNorm
from matplotlib.patches import Rectangle


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
HOURS = list(range(24))


for plan_id in (1, 2, 3):
    plan = json.loads((OUT / f"plan_{plan_id}.json").read_text())["final_plan"]
    if plan_id == 1:
        measures = """
            sum(number_of_pedestrians_injured) AS pedestrian_injuries,
            sum(number_of_pedestrians_killed) AS pedestrian_deaths,
            sum(number_of_pedestrians_injured + number_of_pedestrians_killed) AS pedestrian_casualties
        """
        value_col = "pedestrian_casualties"
        value_label = "Pedestrian casualties"
        title = "Reported pedestrian casualties in NYC motor-vehicle crashes"
        colorbar_label = "Pedestrian casualties (people)"
        subtitle = "Counts show reported harm, not risk per pedestrian exposure."
    elif plan_id == 2:
        measures = "sum(number_of_pedestrians_killed) AS pedestrian_deaths"
        value_col = "pedestrian_deaths"
        value_label = "Pedestrian deaths"
        title = "Reported pedestrian deaths in NYC motor-vehicle crashes"
        colorbar_label = "Pedestrian deaths (people)"
        subtitle = "Counts show reported deaths, not risk per pedestrian exposure."
    else:
        measures = """
            sum(number_of_pedestrians_injured) AS pedestrian_injuries,
            sum(number_of_pedestrians_killed) AS pedestrian_deaths,
            sum(number_of_pedestrians_injured + number_of_pedestrians_killed) AS pedestrian_casualties,
            100.0 * sum(number_of_pedestrians_killed)
              / nullif(sum(number_of_pedestrians_injured + number_of_pedestrians_killed), 0) AS deaths_per_100_casualties
        """
        value_col = "deaths_per_100_casualties"
        value_label = "Deaths per 100 casualties"
        title = "Fatal share of reported pedestrian casualties in NYC crashes"
        colorbar_label = "Pedestrian deaths per 100 casualties"
        subtitle = "Conditional severity among reported casualties, not pedestrian exposure risk."

    df = duckdb.sql(
        f"""
        SELECT isodow(crash_date) - 1 AS weekday,
               hour(crash_time) AS hour,
               {measures}
        FROM read_parquet('{PARQUET}')
        WHERE year(crash_date) BETWEEN 2013 AND 2025
          AND crash_time IS NOT NULL
          AND number_of_pedestrians_killed IS NOT NULL
          {"AND number_of_pedestrians_injured IS NOT NULL" if plan_id in (1, 3) else ""}
        GROUP BY 1, 2
        """
    ).df()

    grid = pd.MultiIndex.from_product([range(7), HOURS], names=["weekday", "hour"]).to_frame(index=False)
    values = grid.merge(df, on=["weekday", "hour"], how="left")
    for col in values.columns:
        if col not in ("weekday", "hour"):
            values[col] = values[col].fillna(0)
    if plan_id == 3:
        values.loc[values["pedestrian_casualties"] == 0, value_col] = np.nan

    values.insert(0, "weekday_name", values["weekday"].map(dict(enumerate(DAY_NAMES))))
    values["hour_label"] = values["hour"].map(lambda h: f"{h:02d}:00")
    csv_cols = ["weekday_name", "weekday", "hour", "hour_label"] + [
        col for col in values.columns if col not in {"weekday_name", "weekday", "hour", "hour_label"}
    ]
    values[csv_cols].to_csv(OUT / f"values_{plan_id}.csv", index=False)

    matrix = values.pivot(index="weekday", columns="hour", values=value_col).reindex(index=range(7), columns=HOURS)
    array = matrix.to_numpy(dtype=float)
    finite = array[np.isfinite(array)]
    vmax = float(np.nanpercentile(finite, 98)) if len(finite) else 1.0
    vmax = max(vmax, float(np.nanmax(finite)) * 0.35 if len(finite) else 1.0, 0.1)

    fig, ax = plt.subplots(figsize=(16, 6.8), constrained_layout=False)
    masked = np.ma.masked_invalid(array)
    if plan_id in (1, 2):
        image = ax.imshow(masked, aspect="auto", cmap="YlOrRd", norm=PowerNorm(gamma=0.58, vmin=0, vmax=vmax))
    else:
        image = ax.imshow(masked, aspect="auto", cmap="YlOrRd", vmin=0, vmax=max(5, vmax))
    ax.set_xticks(HOURS, [f"{hour:02d}" for hour in HOURS], fontsize=8)
    ax.set_yticks(range(7), DAY_NAMES, fontsize=9)
    ax.set_xlabel("Recorded crash hour")
    ax.set_ylabel("Day of crash date")
    ax.set_xticks(np.arange(-0.5, 24, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, 7, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=0.8)
    ax.tick_params(which="minor", bottom=False, left=False)

    # Outline weekend late-night cells. Weekend is the Saturday/Sunday crash date;
    # late night is 22:00–05:59, assigning after-midnight hours to that date.
    for weekday in (5, 6):
        for hour in (*range(0, 6), 22, 23):
            ax.add_patch(Rectangle((hour - 0.5, weekday - 0.5), 1, 1, fill=False,
                                   edgecolor="#005a8d", linewidth=1.6, linestyle="--"))

    if plan_id in (1, 2):
        for weekday in range(7):
            for hour in HOURS:
                value = array[weekday, hour]
                color = "white" if value > vmax * 0.5 else "#282828"
                label = f"{int(value):,}"
                ax.text(hour, weekday, label, ha="center", va="center", fontsize=5.4, color=color)
    else:
        for weekday in range(7):
            for hour in HOURS:
                value = array[weekday, hour]
                denominator = values.loc[(values.weekday == weekday) & (values.hour == hour), "pedestrian_casualties"].iloc[0]
                if np.isfinite(value) and denominator >= 25:
                    ax.text(hour, weekday, f"{value:.1f}", ha="center", va="center", fontsize=5.4,
                            color="white" if value > 2.5 else "#282828")

    cbar = fig.colorbar(image, ax=ax, pad=0.012)
    cbar.set_label(colorbar_label)
    fig.suptitle(title, fontsize=16, fontweight="bold", y=0.98)
    ax.set_title(subtitle, fontsize=10, pad=10)
    fig.text(
        0.5,
        0.015,
        "2013–2025 complete calendar years; 2012 and 2026 partial years excluded. "
        "Weekend = Saturday/Sunday by crash date; late night = 22:00–05:59 (outlined cells). "
        "23,787 records have a midnight time; retained as valid but possibly defaulted."
        + (" Cells with fewer than 25 casualties are unlabeled; zero-casualty cells are blank." if plan_id == 3 else ""),
        ha="center",
        fontsize=8,
    )
    fig.subplots_adjust(left=0.09, right=0.94, top=0.87, bottom=0.11)
    fig.savefig(OUT / f"option_{plan_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    subset = values[(values.weekday.isin([5, 6])) & (values.hour.isin([0, 1, 2, 3, 4, 5, 22, 23]))]
    print(f"OPTION {plan_id}: highest {value_label} cell(s)")
    print(values.nlargest(5, value_col)[["weekday_name", "hour_label", value_col]].to_string(index=False))
    if plan_id in (1, 2):
        weekend_late_total = int(subset[value_col].sum())
        other_total = int(values.loc[~values.index.isin(subset.index), value_col].sum())
        print(f"weekend-late-night cells total={weekend_late_total:,}; all other cells total={other_total:,}")
    else:
        print("weekend-late-night cells, ranked by deaths per 100 casualties:")
        print(subset.nlargest(5, value_col)[["weekday_name", "hour_label", value_col, "pedestrian_casualties"]].to_string(index=False))
