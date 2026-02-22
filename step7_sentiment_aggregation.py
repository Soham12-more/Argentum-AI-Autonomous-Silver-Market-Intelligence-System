import pandas as pd
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from collections import Counter
import re

# Download required resources
nltk.download("vader_lexicon", quiet=True)

# 1. Load the data created by step2
df = pd.read_csv("dataset/clean_news_data.csv")

# 2. Handle the Case-Sensitivity
if "Date" in df.columns:
    df.rename(columns={"Date": "date"}, inplace=True)

df["date"] = pd.to_datetime(df["date"])

# 3. Sentiment Analysis
sia = SentimentIntensityAnalyzer()
df["sentiment"] = df["text"].apply(lambda x: sia.polarity_scores(str(x))["compound"])

# 4. Keyword Extraction for "top_narratives"
def get_top_keywords(text_series):
    all_text = " ".join(text_series.astype(str)).lower()
    # Prioritize specific project keywords
    target_words = ["yield", "inflation", "fed", "interest", "usd", "safe", "haven", 
                    "china", "industrial", "mining", "solar", "demand", "manufacturing"]
    
    words = re.findall(r'\w+', all_text)
    stop_words = {'and', 'the', 'for', 'in', 'to', 'with', 'on', 'a', 'of', 'silver', 'price', 'market'}
    
    # Filter for target words OR words longer than 3 letters
    meaningful_words = [w for w in words if w in target_words or (w not in stop_words and len(w) > 3)]
    
    top_3 = [item[0] for item in Counter(meaningful_words).most_common(3)]
    return ", ".join(top_3) if top_3 else "N/A"

# Phase Detection Logic
def detect_phase(row):
    sent = row['avg_sentiment']
    vol = row['volume']
    vol_ma = row['volume_ma']
    
    if vol > vol_ma * 1.2 and sent > 0.2:
        return "PEAK"
    elif sent > 0.05:
        return "GROWTH"
    elif sent < -0.05:
        return "DECLINE"
    else:
        return "GESTATION"

# 5. Aggregate Daily Signals
daily_signal = df.groupby("date").agg(
    avg_sentiment=("sentiment", "mean"),
    volume=("text", "count"),
    top_narratives=("text", get_top_keywords)
).reset_index()

# 6. Momentum Calculation
daily_signal["volume_ma"] = daily_signal["volume"].rolling(window=7).mean().fillna(0)

# 🆕 6.5 Apply Phase Detection (Crucial Fix for step9)
daily_signal["lifecycle_phase"] = daily_signal.apply(detect_phase, axis=1)

# 7. Save the signal
daily_signal.to_csv("silver_lifecycle_signal.csv", index=False)
print(f"Aggregated sentiment and phase for {len(daily_signal)} days. Saved to silver_lifecycle_signal.csv")