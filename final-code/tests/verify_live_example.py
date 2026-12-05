"""Verify the saved live smoke example, including independent annual death totals."""
import csv
import hashlib
import json
from pathlib import Path
import sys

import duckdb

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parent
sys.path.insert(0, str(HERE))
from artifacts import validate_options


def main():
    saved = HERE / 'live_validation.json'
    if saved.exists():
        folder = HERE / 'outputs' / json.loads(saved.read_text())['run_id']
    else:
        folder = Path(json.loads((HERE / 'outputs/latest.json').read_text())['folder'])
    meta = json.loads((folder / 'run.json').read_text())
    assert meta['status'] == 'complete'
    assert meta['question'] == 'How many pedestrians were killed in NYC each year from 2013 to 2025?'
    options = validate_options(folder / 'all-options')
    chosen = meta['selection']
    best = max(o['probability'] for o in options)
    assert chosen['maximum_probability'] == best
    chart = folder / f'all-options/option_{chosen["best_png_option_id"]}.png'
    assert (folder / 'best.png').read_bytes() == chart.read_bytes()
    # Specific verification for this example; not a general-purpose answer grader.
    sql = """SELECT year(crash_date) AS year,
    sum(number_of_pedestrians_killed) AS pedestrians_killed
FROM read_parquet(?)
WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
GROUP BY year ORDER BY year"""
    (folder / 'smoke_reference.sql').write_text(sql + '\n')
    with duckdb.connect() as con:
        reference = con.execute(sql, [str(REPO / 'data/processed/nyc_crashes.parquet')]).fetchall()
    with (folder / 'smoke_reference.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['year', 'pedestrians_killed'])
        writer.writerows(reference)
    with (folder / 'best_values.csv').open() as f:
        got = [(int(r['year']), int(r['pedestrians_killed'])) for r in csv.DictReader(f)]
    assert got == reference
    credential_file = Path.home() / '.config/poppy/credentials.env'
    key = next(line.split('=', 1)[1].strip().strip('"').strip("'")
               for line in credential_file.read_text().splitlines()
               if line.startswith('OPENAI_API_KEY='))
    scanned = 0
    for path in HERE.rglob('*'):
        if path.is_file() and not path.is_symlink():
            assert key.encode() not in path.read_bytes(), 'Credential found in final-code files.'
            scanned += 1
    assert not (REPO / '.env').exists()
    summary = {'run_id': meta['run_id'], 'question': meta['question'], 'status': meta['status'],
               'model': meta['model'], 'steps': meta['steps'], 'seconds': meta['seconds'],
               'n_options': len(options), 'highest_probability': best,
               'best_png_sha256': hashlib.sha256(chart.read_bytes()).hexdigest(),
               'annual_values_match_independent_sql': True, 'n_years_verified': len(reference),
               'credential_matches_in_final_code_files': 0, 'n_files_scanned': scanned,
               'repository_env_absent': True}
    (HERE / 'live_validation.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
