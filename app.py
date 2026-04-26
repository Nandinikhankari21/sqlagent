import streamlit as st
import pandas as pd
import uuid

from main import build_graph


# -----------------------------
# CONFIG
# -----------------------------
st.set_page_config(page_title="Olist AI Explorer", layout="wide")
st.title("🛍️ Olist Ecommerce Explorer")
st.markdown("Ask questions about the ecommerce database using natural language.")


# -----------------------------
# INITIALIZE GRAPH ONCE
# -----------------------------
if "graph" not in st.session_state:
    st.session_state.graph = build_graph()


# -----------------------------
# SESSION ID (One per browser session)
# -----------------------------
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())


# -----------------------------
# UI HISTORY (for display only)
# -----------------------------
if "history" not in st.session_state:
    st.session_state.history = []


# -----------------------------
# USER INPUT
# -----------------------------
user_query = st.text_input("Ask a question:")

if st.button("Run Query") and user_query:

    with st.spinner("Thinking..."):

        # -----------------------------------
        # 1️⃣ Build Initial Graph State
        # -----------------------------------
        initial_state = {
            "user_query": user_query,
            "generated_sql": None,
            "query_result": None,
            "execution_error": None,
            "session_id": st.session_state.session_id,
        }

        # -----------------------------------
        # 3️⃣ Invoke LangGraph
        # -----------------------------------
        result = st.session_state.graph.invoke(initial_state)


        # -----------------------------------
        # 5️⃣ Store UI History
        # -----------------------------------
        st.session_state.history.append({
            "question": user_query,
            "generated_sql": result["generated_sql"],
            "results": result["query_result"],
            "error": result["execution_error"],
        })


# -----------------------------
# DISPLAY HISTORY
# -----------------------------
for item in reversed(st.session_state.history):

    st.markdown("---")

    st.subheader("🧠 Question")
    st.write(item["question"])

    st.subheader("📝 Generated SQL")
    st.code(item["generated_sql"], language="sql")

    if item["error"]:
        st.subheader("❌ Error")
        st.error(item["error"])
    else:
        st.subheader("📊 Results")

        if item["results"] and len(item["results"]) > 0:
            df = pd.DataFrame(item["results"])
            df.columns = [col.replace("_", " ").title() for col in df.columns]
            st.dataframe(df, use_container_width=True)
            st.caption(f"{len(df)} row(s) returned.")
        else:
            st.warning("No results found.")