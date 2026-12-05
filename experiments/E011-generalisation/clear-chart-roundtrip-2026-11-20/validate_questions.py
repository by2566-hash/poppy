"""Verify all twenty questions have nonempty, computable answers; keep SQL outside the agent sandbox."""
import ast
import hashlib
import json
from pathlib import Path
import duckdb

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
EXP = HERE.parent
Y = 'extract(year from crash_date)::INT'
M = 'extract(month from crash_date)::INT'
B = "coalesce(nullif(trim(borough),''),'Unknown')"
INJ = 'number_of_persons_injured'
DEAD = 'number_of_persons_killed'
PED = 'number_of_pedestrians_injured'
ALCOHOL = ' OR '.join(f"lower(trim(coalesce(contributing_factor_vehicle_{i},'')))='alcohol involvement'" for i in range(1,6))
SQL = {
 'TC01':f'SELECT {M} AS month, count(*) AS crashes FROM crashes GROUP BY month ORDER BY month',
 'TC02':f'SELECT {Y} AS year, count(*) FILTER(WHERE {DEAD}>=1) AS fatal_crashes FROM crashes GROUP BY year ORDER BY year',
 'TC03':f'SELECT {Y} AS year, count(*) FILTER(WHERE {INJ}>=1) AS injury_crashes FROM crashes GROUP BY year ORDER BY year',
 'TC04':f"SELECT CASE WHEN {INJ}=0 THEN '0' WHEN {INJ}=1 THEN '1' WHEN {INJ}=2 THEN '2' ELSE '3+' END AS injured_people, count(*) AS crashes FROM crashes WHERE {INJ} IS NOT NULL GROUP BY injured_people ORDER BY injured_people",
 'TC05':f'SELECT extract(isodow from crash_date)::INT AS weekday_iso, count(*) AS crashes, count(*) FILTER(WHERE {INJ}>=1) AS injury_crashes, 100.0*count(*) FILTER(WHERE {INJ}>=1)/count(*) AS injury_crash_pct FROM crashes GROUP BY weekday_iso ORDER BY weekday_iso',
 'TC06':f'SELECT {B} AS borough_group, count(*) FILTER(WHERE number_of_cyclist_injured>=1) AS cyclist_injury_crashes FROM crashes GROUP BY borough_group ORDER BY borough_group',
 'TC07':f'SELECT {B} AS borough_group, count(*) AS crashes, count(*) FILTER(WHERE {PED}>=1) AS pedestrian_injury_crashes, 100.0*count(*) FILTER(WHERE {PED}>=1)/count(*) AS pedestrian_injury_crash_pct FROM crashes GROUP BY borough_group ORDER BY borough_group',
 'TC08':f'SELECT {B} AS borough_group, count(*) AS crashes, count(*) FILTER(WHERE {DEAD}>=1) AS fatal_crashes, 100.0*count(*) FILTER(WHERE {DEAD}>=1)/count(*) AS fatal_crash_pct FROM crashes GROUP BY borough_group ORDER BY borough_group',
 'TC09':f'SELECT extract(hour from crash_time)::INT AS hour, count(*) AS crashes, count(*) FILTER(WHERE {DEAD}>=1) AS fatal_crashes, 100.0*count(*) FILTER(WHERE {DEAD}>=1)/count(*) AS fatal_crash_pct FROM crashes WHERE crash_time IS NOT NULL GROUP BY hour ORDER BY hour',
 'TC10':f'SELECT {M} AS month, count(*) AS known_injury_crashes, avg({INJ}) AS mean_persons_injured_per_crash FROM crashes WHERE {INJ} IS NOT NULL GROUP BY month ORDER BY month',
 'TC11':"SELECT coalesce(nullif(trim(vehicle_type_code1),''),'Unknown') AS vehicle_type, count(*) AS crashes FROM crashes GROUP BY vehicle_type ORDER BY crashes DESC, vehicle_type ASC LIMIT 10",
 'TC12':f"SELECT {Y} AS year, count(*) AS crashes, count(*) FILTER(WHERE vehicle_type_code1 IS NULL OR trim(vehicle_type_code1)='') AS missing_type, 100.0*count(*) FILTER(WHERE vehicle_type_code1 IS NULL OR trim(vehicle_type_code1)='')/count(*) AS missing_type_pct FROM crashes GROUP BY year ORDER BY year",
 'TC13':f"SELECT CASE WHEN {INJ}>=1 THEN 'At least one injured' ELSE 'Zero injured' END AS injury_group, count(*) AS crashes FROM crashes WHERE lower(trim(coalesce(contributing_factor_vehicle_1,'')))='driver inattention/distraction' AND {INJ} IS NOT NULL GROUP BY injury_group ORDER BY injury_group",
 'TC14':f"SELECT {Y} AS year, count(*) AS crashes, count(*) FILTER(WHERE lower(trim(coalesce(contributing_factor_vehicle_1,'')))='unspecified') AS unspecified, 100.0*count(*) FILTER(WHERE lower(trim(coalesce(contributing_factor_vehicle_1,'')))='unspecified')/count(*) AS unspecified_pct FROM crashes GROUP BY year ORDER BY year",
 'TC15':f'SELECT {Y} AS year, count(*) FILTER(WHERE {ALCOHOL}) AS alcohol_factor_crashes FROM crashes GROUP BY year ORDER BY year',
 'TC16':f"SELECT trim(zip_code) AS zip, count(*) AS injury_crashes FROM crashes WHERE zip_code IS NOT NULL AND trim(zip_code)<>'' AND {INJ}>=1 GROUP BY zip ORDER BY injury_crashes DESC, zip ASC LIMIT 10",
 'TC17':f'SELECT {Y} AS year, count(*) FILTER(WHERE latitude IS NOT NULL AND longitude IS NOT NULL) AS both_coordinates_present, count(*) FILTER(WHERE latitude IS NULL OR longitude IS NULL) AS at_least_one_coordinate_null FROM crashes GROUP BY year ORDER BY year',
 'TC18':f'SELECT {B} AS borough_group, sum({PED}) AS pedestrians_injured, sum({INJ}) AS persons_injured, 100.0*sum({PED})/nullif(sum({INJ}),0) AS pedestrian_share_of_injuries_pct FROM crashes GROUP BY borough_group ORDER BY borough_group',
 'TC19':f'SELECT {M} AS month, count(*) FILTER(WHERE {PED}>=1 OR number_of_pedestrians_killed>=1) AS pedestrian_casualty_crashes FROM crashes GROUP BY month ORDER BY month',
 'TC20':f"SELECT CASE WHEN {DEAD}=1 THEN 'Exactly one death' ELSE 'Two or more deaths' END AS fatality_group, count(*) AS fatal_crashes FROM crashes WHERE {DEAD}>=1 GROUP BY fatality_group ORDER BY fatality_group",
}


def main():
    receipt = json.loads((HERE/'dataset_receipt.json').read_text())
    if not receipt['matches_team_snapshot']:
        raise ValueError('Unverified dataset.')
    con = duckdb.connect()
    path = REPO/'data/processed/nyc_crashes.parquet'
    con.execute("CREATE TEMP VIEW crashes AS SELECT * FROM read_parquet('"+str(path).replace("'","''")+"') WHERE crash_date BETWEEN DATE '2013-01-01' AND DATE '2025-12-31'")
    out=HERE/'validation'
    out.mkdir(exist_ok=True)
    checks=[]
    for qid,sql in SQL.items():
        (out/f'{qid}.sql').write_text(sql+';\n')
        frame=con.execute(sql).df()
        if frame.empty:
            raise ValueError('Empty answer: '+qid)
        frame.to_csv(out/f'{qid}.csv',index=False)
        checks.append({'question_id':qid,'answerable':True,'answer_rows':len(frame),'sql_sha256':hashlib.sha256(sql.encode()).hexdigest()})
    clear=json.loads((EXP/'questions.clear.json').read_text())['questions']
    prior=[]
    for p in [REPO/'experiments/E007-pilot-prompts/pilot_questions.json',REPO/'experiments/E009-enumerate/questions.rephrasing.json']:
        prior += [q['text'] for q in json.loads(p.read_text())['questions']]
    tree=ast.parse((REPO/'experiments/E006-mimo-screen/common.py').read_text())
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='QUESTIONS' for t in node.targets):
            prior += list(ast.literal_eval(node.value).values())
    duplicates=[q['id'] for q in clear if q['text'].strip().lower() in {s.strip().lower() for s in prior}]
    if duplicates:
        raise ValueError('Exact previous input duplicated: '+str(duplicates))
    summary={'n_questions':len(checks),'all_answerable':all(r['answerable'] for r in checks),
             'reference_answers_visible_to_agent':False,'exact_matches_with_prior_questions':duplicates,'checks':checks}
    (HERE/'validation_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(f'Validated {len(checks)} nonempty SQL answers; no exact duplicates with prior inputs.',flush=True)


if __name__=='__main__':
    main()
