import pandas as pd

# Load daily signal
df = pd.read_csv("silver_daily_signal.csv")
df["date"] = pd.to_datetime(df["date"])

# Sort by date
df = df.sort_values("date").reset_index(drop=True)

# Rolling baseline
df["volume_ma"] = df["volume"].rolling(window=7, min_periods=3).mean()



def detect_phase(row):
    if pd.isna(row["volume_ma"]):
        return "STABLE"

    if row["volume"] > row["volume_ma"] * 1.15:
        return "GROWTH"
    elif row["volume"] < row["volume_ma"] * 0.85:
        return "DECLINE"
    elif row["volume"] > row["volume_ma"]:
        return "PEAK"
    else:
        return "STABLE"

df["lifecycle_phase"] = df.apply(detect_phase, axis=1)

print(df[["date", "volume", "volume_ma", "lifecycle_phase"]].head(10))
def detect_lifecycle(df, window=14):
    # Dynamic window allows for Short (7), Medium (14), or Long (30) analysis
    df['volume_ma'] = df['volume'].rolling(window=window).mean()
    df['sentiment_ma'] = df['avg_sentiment'].rolling(window=window).mean()
    
    # Logic to determine phase based on the selected timeframe
    # ... (existing phase logic) ...
    return df

# Example implementation for Short-term vs Long-term
df_daily = detect_lifecycle(pd.read_csv("sentiment_data.csv"), window=7)
df_monthly = detect_lifecycle(pd.read_csv("sentiment_data.csv"), window=30)

def detect_lifecycle_multi(df):
    # Short-term (7 days), Medium-term (14 days), Long-term (30 days)
    for period, window in [("short", 7), ("medium", 14), ("long", 30)]:
        df[f'volume_ma_{period}'] = df['volume'].rolling(window=window).mean()
        # Logic to determine phase based on specific window
    
    return df

df.to_csv("silver_lifecycle_signal.csv", index=False)
df = detect_lifecycle_multi(df)
print("Saved silver_lifecycle_signal.csv")
