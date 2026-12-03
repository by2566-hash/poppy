from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"

parquet_sql = str(PARQUET).replace("'", "''")
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_sql}')")

street_ok = """on_street_name IS NOT NULL AND trim(on_street_name) <> '' AND
    lower(trim(on_street_name)) NOT IN ('unknown','unk','n/a','na','not known',
    'unspecified','unknown street','-','--','0','none','null','not applicable')"""
population_filter = f"""year(crash_date) BETWEEN 2013 AND 2025
    AND upper(trim(coalesce(borough, ''))) = 'MANHATTAN' AND {street_ok}"""

queries = {
    1: f"""SELECT upper(trim(on_street_name)) AS street_name,
                  count(*)::BIGINT AS crash_rows
           FROM crashes WHERE {population_filter}
           GROUP BY street_name ORDER BY crash_rows DESC, street_name LIMIT 10""",
    2: f"""SELECT upper(trim(on_street_name)) AS street_name,
                  sum(number_of_persons_injured)::BIGINT AS injured_people
           FROM crashes WHERE {population_filter}
           GROUP BY street_name ORDER BY injured_people DESC, street_name LIMIT 10""",
}

settings = {
    1: {
        "value": "crash_rows",
        "title": "Police-reported crash count by Manhattan street name",
        "subtitle": "2013–2025 • crash rows assigned by recorded on_street_name • not exposure-adjusted",
        "xlabel": "Police-reported crashes",
        "color": "#176B87",
        "format": "{:,.0f}",
    },
    2: {
        "value": "injured_people",
        "title": "Reported injured people in crashes by Manhattan street name",
        "subtitle": "2013–2025 • crash injuries assigned by recorded on_street_name • not exposure-adjusted",
        "xlabel": "Reported injured people",
        "color": "#C14D36",
        "format": "{:,.0f}",
    },
}

for option_id, query in queries.items():
    df = con.execute(query).df()
    spec = settings[option_id]
    df.to_csv(OUT / f"values_{option_id}.csv", index=False)

    plotted = df.sort_values(spec["value"], ascending=True)
    fig, ax = plt.subplots(figsize=(12, 7.5), layout="constrained")
    bars = ax.barh(plotted["street_name"], plotted[spec["value"]], color=spec["color"], height=0.72)
    ax.bar_label(bars, labels=[spec["format"].format(v) for v in plotted[spec["value"]]],
                 padding=5, fontsize=10, color="#222222")
    ax.set_title(spec["title"], loc="left", fontsize=18, fontweight="bold", pad=34)
    ax.text(0, 1.015, spec["subtitle"], transform=ax.transAxes,
            ha="left", va="bottom", fontsize=10.5, color="#4A5560")
    ax.set_xlabel(spec["xlabel"], fontsize=11, labelpad=9)
    ax.set_ylabel("")
    ax.grid(axis="x", color="#D9DEE3", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#AAB2B9")
    ax.tick_params(axis="y", length=0, labelsize=10.5, pad=7)
    ax.tick_params(axis="x", labelsize=9.5, colors="#505860")
    ax.set_xlim(0, max(plotted[spec["value"]]) * 1.19)
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, facecolor="white")
    plt.close(fig)

con.close()
