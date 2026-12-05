"""Build the ignored local Parquet with the team's unchanged conversion SQL and verify its fingerprint."""
import hashlib
import json
import os
from pathlib import Path
import duckdb

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
raw = REPO/'data/raw/nyc_crashes_h9gi-nx95.csv'
part = raw.with_suffix('.csv.part')
if not raw.exists():
    if not part.is_file():
        raise FileNotFoundError('Download the public CSV completely before running this script.')
    part.rename(raw)
target = REPO/'data/processed/nyc_crashes.parquet'
con = duckdb.connect()
os.chdir(REPO)
if not target.exists():
    target.parent.mkdir(parents=True, exist_ok=True)
    con.execute((REPO/'experiments/E001-data-card/build_parquet.sql').read_text())
values = con.execute("SELECT count(*), sum(collision_id), min(crash_date)::VARCHAR, max(crash_date)::VARCHAR, sum(number_of_persons_killed), sum(number_of_persons_injured) FROM read_parquet(?)",[str(target)]).fetchone()
got = dict(zip(['rows','sum_collision_id','min_date','max_date','sum_killed','sum_injured'],values))
expected = json.loads((REPO/'scripts/env_expected.json').read_text())['data_fingerprint']
receipt = {'source_url':'https://data.cityofnewyork.us/api/views/h9gi-nx95/rows.csv?accessType=DOWNLOAD',
           'conversion_sql':'experiments/E001-data-card/build_parquet.sql',
           'fingerprint':got,'expected_fingerprint':expected,'matches_team_snapshot':got==expected,
           'parquet_bytes':target.stat().st_size}
(HERE/'dataset_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2),flush=True)
if got != expected:
    raise ValueError('Downloaded content differs from the pinned team snapshot. Do not run model experiments.')
