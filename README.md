# CCF Root Cause Analysis Agent

Ask questions about back-office error tickets (CCFs) in plain English or Hinglish.
The agent writes the SQL, runs it safely, draws a chart and explains the result.

> Note: The dataset is synthetic (1500 generated tickets). No company data is used.

## How it works

1. User asks a question
2. Prompt = question + table schema + rules, sent to Gemini
3. Gemini writes a SQL query (with retry on 503/429 errors)
4. Safety: only SELECT is allowed, and the database is opened read-only
5. Result table + bar chart
6. Gemini writes a short business insight using only the numbers in the table

## Tech stack

Python, SQLite, pandas, Plotly, Streamlit, Google Gemini API

## Run locally

1. `pip install -r requirements.txt`
2. Create a `.env` file with `GEMINI_API_KEY=your_key`
3. `python generate_data.py`
4. `streamlit run app.py`

## Live demo

https://ccf-agent.streamlit.app