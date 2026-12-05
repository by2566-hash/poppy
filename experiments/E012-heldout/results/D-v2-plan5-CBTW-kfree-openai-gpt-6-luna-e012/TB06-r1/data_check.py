import csv
import duckdb

PARQUET = "data/crashes.parquet"


def missing_kind(column, value):
    if value is None:
        return "missing/null"
    text = str(value).strip()
    upper = text.upper()
    if not text:
        return "missing/blank"
    if upper in {"UNKNOWN", "UNKN", "N/A", "NA", "NONE", "NULL", "NOT REPORTED", "UNSPECIFIED"}:
        return "missing/unknown-token"
    if column == "borough" and upper not in {
        "BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"
    }:
        return "invalid/non-borough value"
    if column == "zip_code" and (len(text) != 5 or not text.isdigit() or text in {"00000", "10000", "99999"}):
        return "invalid/non-five-digit or default ZIP"
    return None


def main():
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough, zip_code FROM read_parquet('{PARQUET}')")
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    total = con.execute("SELECT count(*) FROM crashes").fetchone()[0]
    add("all crash rows in file", total)
    undated = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
    add("rows with missing crash_date (excluded from year comparisons)", undated)

    yearly = con.execute("""
        SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date) AS first_date,
               max(crash_date) AS last_date
        FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr
    """).fetchall()
    add("number of represented calendar years", len(yearly))
    for year, count, first_date, last_date in yearly:
        full_start = first_date.month == 1 and first_date.day == 1
        full_end = last_date.month == 12 and last_date.day == 31
        add(f"year {year}: crash rows", count)
        add(f"year {year}: observed date range", f"{first_date} through {last_date}")
        add(f"year {year}: partial year", "yes" if not (full_start and full_end) else "no")
    selected_years = set(range(2013, 2026))
    selected_population = sum(count for year, count, _, _ in yearly if year in selected_years)
    add("final-plan population rows, complete years 2013-2025", selected_population)
    complete_yearly = [
        item for item in yearly
        if item[2].month == 1 and item[2].day == 1 and item[3].month == 12 and item[3].day == 31
    ]
    adjacent_changes = [
        (complete_yearly[i][0], complete_yearly[i + 1][0], complete_yearly[i + 1][1] - complete_yearly[i][1])
        for i in range(len(complete_yearly) - 1)
    ]
    if adjacent_changes:
        start_year, end_year, row_change = max(adjacent_changes, key=lambda item: abs(item[2]))
        add("largest absolute neighboring-year change in total crash rows across complete years", f"{start_year} to {end_year}: {row_change:+,} rows")

    # Check each plan's grouping column only over rows with a usable year.
    for column in ("borough", "zip_code"):
        rows = con.execute(f"SELECT year(crash_date), {column} FROM crashes WHERE crash_date IS NOT NULL").fetchall()
        counts_by_year_value = {}
        missing_by_year = {}
        missing_total = 0
        default_values = {"borough": {"0", "OTHER", "UNSPECIFIED"}, "zip_code": {"00000", "10000", "99999", "0"}}[column]
        default_total = 0
        for year, value in rows:
            kind = missing_kind(column, value)
            key = "<NULL>" if value is None else str(value).strip()
            counts_by_year_value[(year, key)] = counts_by_year_value.get((year, key), 0) + 1
            if kind:
                missing_by_year[year] = missing_by_year.get(year, 0) + 1
                missing_total += 1
            normalized = key.upper()
            if normalized in default_values:
                default_total += 1
        add(f"{column}: rows missing/invalid in any form over dated rows", missing_total)
        add(f"{column}: share missing/invalid in any form over dated rows", f"{missing_total / max(1, len(rows)):.6f}")
        pile_label = "designated default/anomalous values" if column == "zip_code" else "designated default values"
        add(f"{column}: rows piled at {pile_label} {sorted(default_values)}", default_total)
        for year, n, _, _ in yearly:
            miss = missing_by_year.get(year, 0)
            add(f"{column}, year {year}: rows missing/invalid in any form", miss)
            add(f"{column}, year {year}: share missing/invalid in any form", f"{miss / max(1, n):.6f}")
            for (group_year, value), value_count in sorted(counts_by_year_value.items(), key=lambda item: (str(item[0][0]), item[0][1])):
                if group_year == year:
                    add(f"{column}, year {year}: rows with group value {value!r}", value_count)
        selected_missing = sum(missing_by_year.get(year, 0) for year in selected_years)
        add(f"{column}: final-plan rows missing/invalid in any form, years 2013-2025", selected_missing)
        add(f"{column}: final-plan share missing/invalid in any form, years 2013-2025", f"{selected_missing / max(1, selected_population):.6f}")
        if column == "zip_code":
            selected_default = sum(
                count for (year, value), count in counts_by_year_value.items()
                if year in selected_years and value.upper() in default_values
            )
            add(f"zip_code: final-plan rows at designated default/anomalous values, years 2013-2025", selected_default)
            selected_10000 = sum(
                count for (year, value), count in counts_by_year_value.items()
                if year in selected_years and value == "10000"
            )
            add("zip_code: final-plan rows with group value '10000', years 2013-2025", selected_10000)

    for output_id in (1, 2):
        with open(f"out/check_{output_id}.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)
    print(f"Wrote checks for {total} rows, {len(yearly)} dated years, and {undated} undated rows.")


if __name__ == "__main__":
    main()
