import pandas as pd
import streamlit as st
import plotly.express as px
from agent import question_to_sql, is_safe, run_sql, explain_result

st.set_page_config(page_title="CCF Root Cause Agent", page_icon="🔎")
st.title("🔎 CCF Root Cause Analysis Agent")
st.caption(
    "Ask questions about back-office error tickets (CCFs) in plain English. "
    "The dataset is synthetic."
)

with st.expander("Example questions"):
    st.markdown(
        "- Which process has the most High severity CCFs?\n"
        "- Which root cause is most common for High severity tickets?\n"
        "- How many open tickets are there in each city?\n"
        "- What is the average resolution time by process?"
    )

if "history" not in st.session_state:
    st.session_state.history = []


def get_answer(question):
    turn = {"question": question}
    try:
        sql = question_to_sql(question)
        turn["sql"] = sql
        if sql.strip() == "NOT_A_DATA_QUESTION":
            turn["not_data"] = True
        elif not is_safe(sql):
            turn["blocked"] = True
        else:
            df = run_sql(sql)
            turn["df"] = df
            if not df.empty:
                turn["insight"] = explain_result(question, df)
    except Exception as e:
        turn["error"] = f"Something went wrong: {e}"
    return turn


def show_answer(turn, idx):
    if "error" in turn:
        st.error(turn["error"])
        return
    if turn.get("not_data"):
        st.info(
            "I answer questions about the CCF ticket data. "
            "Try: Which process has the most High severity CCFs?"
        )
        return
    st.markdown("**1. SQL written by the AI**")
    st.code(turn["sql"], language="sql")
    if turn.get("blocked"):
        st.error("Safety check failed: only SELECT queries are allowed.")
        return
    df = turn["df"]
    st.markdown("**2. Result**")
    st.dataframe(df)
    if df.empty:
        st.warning("No data found.")
        return
    if df.shape[1] == 2 and pd.api.types.is_numeric_dtype(df.iloc[:, 1]):
        fig = px.bar(df, x=df.columns[0], y=df.columns[1])
        st.plotly_chart(fig, key=f"chart_{idx}")
    st.markdown("**3. Insight**")
    st.info(turn["insight"])


for i, turn in enumerate(st.session_state.history):
    with st.chat_message("user"):
        st.write(turn["question"])
    with st.chat_message("assistant"):
        show_answer(turn, i)

question = st.chat_input("Ask a question, e.g. Which process has the most High severity CCFs?")

if question:
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        with st.spinner("Analyzing your question..."):
            turn = get_answer(question)
        st.session_state.history.append(turn)
        show_answer(turn, len(st.session_state.history) - 1)