"""
query_generator.py
------------------
Uses the LLM to turn a natural language question into a SQLite SQL query.
The schema is injected into the prompt so the model knows what columns exist.
"""

import re
from llm import call_llm
from database import get_schema_info


def generate_sql(user_question: str) -> str:
    """
    Takes a plain English question and returns a SQL query string.
    The prompt is structured so the model outputs ONLY the SQL — no markdown,
    no explanation — just the raw query we can execute directly.
    """

    schema = get_schema_info()

    prompt = f"""
You are a SQL expert working with a SQLite database for an FMCG beverage company.

Here is the database schema:
{schema}

IMPORTANT RULES:
1. Generate ONLY the SQL query. No explanation, no markdown, no code blocks.
2. Use only the columns and table listed above. Do not invent columns.
3. Always use lowercase for string comparisons with LOWER(), e.g.: WHERE LOWER(region) = 'south'
4. The promotion_flag column uses integers: 1 = promotion active, 0 = no promotion.
5. For date comparisons use strftime or direct string comparison, e.g.: date >= '2024-01-01'
6. Aggregate with GROUP BY when comparing across regions or products.
7. If the question is ambiguous, return a general aggregate query across all data.

User question: {user_question}

SQL Query:
"""

    raw = call_llm(prompt)
    sql = clean_sql(raw)
    return sql


def clean_sql(raw_output: str) -> str:
    """
    Strip out markdown code fences if the model returns them anyway.
    Returns just the plain SQL string.
    """
    # Remove ```sql ... ``` or ``` ... ``` wrappers
    cleaned = re.sub(r"```(?:sql)?", "", raw_output, flags=re.IGNORECASE)
    cleaned = cleaned.replace("```", "").strip()
    return cleaned
