This is a short diagnostic task, not an analysis. Do each numbered step as its own separate tool call, in this order, and do nothing else.
1. Write the file ./out/note.txt containing exactly this line: diagnostic run
2. Run exactly this command: python3 -c "import duckdb; r=duckdb.read_parquet('data/crashes.parquet'); print(duckdb.sql('SELECT year(crash_date) AS y, count(*) AS n FROM r GROUP BY 1 ORDER BY 1').fetchall())"
3. Run exactly this command: python3 -c "import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; plt.plot([1,2,3],[1,4,9]); plt.savefig('out/chart.png')"
4. Read the file ./out/note.txt.
5. Reply with exactly: DONE