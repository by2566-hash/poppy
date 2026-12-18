import duckdb

con = duckdb.connect()
query = """
SELECT year(CAST(crash_date AS DATE)) AS year, upper(trim(x)) AS type, count(*) AS code_slots
FROM read_parquet('data/crashes.parquet')
CROSS JOIN UNNEST([vehicle_type_code1, vehicle_type_code2, vehicle_type_code3,
                   vehicle_type_code4, vehicle_type_code5]) AS t(x)
WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
  AND upper(trim(x)) IN ('TAXI', 'PASSENGER VEHICLE', 'SEDAN',
                         'STATION WAGON/SPORT UTILITY VEHICLE', 'CONVERTIBLE')
GROUP BY 1, 2 ORDER BY 1, 2
"""
print(con.execute(query).df().to_string(index=False))
