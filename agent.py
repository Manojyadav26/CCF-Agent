import time
import os
import sqlite3
import pandas as pd
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SCHEMA = """
Table: ccf_tickets (SQLite)
Columns:
- ccf_id (text)
- raised_date (text, format YYYY-MM-DD)
- process (text: Payments, KYC, Onboarding, Claims, Refunds)
- error_type (text: Timeout, Duplicate Entry, Wrong Amount, Document Mismatch, Missing Field, System Down, Approval Delay)
- root_cause (text: Manual Entry Error, System Bug, Process Gap, Training Gap, Data Quality Issue)
- severity (text: Low, Medium, High)
- city (text: Delhi, Gurugram, Noida)
- resolution_hours (integer)
- status (text: Closed, Open)
"""


def call_gemini(prompt, tries=4):
    for attempt in range(1, tries + 1):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash", contents=prompt
            )
            return response.text
        except Exception as e:
            msg = str(e)
            retryable = "503" in msg or "429" in msg or "UNAVAILABLE" in msg
            if not retryable or attempt == tries:
                raise
            wait = 5 * attempt
            print(f"AI abhi busy hai. {wait} second baad dobara koshish...")
            time.sleep(wait)


def question_to_sql(question):
    prompt = f"""You are an expert SQLite analyst.
{SCHEMA}
Rules:
- Write exactly one SQLite SELECT query.
- Use only the table and columns above.
- If the question asks for most / top / least, return up to 5 rows and include the count column.
- Return ONLY the SQL, no explanation, no markdown.
- If the question is not about this ticket data (for example a greeting like Hi), return exactly: NOT_A_DATA_QUESTION

Question: {question}"""
    sql = call_gemini(prompt).strip()
    sql = sql.replace("```sql", "").replace("```", "").strip()
    return sql


def is_safe(sql):
    s = sql.lower().strip().rstrip(";")
    banned = ["insert", "update", "delete", "drop", "alter",
              "create", "attach", "pragma", ";"]
    return s.startswith("select") and not any(w in s for w in banned)


def run_sql(sql):
    conn = sqlite3.connect("file:ccf.db?mode=ro", uri=True)
    df = pd.read_sql(sql, conn)
    conn.close()
    return df
def explain_result(question, df):
    table_text = df.head(20).to_string(index=False)
    prompt = f"""You are a senior operations analyst.
Question: {question}
Result table:
{table_text}

Write a 2-3 line business insight in simple Hinglish.
Use only the numbers shown in the table. Do not invent anything."""
    return call_gemini(prompt).strip()

if __name__ == "__main__":
    question = input("Sawaal poochho: ")
    sql = question_to_sql(question)
    print("\nAI ne yeh SQL likhi:\n", sql)
    if not is_safe(sql):
        print("\nSafety check fail: sirf SELECT allowed hai.")
    else:
        df = run_sql(sql)
        print("\nResult:")
        print(df)
        if df.empty:
            print("\nKoi data nahi mila.")
        else:
            print("\nInsight:")
            print(explain_result(question, df))