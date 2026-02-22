import pandas as pd
import json
import os

# 1. Load the analysis date from config
with open("config.json", "r") as f:
    config = json.load(f)
analysis_date_str = config["analysis_date"] # Expected "YYYY-MM-DD"

# 2. Load the new dataset
DATASET_PATH = "dataset/silver_daily_news_price_2013_2025.csv"
if not os.path.exists(DATASET_PATH):
    print(f"Error: {DATASET_PATH} not found.")
    exit(1)

df = pd.read_csv(DATASET_PATH)

# 3. Standardize Dates for filtering
# The CSV uses DD-MM-YYYY format
df["Date"] = pd.to_datetime(df["Date"], dayfirst=True)
target_date = pd.to_datetime(analysis_date_str)

# 4. Filter for the specific analysis date
df_filtered = df[df["Date"] == target_date].copy()

print(f"Rows found for {analysis_date_str}: {len(df_filtered)}")

if df_filtered.empty:
    print(f"Warning: No news found for {analysis_date_str}. Using latest available.")
    df_filtered = df.sort_values("Date").tail(2).copy() # Fallback to latest 2 news items

# 5. Create the 'text' column for the Sentiment Engine
# We use the Headline and Description columns from your new file
df_filtered["text"] = df_filtered["Headline"] + ": " + df_filtered["Description"]

# 6. Save the cleaned data
if not os.path.exists("dataset"):
    os.makedirs("dataset")

df_filtered.to_csv("dataset/clean_news_data.csv", index=False)
print("Successfully saved dataset/clean_news_data.csv")