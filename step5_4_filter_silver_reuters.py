import pandas as pd

# Load clean Reuters data
df = pd.read_csv("dataset/clean_news_data.csv")


# Silver & macro keywords (market-focused)
silver_keywords = [
    "silver", "precious metal", "precious metals",
    "gold", "commodities", "commodity",
    "inflation", "interest rate", "interest rates",
    "federal reserve", "fed",
    "us dollar", "dollar",
    "safe haven", "recession",
    "mining", "supply", "industrial demand",
    "geopolitical", "war", "sanctions"
]

# Lowercase text for matching
df["text_lower"] = df["text"].str.lower()

# Filter rows containing any keyword
mask = df["text_lower"].apply(
    lambda x: any(k in x for k in silver_keywords)
)

silver_df = df[mask].reset_index(drop=True)

# Keep only required columns
silver_df = silver_df[["date", "text"]]

print("Silver-related news shape:", silver_df.shape)
print(silver_df.head())

# Save silver-focused data
silver_df.to_csv("silver_reuters_news.csv", index=False)
print("\nSaved: silver_reuters_news.csv")
