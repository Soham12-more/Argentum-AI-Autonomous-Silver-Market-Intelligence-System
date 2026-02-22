import pandas as pd

# Load clean data
df = pd.read_csv("clean_news_data.csv")

# Silver / macro keywords
silver_keywords = [
    "silver", "precious metal", "gold",
    "inflation", "interest rate", "fed",
    "us dollar", "currency",
    "commodity", "commodities",
    "mining", "industrial demand",
    "recession", "safe haven",
    "geopolitical", "war", "supply"
]

# Convert text to lowercase
df['text_lower'] = df['text'].str.lower()

# Filter rows containing any keyword
mask = df['text_lower'].apply(
    lambda x: any(k in x for k in silver_keywords)
)

silver_df = df[mask].reset_index(drop=True)

# Keep only required columns
silver_df = silver_df[['date', 'text']]

print("Total silver-related news:", silver_df.shape)

# Save filtered dataset
silver_df.to_csv("silver_news_data.csv", index=False)
