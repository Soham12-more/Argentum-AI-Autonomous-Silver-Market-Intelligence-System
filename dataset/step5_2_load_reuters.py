import pandas as pd

# Load Reuters dataset
df = pd.read_csv("dataset/reuters_news.csv")

# Rename columns to standard names
df = df.rename(columns={
    "Time": "date",
    "Headlines": "headline",
    "Description": "description"
})

# Create final text field
df["text"] = df["headline"] + " " + df["description"]

# Keep only required columns
df = df[["date", "text"]]

# Convert date to datetime
df["date"] = pd.to_datetime(df["date"], errors="coerce")

# Drop rows with invalid dates or text
df = df.dropna(subset=["date", "text"]).reset_index(drop=True)

print(df.head())
print("\nFinal shape:", df.shape)

# Save clean Reuters data
df.to_csv("clean_reuters_news.csv", index=False)
print("\nSaved: clean_reuters_news.csv")
