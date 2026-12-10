import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


con = duckdb.connect()
base = """
    SELECT
      CASE
        WHEN on_street_name IS NULL
          OR trim(on_street_name) = ''
          OR upper(trim(on_street_name)) IN
            ('UNKNOWN', 'UNKN', 'N/A', 'NA', 'NONE', 'NULL', 'NOT REPORTED', 'UNSPECIFIED',
             'NO NAME', 'NO STREET', 'UNNAMED', 'UNNAMED STREET', 'UNKNOWN STREET', 'NAN', 'NIL', '-', '?')
          OR regexp_matches(trim(on_street_name), '^[+-]?[0-9]+([.][0-9]+)?$')
        THEN 'Unknown street'
        ELSE upper(trim(on_street_name))
      END AS street,
      number_of_persons_injured,
      number_of_persons_killed
    FROM read_parquet('data/crashes.parquet')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND upper(trim(borough)) = 'MANHATTAN'
"""
data = con.execute(base).fetchdf()
data["street"] = data["street"].fillna("Unknown street")


def chart(frame, value_col, id_num, title, subtitle, formatter, note):
    named = frame[frame["street"] != "Unknown street"].nlargest(10, value_col).copy()
    unknown = frame[frame["street"] == "Unknown street"].copy()
    shown = pd.concat([named, unknown], ignore_index=True)
    shown.to_csv(f"out/values_{id_num}.csv", index=False)

    plot = shown.iloc[::-1].copy()
    colors = ["#9a9a9a" if name == "Unknown street" else "#176B87" for name in plot["street"]]
    fig_height = max(6.4, 0.48 * len(plot) + 2.8)
    fig, ax = plt.subplots(figsize=(12, fig_height))
    bars = ax.barh(plot["street"], plot[value_col], color=colors, height=0.72)
    ax.set_title(title, loc="left", fontsize=18, weight="bold", pad=34)
    ax.text(0, 1.015, subtitle, transform=ax.transAxes, ha="left", va="bottom", fontsize=10.5, color="#444444")
    ax.set_xlabel("Recorded count" if id_num != 3 else "Share of crashes (%)", fontsize=10)
    ax.set_ylabel("")
    ax.grid(axis="x", color="#d9d9d9", linewidth=0.7)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, plot[value_col]):
        ax.text(bar.get_width(), bar.get_y() + bar.get_height() / 2, f" {formatter(value)}", va="center", fontsize=9)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#999999")
    fig.text(0.12, 0.025, note, ha="left", va="bottom", fontsize=9, color="#4d4d4d", wrap=True)
    fig.tight_layout(rect=(0.10, 0.07, 0.96, 0.95))
    fig.savefig(f"out/option_{id_num}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


casualties = con.execute(
    f"""SELECT street,
        count(*) AS manhattan_crash_rows,
        sum(number_of_persons_injured) AS recorded_injuries,
        sum(number_of_persons_killed) AS recorded_deaths
      FROM ({base}) AS crashes
      GROUP BY street"""
).fetchdf()
casualties[["recorded_injuries", "recorded_deaths"]] = casualties[["recorded_injuries", "recorded_deaths"]].fillna(0)
casualties["recorded_casualties"] = casualties["recorded_injuries"] + casualties["recorded_deaths"]
casualties = casualties.sort_values("recorded_casualties", ascending=False)
chart(
    casualties,
    "recorded_casualties",
    1,
    "Manhattan streets with the most recorded casualties | 2013–2025",
    "Sum of recorded injuries and deaths across police-reported crashes; top 10 named streets",
    lambda x: f"{x:,.0f}",
    "Not adjusted for traffic or travel exposure; Unknown street is shown separately. Missing outcome values are omitted from their field's sum.",
)

fatalities = con.execute(
    f"""SELECT street,
        count(*) AS manhattan_crash_rows,
        sum(number_of_persons_killed) AS recorded_deaths
      FROM ({base}) AS crashes
      GROUP BY street"""
).fetchdf()
fatalities["recorded_deaths"] = fatalities["recorded_deaths"].fillna(0)
fatalities = fatalities.sort_values("recorded_deaths", ascending=False)
chart(
    fatalities,
    "recorded_deaths",
    2,
    "Manhattan streets with the most recorded deaths | 2013–2025",
    "Sum of recorded persons killed in police-reported crashes; top 10 named streets",
    lambda x: f"{x:,.0f}",
    "Not adjusted for traffic or travel exposure; Unknown street is shown separately. Missing persons-killed values are omitted from the sum.",
)

fatal_share = con.execute(
    f"""SELECT street,
        count(*) AS crashes_with_known_death_status,
        count(*) FILTER (WHERE number_of_persons_killed > 0) AS fatal_crashes
      FROM ({base}) AS crashes
      WHERE number_of_persons_killed IS NOT NULL
      GROUP BY street"""
).fetchdf()
fatal_share["fatal_crash_share"] = fatal_share["fatal_crashes"] / fatal_share["crashes_with_known_death_status"]
named = fatal_share[
    (fatal_share["street"] != "Unknown street")
    & (fatal_share["crashes_with_known_death_status"] >= 500)
].nlargest(10, "fatal_crash_share")
unknown = fatal_share[fatal_share["street"] == "Unknown street"]
fatal_share_chart = pd.concat([named, unknown], ignore_index=True)
fatal_share_chart["fatal_crash_share_percent"] = fatal_share_chart["fatal_crash_share"] * 100
chart(
    fatal_share_chart,
    "fatal_crash_share_percent",
    3,
    "Fatal-crash share on Manhattan streets | 2013–2025",
    "Fatal crashes ÷ crashes with known death status; named streets require at least 500 crashes",
    lambda x: f"{x:.2f}%",
    "Police-reported crashes only; this is not exposure-adjusted risk. Unknown street is context, not ranked; six missing death outcomes are excluded.",
)
