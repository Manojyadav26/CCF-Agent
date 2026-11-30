import random
import sqlite3
import pandas as pd
from datetime import date, timedelta

random.seed(42)

processes = ["Payments", "KYC", "Onboarding", "Claims", "Refunds"]
error_types = {
    "Payments": ["Timeout", "Duplicate Entry", "Wrong Amount"],
    "KYC": ["Document Mismatch", "Missing Field", "Timeout"],
    "Onboarding": ["Missing Field", "Duplicate Entry", "System Down"],
    "Claims": ["Wrong Amount", "Document Mismatch", "Approval Delay"],
    "Refunds": ["Approval Delay", "Wrong Amount", "Timeout"],
}
root_causes = ["Manual Entry Error", "System Bug", "Process Gap",
               "Training Gap", "Data Quality Issue"]
cities = ["Delhi", "Gurugram", "Noida"]

rows = []
start = date(2026, 1, 1)
for i in range(1, 1501):
    process = random.choice(processes)
    raised = start + timedelta(days=random.randint(0, 300))
    rows.append({
        "ccf_id": f"CCF{i:05d}",
        "raised_date": raised.isoformat(),
        "process": process,
        "error_type": random.choice(error_types[process]),
        "root_cause": random.choices(root_causes, weights=[35, 20, 20, 15, 10])[0],
        "severity": random.choices(["Low", "Medium", "High"], weights=[40, 40, 20])[0],
        "city": random.choice(cities),
        "resolution_hours": random.randint(2, 96),
        "status": random.choices(["Closed", "Open"], weights=[85, 15])[0],
    })

df = pd.DataFrame(rows)
conn = sqlite3.connect("ccf.db")
df.to_sql("ccf_tickets", conn, if_exists="replace", index=False)
conn.close()
print("Done! Rows:", len(df))