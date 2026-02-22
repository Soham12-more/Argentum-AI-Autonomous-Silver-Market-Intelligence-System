import pandas as pd
import json
import numpy as np

# Load config and data
with open("config.json", "r") as f:
    analysis_date = pd.to_datetime(json.load(f)["analysis_date"]).date()

# Load primary signals
df = pd.read_csv("silver_lifecycle_signal.csv")
df["date"] = pd.to_datetime(df["date"]).dt.date

usd = pd.read_csv("usd_index_signal.csv")
usd["date"] = pd.to_datetime(usd["date"]).dt.date

# 🆕 LOAD GOLD DATA
gold_df = pd.read_csv("gold_price_signal.csv")
gold_df["date"] = pd.to_datetime(gold_df["date"]).dt.date

# Silver Price & Volatility
price_df = pd.read_csv("silver_price_signal.csv")
price_df["date"] = pd.to_datetime(price_df["date"]).dt.date

# 🆕 Calculate volatility and volatility status
price_df["volatility"] = price_df["silver_close"].rolling(window=20).std()
price_df["vol_ma"] = price_df["volatility"].rolling(window=10).mean()

# Align data to analysis date
usd_row = usd[usd["date"] <= analysis_date].iloc[-1] if not usd[usd["date"] <= analysis_date].empty else None
price_row = price_df[price_df["date"] <= analysis_date].iloc[-1] if not price_df[price_df["date"] <= analysis_date].empty else None
gold_row = gold_df[gold_df["date"] <= analysis_date].iloc[-1] if not gold_df[gold_df["date"] <= analysis_date].empty else None
df_filtered = df[df["date"] <= analysis_date]

if not df_filtered.empty:
    latest = df_filtered.iloc[-1]
else:
    # Fallback to the absolute latest record in the file if no data matches the date
    latest = df.iloc[-1]
    print(f"Warning: No signal data found for {analysis_date}. Falling back to {latest['date']}.")
# Extract indicators
phase = latest["lifecycle_phase"]
usd_trend = usd_row["usd_trend"] if usd_row is not None else "FLAT"
gold_trend = gold_row["gold_trend"] if gold_row is not None else "NEUTRAL"
volatility_high = price_row["volatility"] > (price_row["vol_ma"] * 1.5) if price_row is not None else False
momentum = "RISING" if latest["volume"] > latest["volume_ma"] else "FALLING"

MONETARY = ["yield", "inflation", "fed", "interest", "usd", "safe", "haven"]
INDUSTRIAL = ["china", "industrial", "mining", "solar", "demand", "manufacturing"]
current_keywords = str(latest.get("top_narratives", "")).lower()
m_count = sum(1 for w in MONETARY if w in current_keywords)
i_count = sum(1 for w in INDUSTRIAL if w in current_keywords)
narrative_factor = "MONETARY" if m_count > i_count else "INDUSTRIAL" if i_count > m_count else "MIXED"
# 🆕 Define Volatility Status for Android
volatility_status = "HIGH" if volatility_high else "STABLE"

# -------------------------
# Enhanced Decision Logic
# -------------------------
decision = "HOLD"
reason = ""
gold_msg = f" (Gold trend: {gold_trend})"

if phase == "GROWTH" and usd_trend != "STRENGTHENING":
    if volatility_high:
        decision = "HOLD"
        reason = f"Growth detected, but volatility is unsustainably high.{gold_msg}"
    else:
        decision = "INVEST"
        reason = f"Growth phase with stable volatility and USD {usd_trend.lower()}.{gold_msg}"
elif phase == "PEAK" and momentum == "RISING" and usd_trend != "STRENGTHENING":
    decision = "INVEST"
    reason = f"Momentum-led entry at peak.{gold_msg}"
elif phase == "DECLINE" or (phase == "PEAK" and momentum == "FALLING"):
    decision = "EXIT"
    reason = f"Narrative fatigue detected.{gold_msg}"

# Confidence Logic
confidence = {"INVEST": 0.75, "HOLD": 0.6, "EXIT": 0.8}.get(decision, 0.5)
if volatility_high: confidence -= 0.15 
if decision == "INVEST" and gold_trend == "DOWN": confidence -= 0.05
if narrative_factor == "MONETARY" and gold_trend == "UP":
    confidence += 0.10
    reason += " | Strong Safe-Haven alignment."
elif narrative_factor == "INDUSTRIAL" and momentum == "RISING":
    confidence += 0.05
    reason += " | Driven by industrial demand."
# 🆕 Save final payload with all required keys

agent_decision = {
    
    "analysis_date": str(analysis_date),
    "decision": decision,
    "confidence": round(confidence, 2),
    "volatility_status": volatility_status, # ⬅️ Essential for Android badge
    "gold_context": gold_trend,              # ⬅️ Dynamic Gold key
    "lifecycle_phase": phase,
    "momentum": momentum,
    "usd_trend": usd_trend,
    "reason": reason
}
agent_decision["narrative_factor"] = narrative_factor

print(agent_decision)

# Save the updated dictionary
pd.DataFrame([agent_decision]).to_csv("silver_agent_decisions.csv", index=False)