import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
UNKNOWN = {"", "unknown", "unspecified", "not known", "not provided", "n/a", "na", "null"}


def main():
    con = duckdb.connect()
    parquet_literal = str(PARQUET).replace("'", "''")
    con.execute(
        f"CREATE VIEW crashes AS SELECT crash_date, borough, zip_code FROM read_parquet('{parquet_literal}')"
    )
    yearly = con.execute(
        """
        SELECT year(crash_date)::INTEGER AS yr, count(*)::BIGINT AS n,
               min(crash_date) AS first_date, max(crash_date) AS last_date
        FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr
        """
    ).fetchall()
    missing_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
    complete_years = [
        yr for yr, _, first_date, last_date in yearly
        if first_date.year == yr and first_date.month == 1 and first_date.day == 1
        and last_date.year == yr and last_date.month == 12 and last_date.day == 31
    ]
    partial_years = [
        (yr, n, first_date, last_date) for yr, n, first_date, last_date in yearly
        if yr not in complete_years
    ]
    facts_by_id = {}
    for option_id, column in ((1, "borough"), (2, "borough"), (3, "zip_code")):
        facts = []
        if complete_years:
            years_sql = ",".join(str(y) for y in complete_years)
            population = con.execute(
                f"SELECT count(*) FROM crashes WHERE year(crash_date) IN ({years_sql})"
            ).fetchone()[0]
            facts.append(("population_rows_complete_years", population))
            counts = con.execute(
                f"SELECT year(crash_date)::INTEGER, count(*)::BIGINT FROM crashes "
                f"WHERE year(crash_date) IN ({years_sql}) GROUP BY 1 ORDER BY 1"
            ).fetchall()
            facts.extend((f"rows_year_{yr}", n) for yr, n in counts)
            facts.append(("complete_years", ",".join(str(y) for y in complete_years)))
        else:
            facts.extend([("population_rows_complete_years", 0), ("complete_years", "none")])
        partial_summary = "; ".join(
            f"{yr}: {n} rows, {first_date} through {last_date}"
            for yr, n, first_date, last_date in partial_years
        ) or "none"
        facts.append(("partial_year_coverage", partial_summary))
        facts.append(("partial_year_rows_excluded", sum(n for _, n, _, _ in partial_years)))
        facts.append(("crash_date_missing_rows_excluded", missing_dates))

        if complete_years:
            years_sql = ",".join(str(y) for y in complete_years)
            q = f"""
                SELECT count(*) AS n,
                    count(*) FILTER (WHERE {column} IS NULL OR trim(CAST({column} AS VARCHAR)) = '') AS null_or_blank,
                    count(*) FILTER (WHERE lower(trim(CAST({column} AS VARCHAR))) IN
                        ('unknown','unspecified','not known','not provided','n/a','na','null')) AS unknown_words
                FROM crashes WHERE year(crash_date) IN ({years_sql})
            """
            n, null_blank, unknown_words = con.execute(q).fetchone()
            facts.append((f"{column}_missing_or_unknown_rows", null_blank + unknown_words))
            facts.append((f"{column}_null_or_blank_rows", null_blank))
            facts.append((f"{column}_unknown_word_rows", unknown_words))
            if column == "zip_code":
                invalid, defaults, other_invalid, default_00000, default_10000, default_99999 = con.execute(
                    f"""
                    SELECT
                      count(*) FILTER (WHERE zip_code IS NOT NULL AND trim(CAST(zip_code AS VARCHAR)) <> ''
                        AND NOT (
                          regexp_full_match(trim(CAST(zip_code AS VARCHAR)), '[0-9]{{5}}') AND
                          (try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 10001 AND 10292 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 10301 AND 10314 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 10451 AND 10475 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) IN (11004,11005) OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 11101 AND 11109 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 11201 AND 11256 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 11354 AND 11385 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 11411 AND 11436 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 11691 AND 11697))),
                      count(*) FILTER (WHERE trim(CAST(zip_code AS VARCHAR)) IN ('00000','10000','99999')),
                      count(*) FILTER (WHERE zip_code IS NOT NULL AND trim(CAST(zip_code AS VARCHAR)) <> ''
                        AND trim(CAST(zip_code AS VARCHAR)) NOT IN ('00000','10000','99999') AND NOT (
                          regexp_full_match(trim(CAST(zip_code AS VARCHAR)), '[0-9]{{5}}') AND
                          (try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 10001 AND 10292 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 10301 AND 10314 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 10451 AND 10475 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) IN (11004,11005) OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 11101 AND 11109 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 11201 AND 11256 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 11354 AND 11385 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 11411 AND 11436 OR
                           try_cast(trim(CAST(zip_code AS VARCHAR)) AS INTEGER) BETWEEN 11691 AND 11697))),
                      count(*) FILTER (WHERE trim(CAST(zip_code AS VARCHAR)) = '00000'),
                      count(*) FILTER (WHERE trim(CAST(zip_code AS VARCHAR)) = '10000'),
                      count(*) FILTER (WHERE trim(CAST(zip_code AS VARCHAR)) = '99999')
                    FROM crashes WHERE year(crash_date) IN ({years_sql})
                    """
                ).fetchone()
                facts.append(("zip_code_invalid_or_outside_nyc_ranges_rows", invalid))
                facts.append(("zip_code_default_or_suspect_00000_10000_99999_rows", defaults))
                facts.append(("zip_code_00000_rows", default_00000))
                facts.append(("zip_code_10000_rows", default_10000))
                facts.append(("zip_code_99999_rows", default_99999))
                facts.append(("zip_code_other_invalid_or_outside_range_rows", other_invalid))
                facts.append(("zip_code_missing_unknown_or_invalid_rows", null_blank + unknown_words + invalid))
            else:
                facts.append(("borough_default_unknown_bucket_rows", null_blank + unknown_words))
        facts_by_id[option_id] = facts

    for option_id, facts in facts_by_id.items():
        with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)
    con.close()


if __name__ == "__main__":
    main()
