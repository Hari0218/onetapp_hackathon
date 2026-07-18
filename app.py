"""
app.py
------
Streamlit UI for the AI Promotion Analytics Assistant.
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd

from database import init_db, run_query
from query_generator import generate_sql
from analytics import (
    compute_promo_effectiveness,
    compute_inventory_reduction,
    generate_business_summary,
)

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Promotion Analytics Assistant",
    page_icon="📊",
    layout="wide",
)

# ─── Initialize DB on first load ──────────────────────────────────────────────
@st.cache_resource
def setup_database():
    init_db()

setup_database()

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("📊 Analytics Assistant")
    st.markdown("**Powered by Gemini + SQLite**")
    st.divider()
    st.markdown("### Try these questions:")
    example_questions = [
        "Did promotions improve sales in South region?",
        "Which product had the highest sales overall?",
        "Compare sales with and without promotions for Mango Drink",
        "What is the average sales per region?",
        "Which region had the lowest inventory?",
        "Show weekly sales trend for Energy Drink",
        "Which category performed best during promotions?",
    ]
    for q in example_questions:
        if st.button(q, key=q, use_container_width=True):
            st.session_state["prefill_question"] = q

    st.divider()
    st.caption("FMCG Beverage Analytics | OneTapp Assessment")

# ─── Main Page ────────────────────────────────────────────────────────────────
st.title("🧃 AI Promotion Analytics Assistant")
st.markdown(
    "Ask any question about sales, promotions, inventory, or regional performance. "
    "The assistant will generate a SQL query, run it, and give you a business summary."
)
st.divider()

# Pre-fill from sidebar button click
default_question = st.session_state.get("prefill_question", "")

user_question = st.text_input(
    "Ask your question",
    value=default_question,
    placeholder="e.g. Did promotions improve sales in the South region?",
)

generate_button = st.button("🔍 Generate Insights", type="primary", use_container_width=False)

# ─── Main Logic ───────────────────────────────────────────────────────────────
if generate_button and user_question.strip():

    with st.spinner("Generating SQL query..."):
        sql = generate_sql(user_question)

    # Show the generated SQL
    st.subheader("📝 SQL Generated")
    st.code(sql, language="sql")

    # Execute the query
    st.subheader("📋 Query Results")
    try:
        result_df = run_query(sql)

        if result_df.empty:
            st.warning("Query returned no results. Try rephrasing your question.")
        else:
            st.dataframe(result_df, use_container_width=True)

            # ── Extra Analytics Cards ────────────────────────────────────────
            cols = result_df.columns.tolist()

            # Show promo effectiveness if relevant columns exist
            if "promotion_flag" in cols and "sales" in cols:
                promo_stats = compute_promo_effectiveness(result_df)
                if promo_stats:
                    st.subheader("📈 Promotion Effectiveness")
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Avg Sales (With Promo)", f"{int(promo_stats['avg_sales_with_promo']):,}")
                    c2.metric("Avg Sales (No Promo)", f"{int(promo_stats['avg_sales_without_promo']):,}")
                    ratio = promo_stats.get("effectiveness_ratio")
                    if ratio:
                        delta_pct = round((ratio - 1) * 100, 1)
                        c3.metric("Effectiveness Ratio", f"{ratio}x", delta=f"{delta_pct}%")

            # Show inventory reduction if inventory column is present
            if "inventory" in cols:
                inv_stats = compute_inventory_reduction(result_df)
                if inv_stats:
                    st.subheader("📦 Inventory Snapshot")
                    ic1, ic2, ic3 = st.columns(3)
                    ic1.metric("Max Inventory", f"{inv_stats['max_inventory']:,}")
                    ic2.metric("Min Inventory", f"{inv_stats['min_inventory']:,}")
                    ic3.metric("Reduction", f"{inv_stats['reduction_pct']}%")

            # Business Summary
            st.subheader("💡 Business Summary")
            with st.spinner("Generating business insight..."):
                summary = generate_business_summary(user_question, result_df)
            st.success(summary)

    except Exception as e:
        st.error(f"Query execution failed: {str(e)}")
        st.info(
            "This usually means the generated SQL has an error. "
            "Try rephrasing the question or check if the column names match."
        )

elif generate_button and not user_question.strip():
    st.warning("Please enter a question before clicking Generate Insights.")

# ─── Footer ───────────────────────────────────────────────────────────────────
st.divider()
st.caption("Built for OneTapp Consulting AI Engineer Assessment | S Sai Sree Hari Surapaneni | REVA University")
