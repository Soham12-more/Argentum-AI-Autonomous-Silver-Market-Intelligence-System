import pandas as pd

# -------------------------
# Load and Merge Data
# -------------------------
price_df = pd.read_csv("silver_price_signal.csv")
price_df["date"] = pd.to_datetime(price_df["date"])

# Re-calculate volatility for performance filtering context
price_df["volatility"] = price_df["silver_close"].rolling(window=20).std()
price_df["vol_ma"] = price_df["volatility"].rolling(window=10).mean()

decisions = pd.read_csv("silver_agent_decision_history.csv")
decisions["date"] = pd.to_datetime(decisions["date"])

merged = pd.merge(price_df, decisions, on="date", how="left").sort_values("date")

# -------------------------
# Trade Simulation Logic
# -------------------------
trades = []
entry_price = None
entry_date = None

for _, row in merged.iterrows():
    # VOLATILITY FILTER: Ignore INVEST signal if volatility > 1.5x its average
    is_volatile = row["volatility"] > (row["vol_ma"] * 1.5) if pd.notna(row["vol_ma"]) else False
    
    # Logic: Only enter if signal is INVEST and market is not hyper-volatile
    if row["decision"] == "INVEST" and entry_price is None and not is_volatile:
        entry_price = row["silver_close"]
        entry_date = row["date"]

    # Logic: Exit on agent's EXIT signal
    elif row["decision"] == "EXIT" and entry_price is not None:
        exit_price = row["silver_close"]
        exit_date = row["date"]

        trades.append({
            "entry_date": entry_date,
            "exit_date": exit_date,
            "entry_price": entry_price,
            "exit_price": exit_price,
            "pnl": exit_price - entry_price,
            "return_pct": (exit_price - entry_price) / entry_price * 100
        })

        entry_price = None
        entry_date = None

# -------------------------
# Results Summary
# -------------------------
trades_df = pd.DataFrame(trades)

print("==== VOLATILITY-FILTERED PERFORMANCE ====")
if trades_df.empty:
    print("⚠️ No trades completed with the current volatility filter.")
else:
    print(f"Total Trades: {len(trades_df)}")
    print(f"Win Rate: {(trades_df['pnl'] > 0).mean() * 100:.2f}%")
    print(f"Total PnL: {trades_df['pnl'].sum():.4f}")
    print(f"Avg Return per Trade: {trades_df['return_pct'].mean():.2f}%")