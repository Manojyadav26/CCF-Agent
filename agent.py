import os
import time
import sqlite3
import pandas as pd
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODELS = ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.1-flash-lite"]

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


def call_gemini(prompt, rounds=2):
    last_error = None
    for round_no in range(1, rounds + 1):
        for model in MODELS:
            try:
                response = client.models.generate_content(
                    model=model, contents=prompt
                )
                return response.text
            except Exception as e:
                last_error = e
                print(f"[{model}] failed: {str(e)[:200]}")
        if round_no < rounds:
            print("All models failed. Retrying in 5 seconds...")
            time.sleep(5)
    raise last_error


def question_to_sql(question):
    prompt = f"""You are an expert SQLite analyst.
{SCHEMA}
Rules:
- Write exactly one SQLite SELECT query.
- Use only the table and columns above.
- If the question asks for most / top / least, return up to 5 rows and include the count column.
- If the question is not about this ticket data (for example a greeting like Hi), return exactly: NOT_A_DATA_QUESTION
- Return ONLY the SQL, no explanation, no markdown.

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

Write a 2-3 line business insight in simple English.
Use only the numbers shown in the table. Do not invent anything."""
    return call_gemini(prompt).strip()


if __name__ == "__main__":
    question = input("Ask a question: ")
    sql = question_to_sql(question)
    print("\nSQL written by the AI:\n", sql)
    if sql.strip() == "NOT_A_DATA_QUESTION":
        print("\nPlease ask a question about the CCF ticket data.")
    elif not is_safe(sql):
        print("\nSafety check failed: only SELECT queries are allowed.")
    else:
        df = run_sql(sql)
        print("\nResult:")
        print(df)
        if df.empty:
            print("\nNo data found.")
        else:
            print("\nInsight:")
            print(explain_result(question, df))