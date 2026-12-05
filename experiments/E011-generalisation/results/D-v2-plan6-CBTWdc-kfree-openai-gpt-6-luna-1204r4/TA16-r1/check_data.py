import duckdb
import pandas as pd

FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
PARQUET = "data/crashes.parquet"

con = duckdb.connect()
df = con.execute(f"SELECT crash_date, {', '.join(FACTORS)} FROM read_parquet('{PARQUET}')").df()
df["year"] = pd.to_datetime(df["crash_date"], errors="coerce").dt.year
facts = []

def record(fact, value):
    facts.append({"fact": fact, "value": str(value)})

record("rows with missing or invalid crash_date (outside annual populations)", int(df["year"].isna().sum()))
for year, rows in df.dropna(subset=["year"]).groupby("year", sort=True):
    year = int(year)
    record(f"population rows in {year}", len(rows))
    dates = pd.to_datetime(rows["crash_date"], errors="coerce").dropna()
    record(f"date coverage in {year}", f"{dates.min().date()} through {dates.max().date()}")
    for col in FACTORS:
        s = rows[col].astype("string")
        normalized = s.str.strip().str.upper()
        numeric_bad = s.str.strip().str.fullmatch(r"\d+", na=False)
        missing = s.isna() | normalized.isin(["", "UNKNOWN", "UNIDENTIFIED", "UNSPECIFIED", "NOT REPORTED", "NOT KNOWN", "N/A", "NA", "NULL", "NONE"]) | numeric_bad
        record(f"{col}: rows missing/unknown/invalid in {year}", int(missing.sum()))
        record(f"{col}: missing/unknown/invalid share in {year}", f"{missing.mean():.6f}")
        record(f"{col}: exact Alcohol Involvement rows in {year}", int((s == "Alcohol Involvement").sum()))
        unknown_values = s[normalized.isin(["UNKNOWN", "UNIDENTIFIED", "UNSPECIFIED", "NOT REPORTED", "NOT KNOWN", "N/A", "NA", "NULL", "NONE"])].value_counts(dropna=False)
        record(f"{col}: unknown/default value rows in {year}", "; ".join(f"{k}={int(v)}" for k, v in unknown_values.items()) or "none")
        numeric_categories = s[s.str.strip().str.fullmatch(r"\d+", na=False)].value_counts()
        record(f"{col}: unexpected numeric-coded values in {year}", "; ".join(f"{k}={int(v)}" for k, v in numeric_categories.items()) or "none")
        record(f"{col}: typo-like Illnes value in {year}", int((s.str.strip() == "Illnes").sum()))

for col in FACTORS:
    s = df[col].astype("string")
    normalized = s.str.strip().str.upper()
    numeric_bad = s.str.strip().str.fullmatch(r"\d+", na=False)
    missing = s.isna() | normalized.isin(["", "UNKNOWN", "UNIDENTIFIED", "UNSPECIFIED", "NOT REPORTED", "NOT KNOWN", "N/A", "NA", "NULL", "NONE"]) | numeric_bad
    record(f"{col}: all annual-population rows missing/unknown/invalid", int((missing & df["year"].notna()).sum()))
    # List every observed category with its count to reveal default or unexpected piles.
    counts = s[df["year"].notna()].value_counts(dropna=False)
    record(f"{col}: observed values and row counts", "; ".join(f"{('<NULL>' if pd.isna(k) else repr(str(k)))}={int(v)}" for k, v in counts.items()))

valid = pd.to_datetime(df.loc[df["year"].notna(), "crash_date"], errors="coerce")
if not valid.empty:
    min_date, max_date = valid.min(), valid.max()
    record("overall date coverage", f"{min_date.date()} through {max_date.date()}")
    for year, rows in df.dropna(subset=["year"]).groupby("year", sort=True):
        year = int(year)
        dates = pd.to_datetime(rows["crash_date"], errors="coerce").dropna()
        partial = dates.min().date() > pd.Timestamp(year=year, month=1, day=1).date() or dates.max().date() < pd.Timestamp(year=year, month=12, day=31).date()
        record(f"{year}: partial calendar year", "yes" if partial else "no")

pd.DataFrame(facts).to_csv("out/check_1.csv", index=False)
pd.DataFrame(facts).to_csv("out/check_2.csv", index=False)
