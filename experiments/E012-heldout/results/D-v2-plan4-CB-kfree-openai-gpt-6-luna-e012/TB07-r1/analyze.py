from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unk", "unspecified", "not known", "not reported", "n/a", "na", "none", "null"}
GROUPS = ["Ambulance/fire-truck involved", "Other identifiable vehicle type", "Vehicle type unavailable"]


def is_usable(value):
    if pd.isna(value):
        return False
    return str(value).strip().casefold() not in UNKNOWN


def is_emergency(value):
    if not is_usable(value):
        return False
    text = " ".join(str(value).casefold().replace("-", " ").replace("/", " ").split())
    return "ambulance" in text or "fire truck" in text or "firetruck" in text or "fire engine" in text


def load_data():
    con = duckdb.connect()
    parquet = str(ROOT / "data" / "crashes.parquet")
    columns = ["crash_date", "number_of_persons_injured", *VEHICLE_COLUMNS]
    selected = ", ".join(f'"{column}"' for column in columns)
    data = con.execute(f"SELECT {selected} FROM read_parquet(?)", [parquet]).df()
    data["crash_date"] = pd.to_datetime(data["crash_date"], errors="coerce")
    data = data[data["crash_date"].notna() & data["number_of_persons_injured"].notna()].copy()
    data["year"] = data["crash_date"].dt.year
    usable = pd.DataFrame({column: data[column].map(is_usable) for column in VEHICLE_COLUMNS}, index=data.index)
    emergency = pd.DataFrame({column: data[column].map(is_emergency) for column in VEHICLE_COLUMNS}, index=data.index).any(axis=1)
    data["group"] = "Vehicle type unavailable"
    data.loc[usable.any(axis=1), "group"] = "Other identifiable vehicle type"
    data.loc[emergency, "group"] = "Ambulance/fire-truck involved"
    return data


def make_values(data, option):
    data = data.copy()
    data["injury_crash"] = data["number_of_persons_injured"] >= 1
    rows = []
    for (year, group), part in data.groupby(["year", "group"], sort=True):
        crashes = int(len(part))
        injured_people = int(part["number_of_persons_injured"].sum())
        injury_crashes = int(part["injury_crash"].sum())
        value = injury_crashes / crashes if option == 1 else injured_people / crashes
        rows.append({
            "year": int(year),
            "vehicle_involvement_group": group,
            "measure": "share of crashes with >=1 injured person" if option == 1 else "mean persons injured per crash",
            "value": value,
            "denominator_crashes": crashes,
            "injury_crashes": injury_crashes,
            "persons_injured_sum": injured_people,
        })
    return pd.DataFrame(rows)


def plot(values, option):
    fig, ax = plt.subplots(figsize=(11, 6.5))
    for group in GROUPS:
        series = values[values["vehicle_involvement_group"] == group]
        ax.plot(series["year"], series["value"] * (100 if option == 1 else 1), marker="o", linewidth=2, markersize=4, label=group)
    ax.set_xlabel("Crash year (2012 and 2026 partial)")
    if option == 1:
        ax.set_ylabel("Crashes with ≥1 injured person (%)")
        ax.set_title("Share of crashes with recorded injuries by vehicle involvement — NYC police-reported crashes, 2012–2026", loc="left", fontsize=14, weight="bold", pad=35)
        limitation = "Share = crashes with ≥1 recorded injured person / crashes with known injury count. Vehicle types are text-matched; unavailable types shown separately; 2012 and 2026 partial."
        ax.text(0, 1.025, limitation, transform=ax.transAxes, fontsize=8.5, color="#444444", va="bottom")
    else:
        ax.set_ylabel("Mean persons injured per crash")
        ax.set_title("Mean persons injured per crash by vehicle involvement — NYC police-reported crashes, 2012–2026", loc="left", fontsize=14, weight="bold", pad=35)
        limitation = "Mean = sum of recorded persons injured / crashes with known injury count. Vehicle types are text-matched; unavailable types shown separately; 2012 and 2026 partial."
        ax.text(0, 1.025, limitation, transform=ax.transAxes, fontsize=8.5, color="#444444", va="bottom")
    ax.set_xticks(sorted(values["year"].unique()))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, loc="best")
    fig.tight_layout()
    fig.savefig(OUT / f"option_{option}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    data = load_data()
    for option in (1, 2):
        values = make_values(data, option)
        values.to_csv(OUT / f"values_{option}.csv", index=False, float_format="%.8f")
        plot(values, option)


if __name__ == "__main__":
    main()
