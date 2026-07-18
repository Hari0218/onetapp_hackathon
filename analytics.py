"""
analytics.py
------------
Runs pre-defined analytical calculations on query results.
Also generates the business summary by sending data + question to the LLM.
"""

import pandas as pd
from llm import call_llm


def compute_promo_effectiveness(df: pd.DataFrame) -> dict:
    """
    Given a DataFrame with sales and promotion_flag columns,
    compute average sales during promotions vs without.
    Returns a dict with both averages and an effectiveness ratio.
    """
    if "promotion_flag" not in df.columns or "sales" not in df.columns:
        return {}

    promo_sales = df[df["promotion_flag"] == 1]["sales"].mean()
    non_promo_sales = df[df["promotion_flag"] == 0]["sales"].mean()

    if non_promo_sales and non_promo_sales > 0:
        ratio = round(promo_sales / non_promo_sales, 2)
    else:
        ratio = None

    return {
        "avg_sales_with_promo": round(promo_sales, 0) if not pd.isna(promo_sales) else 0,
        "avg_sales_without_promo": round(non_promo_sales, 0) if not pd.isna(non_promo_sales) else 0,
        "effectiveness_ratio": ratio,
    }


def compute_sales_growth(df: pd.DataFrame, period_col: str = "date") -> pd.DataFrame:
    """
    Compute week-on-week sales growth percentage.
    Assumes df has 'date' and 'sales' columns.
    Returns a DataFrame with an added 'growth_pct' column.
    """
    if "sales" not in df.columns:
        return df

    df = df.copy().sort_values(period_col)
    df["growth_pct"] = df["sales"].pct_change().mul(100).round(2)
    return df


def compute_inventory_reduction(df: pd.DataFrame) -> dict:
    """
    Simple calculation: what's the avg inventory drop in the result?
    Works when the query returns an inventory column.
    """
    if "inventory" not in df.columns:
        return {}

    max_inv = df["inventory"].max()
    min_inv = df["inventory"].min()

    if max_inv > 0:
        reduction_pct = round(((max_inv - min_inv) / max_inv) * 100, 2)
    else:
        reduction_pct = 0

    return {
        "max_inventory": int(max_inv),
        "min_inventory": int(min_inv),
        "reduction_pct": reduction_pct,
    }


def generate_business_summary(user_question: str, df: pd.DataFrame) -> str:
    """
    Send the question and query result data to the LLM and ask for
    a plain-English business summary with a recommendation.
    """
    if df.empty:
        return "The query returned no data. Try rephrasing your question or checking if the filters match available data."

    # Convert DataFrame to a compact string for the prompt
    # Limit to first 20 rows to avoid huge prompts
    data_preview = df.head(20).to_string(index=False)

    prompt = f"""
You are a business analytics assistant for an FMCG beverage company.

The user asked: "{user_question}"

Here is the data returned from the database:
{data_preview}

Write a short business summary (3-5 sentences) that:
1. Directly answers the user's question using the actual numbers from the data.
2. Highlights the most important insight (best/worst performer, trend, comparison).
3. Ends with one practical recommendation or next step for the business team.

Keep it simple. Use specific numbers. No buzzwords. Write like you're explaining to a non-technical manager.
"""
    return call_llm(prompt)
