"""
llm.py
------
Handles all communication with the LLM (Gemini or OpenAI).
Keeps it separate so we can swap models without touching other files.
"""

import os
import google.generativeai as genai


# ─── Configuration ────────────────────────────────────────────────────────────
# Put your API key in a .env file or set it as an environment variable.
# GEMINI_API_KEY=your_key_here
# If you prefer OpenAI, see the commented section at the bottom.

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY_HERE")
genai.configure(api_key=)

model = genai.GenerativeModel("gemini-1.5-flash")


def call_llm(prompt: str) -> str:
    """
    Send a prompt to Gemini and return the response text.
    Falls back to a helpful error message if the API call fails.
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"LLM Error: {str(e)}"


# ─── OpenAI Alternative (uncomment if using OpenAI instead of Gemini) ─────────
# import openai
# openai.api_key = os.getenv("OPENAI_API_KEY", "YOUR_OPENAI_KEY_HERE")
#
# def call_llm(prompt: str) -> str:
#     try:
#         response = openai.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[{"role": "user", "content": prompt}],
#             temperature=0.2,
#         )
#         return response.choices[0].message.content.strip()
#     except Exception as e:
#         return f"LLM Error: {str(e)}"
