import yfinance as yf
import pandas as pd

# -------------------------
# Fetch USD Index (DXY)
# -------------------------
ticker = "DX-Y.NYB"
usd = yf.download(ticker, start="2010-01-01", progress=False)

# Keep required columns
usd = usd[["Close"]].reset_index()
usd.columns = ["date", "usd_close"]

# Ensure datetime
usd["date"] = pd.to_datetime(usd["date"])

# -------------------------
# Compute rolling baseline
# -------------------------
usd["usd_ma"] = usd["usd_close"].rolling(window=20, min_periods=5).mean()

# -------------------------
# Trend detection
# -------------------------
def detect_trend(row):
    if pd.isna(row["usd_ma"]):
        return "FLAT"
    if row["usd_close"] > row["usd_ma"]:
        return "STRENGTHENING"
    elif row["usd_close"] < row["usd_ma"]:
        return "WEAKENING"
    else:
        return "FLAT"

usd["usd_trend"] = usd.apply(detect_trend, axis=1)

# -------------------------
# Save output
# -------------------------
usd.to_csv("usd_index_signal.csv", index=False)

print("Saved usd_index_signal.csv")
print(usd.tail())
