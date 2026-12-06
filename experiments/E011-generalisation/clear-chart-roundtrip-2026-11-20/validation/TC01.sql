SELECT extract(month from crash_date)::INT AS month, count(*) AS crashes FROM crashes GROUP BY month ORDER BY month;
