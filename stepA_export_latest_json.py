import pandas as pd
import json
import os

# -------------------------
# Load agent decision
# -------------------------
if not os.path.exists("silver_agent_decisions.csv"):
    print("Error: silver_agent_decisions.csv not found.")
    exit(1)

decision_df = pd.read_csv("silver_agent_decisions.csv")
decision = decision_df.iloc[-1]

# -------------------------
# Load lifecycle signal
# -------------------------
# -------------------------
# Load lifecycle signal
# -------------------------
lifecycle_df = pd.read_csv("silver_lifecycle_signal.csv")
lifecycle_df["date"] = pd.to_datetime(lifecycle_df["date"]).dt.date
analysis_date = pd.to_datetime(decision["analysis_date"]).date()

# FIX: Check if the date exists before using .iloc[0]
filtered_lifecycle = lifecycle_df[lifecycle_df["date"] == analysis_date]
keywords = ["inflation", "industrial", "mining"]
top_narratives_string = ", ".join(keywords) 

if filtered_lifecycle.empty:
    # Fallback to the very last available row if the specific date isn't found
    print(f"Warning: No data for {analysis_date}. Falling back to latest available data.")
    lifecycle_row = lifecycle_df.iloc[-1]
else:
    lifecycle_row = filtered_lifecycle.iloc[0]
# Sentiment and Momentum Logic
sentiment = lifecycle_row["avg_sentiment"]
sentiment_trend = "Positive" if sentiment > 0.1 else "Negative" if sentiment < -0.1 else "Neutral"
media_momentum = "Rising" if lifecycle_row["volume"] > lifecycle_row["volume_ma"] else "Falling"

# -------------------------
# Final payload with Gold Key
# -------------------------
final_signal = {
    "analysis_date": str(analysis_date),
    "decision": decision["decision"],
    "lifecycle_phase": lifecycle_row["lifecycle_phase"],
    "sentiment_trend": sentiment_trend,
    "media_momentum": media_momentum,
    "narrative_factor": decision.get("narrative_factor", "MIXED"), # ⬅️ NEW
    "gold_context": decision.get("gold_context", "NEUTRAL"),
    "top_narratives": lifecycle_row.get("top_narratives", "N/A"),
    "gold_context": decision.get("gold_context", "NEUTRAL"), # 🆕 Dedicated JSON key
    "confidence": decision.get("confidence", 0.5), # ⬅️ Safer way to access data
    "reason": decision["reason"]
}

# -------------------------
# Save JSON
# -------------------------
if not os.path.exists("output"):
    os.makedirs("output")

with open("output/latest_signal.json", "w") as f:
    json.dump(final_signal, f, indent=4)

print("Latest signal exported with dedicated Gold Context key.")