import pandas as pd

# Load lifecycle and price data
df = pd.read_csv("silver_lifecycle_signal.csv")
price_df = pd.read_csv("silver_price_signal.csv")
df["date"] = pd.to_datetime(df["date"])
price_df["date"] = pd.to_datetime(price_df["date"])

# Pre-calculate volatility for the entire history
price_df["volatility"] = price_df["silver_close"].rolling(window=20).std()
price_df["vol_ma"] = price_df["volatility"].rolling(window=10).mean()

# Merge for processing
full_df = pd.merge(df, price_df[['date', 'volatility', 'vol_ma']], on="date", how="left")

decisions = []
for _, row in full_df.iterrows():
    phase = row["lifecycle_phase"]
    momentum = "RISING" if row["volume"] > row["volume_ma"] else "FALLING"
    
    # Volatility Filter
    vol_high = row["volatility"] > (row["vol_ma"] * 1.5) if pd.notna(row["vol_ma"]) else False

    # New Logic: INVEST only if NOT high volatility
    if phase == "GROWTH" and not vol_high:
        decision = "INVEST"
    elif phase == "PEAK" and momentum == "RISING" and not vol_high:
        decision = "INVEST"
    elif phase == "DECLINE" or (phase == "PEAK" and momentum == "FALLING"):
        decision = "EXIT"
    else:
        decision = "HOLD"

    decisions.append({"date": row["date"], "decision": decision})

decision_df = pd.DataFrame(decisions)
decision_df.to_csv("silver_agent_decision_history.csv", index=False)
print("Updated history with Volatility Filter.")