import pandas as pd
import os

# 1. Load the new master dataset
DATASET_PATH = "dataset/silver_daily_news_price_2013_2025.csv"
df = pd.read_csv(DATASET_PATH)

# 2. Standardize Dates and Clean Fluctuations
df["Date"] = pd.to_datetime(df["Date"], dayfirst=True)
df["pct_change"] = df["Price_Fluctuation"].str.replace('%', '').astype(float) / 100

# 3. Create a Price Index (Starting at $100)
# We group by date first to handle multiple news items on the same day
daily_price = df.groupby("Date")["pct_change"].mean().reset_index()
daily_price = daily_price.sort_values("Date")
daily_price["silver_close"] = 100 * (1 + daily_price["pct_change"]).cumprod()

# 4. Save as silver_price_signal.csv for the Graph Engine
daily_price.rename(columns={"Date": "date"}, inplace=True)
daily_price[["date", "silver_close"]].to_csv("silver_price_signal.csv", index=False)

print("Market Price Index generated from fluctuations.")