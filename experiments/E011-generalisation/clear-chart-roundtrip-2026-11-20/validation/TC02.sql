SELECT extract(year from crash_date)::INT AS year, count(*) FILTER(WHERE number_of_persons_killed>=1) AS fatal_crashes FROM crashes GROUP BY year ORDER BY year;
