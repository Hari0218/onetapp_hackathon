# OneTapp AI Promotion Analytics Assistant

So I built this as part of the OneTapp Consulting AI Engineer take-home assessment. The basic idea is simple — instead of writing SQL to dig through sales data, you just ask a question in plain English and the assistant figures out the rest.

**Built by:** S Sai Sree Hari Surapaneni (REVA University)

---

## What's the point of this?

FMCG companies run tons of promotions, but figuring out whether they actually worked usually involves a data analyst running queries. This tool skips that step — you type something like *"Did promotions help sales in the South region?"* and it:

1. Turns your question into a SQL query using Gemini
2. Runs that SQL on a local SQLite database
3. Pulls up the results + some key metrics
4. Writes you a plain-English summary of what the numbers mean

It's not magic, but it gets the job done for a prototype.

---

## Project Layout

```
onetapp/
│
├── app.py               # Streamlit UI — this is what you actually run
├── database.py          # Loads the CSV into SQLite and handles queries
├── llm.py               # Thin wrapper around the Gemini API
├── query_generator.py   # Converts natural language → SQL
├── analytics.py         # Computes promo metrics + generates business summaries
├── requirements.txt
├── data/
│   └── sales.csv        # 100 rows of synthetic FMCG beverage data
└── README.md
```

---

## Getting It Running

### Step 1 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 2 — Add your Gemini API key

You'll need a free key from [Google AI Studio](https://aistudio.google.com). Once you have it:

**Using an environment variable (the cleaner way):**
```powershell
$env:GEMINI_API_KEY = "your_key_here"
```

**Or just hardcode it in `llm.py` if you're lazy:**
```python
GEMINI_API_KEY = "your_key_here"
```

### Step 3 — Run it

```bash
streamlit run app.py
```

App opens at `http://localhost:8501`. The database sets itself up on first run, no extra steps needed.

---

## Things You Can Ask

Here are some questions I tested it with:

| Question | What it's checking |
|---|---|
| Did promotions improve sales in the South region? | Promo effectiveness by region |
| Which product had the highest average sales? | Product-level comparison |
| Compare sales with and without promotions for Mango Drink | Campaign impact for one SKU |
| What's the average sales per region? | Regional breakdown |
| Which region had the lowest inventory? | Stock/supply insights |
| Show the sales trend for Energy Drink | Week-over-week trend |
| Which category did best during promotions? | Category + promo performance |

---

## About the Data

The `data/sales.csv` file has 100 rows of made-up but realistic FMCG data:

| Column | What it is |
|---|---|
| date | Week starting date (YYYY-MM-DD) |
| region | North, South, East, or West |
| product | Mango Drink, Energy Drink, Sparkling Water, Fruit Juice, Cola Classic |
| category | Juice, Energy, Water, or Carbonated |
| sales | Units sold that week |
| inventory | End-of-period stock level |
| promotion_flag | 1 means a promo was running, 0 means it wasn't |

---

## Honest Limitations

A few things worth knowing before you use this:

- The LLM doesn't always get the SQL right, especially for tricky multi-condition questions. The app shows you the generated SQL so you can spot obvious mistakes.
- Everything lives in one flat table — it works for a demo, but a real system would have a proper schema.
- There's no memory between questions. Every query is standalone.
- SQLite is fine here, but in production you'd want something like Postgres or BigQuery.

---

## Tech Used

- **Python 3.10+**
- **Streamlit** — for the UI
- **Pandas** — data wrangling and metric calculations
- **SQLite** — built-in, no setup required
- **Google Gemini API** — for query generation and summaries

---

*Built as a take-home assessment. It's a prototype, not a production system.*
