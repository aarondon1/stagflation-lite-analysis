# master_data_pull.py
# Purpose: Pull every FRED series needed for the stagflation-lite
# presentation and save to CSV. Run this once before building any charts.
# All charts will read from these CSVs — not from the API directly.

import os
import pandas as pd
from fredapi import Fred
from dotenv import load_dotenv

# ── Load API key from .env ──────────────────────────────────────────────────
load_dotenv()
fred = Fred(api_key=os.getenv("FRED_API_KEY"))

# ── Date range ──────────────────────────────────────────────────────────────
# Starting 2018 gives you pre-COVID baseline, COVID shock, recovery, and now
START = "2018-01-01"

# ── Output folder ───────────────────────────────────────────────────────────
os.makedirs("data", exist_ok=True)

# ── Series dictionary ───────────────────────────────────────────────────────
# Format: "FRED_SERIES_ID": "your_descriptive_filename"
# Grouped by which chart they feed into

series = {

    # --- CHART 1: CPI Component Decomposition ---
    # All seasonally adjusted (CUSR prefix) for cleaner chart
    "CPIAUCSL":         "cpi_headline",           # Headline CPI all items SA
    "CUSR0000SAH1":     "cpi_shelter",             # Shelter SA
    "CUSR0000SASL2RS":  "cpi_services_ex_shelter", # Services less rent of shelter SA
    "CUSR0000SACL1E":   "cpi_core_goods",          # Core goods (commodities less food & energy) SA
    "CUSR0000SA0E":     "cpi_energy",              # Energy SA
    "CUSR0000SAF1":     "cpi_food",                # Food SA
    "CPILFESL":         "cpi_core",                # Core CPI (less food & energy) SA — reference line

    # --- CHART 2: Consumer Stress Dashboard ---
    "A191RL1Q225SBEA":  "gdp_real_growth",         # Real GDP growth rate quarterly
    "PSAVERT":          "personal_savings_rate",   # Personal savings rate
    "DRCCLACBS":        "credit_card_delinquency", # Credit card delinquency rate
    "UMCSENT":          "michigan_sentiment",      # U of Michigan consumer sentiment

    # --- CHART 3: Regime Map Scatter ---
    # GDP already pulled above (A191RL1Q225SBEA)
    "PCEPILFE":         "pce_core",                # Core PCE inflation (Fed's preferred measure)

    # --- CHART 4: Breakeven Inflation ---
    "T5YIE":            "breakeven_5yr",           # 5-year breakeven inflation rate
    "T10YIE":           "breakeven_10yr",          # 10-year breakeven inflation rate

    # --- BONUS: Fed policy context ---
    "FEDFUNDS":         "fed_funds_rate",           # Effective federal funds rate
    "T10Y2Y":           "yield_curve_2s10s",        # 10yr minus 2yr spread

}

# ── Pull and save each series ────────────────────────────────────────────────
print("Starting data pull from FRED...\n")

failed = []

for series_id, filename in series.items():
    try:
        data = fred.get_series(series_id, observation_start=START)
        df = data.to_frame(name="value")
        df.index.name = "date"
        filepath = f"data/{filename}.csv"
        df.to_csv(filepath)
        print(f"  ✓  {series_id:<25} → {filepath}")
    except Exception as e:
        print(f"  ✗  {series_id:<25} → FAILED: {e}")
        failed.append(series_id)

# ── Summary ──────────────────────────────────────────────────────────────────
print(f"\nDone. {len(series) - len(failed)}/{len(series)} series pulled successfully.")

if failed:
    print(f"\nFailed series — check IDs manually on fred.stlouisfed.org:")
    for s in failed:
        print(f"  - {s}")
else:
    print("All series saved to /data folder. Ready to build charts.")