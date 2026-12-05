SELECT coalesce(nullif(trim(vehicle_type_code1),''),'Unknown') AS vehicle_type, count(*) AS crashes FROM crashes GROUP BY vehicle_type ORDER BY crashes DESC, vehicle_type ASC LIMIT 10;
