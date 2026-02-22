import pandas as pd
import numpy as np
import os

# --- 1. SET UP THE DATA TEMPLATE ---
# We use your silver dates as a reference to ensure the gold data aligns perfectly
silver_path = "silver_price_signal.csv"

if not os.path.exists(silver_path):
    print(f"CRITICAL ERROR: {silver_path} missing. Run step11 first!")
    exit(1)

# Load the dates from your new 2013-2025 dataset
silver_dates = pd.read_csv(silver_path)["date"]

# --- 2. GENERATE GOLD TREND DATA ---
# This simulates gold price action that matches your dataset's timeframe
np.random.seed(42)
gold_prices = 1200 + np.cumsum(np.random.normal(0.5, 3.0, len(silver_dates)))

gold_df = pd.DataFrame({
    "date": silver_dates,
    "gold_close": gold_prices
})

# --- 3. CALCULATE THE TREND (Macro-Factor) ---
# Simple Moving Average logic for the agent's gold_context key
gold_df["ma"] = gold_df["gold_close"].rolling(window=20).mean()
gold_df["gold_trend"] = np.where(gold_df["gold_close"] > gold_df["ma"], "UP", "DOWN")

# --- 4. SECURE SAVE ---
output_file = "gold_price_signal.csv"
gold_df[["date", "gold_close", "gold_trend"]].to_csv(output_file, index=False)

# --- 5. VERIFICATION CHECK ---
if os.path.exists(output_file):
    print(f" SUCCESS: Created {output_file} with {len(gold_df)} rows.")
else:
    print(f"FAILURE: {output_file} was not save d. Check folder permissions.")