SELECT extract(year from crash_date)::INT AS year, count(*) FILTER(WHERE number_of_persons_injured>=1) AS injury_crashes FROM crashes GROUP BY year ORDER BY year;
