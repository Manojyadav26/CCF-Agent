import sqlite3
import pandas as pd

conn = sqlite3.connect("ccf.db")

q1 = """
SELECT process, COUNT(*) AS total_ccf
FROM ccf_tickets
GROUP BY process
ORDER BY total_ccf DESC
"""
print("--- Process wise CCF ---")
print(pd.read_sql(q1, conn))

q2 = """
SELECT root_cause, COUNT(*) AS total_ccf
FROM ccf_tickets
GROUP BY root_cause
ORDER BY total_ccf DESC
"""
print("--- Root cause wise CCF ---")
print(pd.read_sql(q2, conn))

q3 = """
SELECT process, ROUND(AVG(resolution_hours), 1) AS avg_hours
FROM ccf_tickets
WHERE severity = 'High'
GROUP BY process
ORDER BY avg_hours DESC
"""
print("--- High severity: average resolution hours ---")
print(pd.read_sql(q3, conn))

q4 = """
SELECT process, COUNT(*) AS high_ccf
FROM ccf_tickets
WHERE severity = 'High'
GROUP BY process
ORDER BY high_ccf DESC
"""
print("--- High severity count by process ---")
print(pd.read_sql(q4, conn))

conn.close()