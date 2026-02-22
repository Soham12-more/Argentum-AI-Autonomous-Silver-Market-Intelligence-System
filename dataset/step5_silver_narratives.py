import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans

# Load silver-focused data
df = pd.read_csv("silver_news_data.csv")

# Sample for speed (important for hackathon)
df = df.sample(min(3000, len(df)), random_state=42).reset_index(drop=True)

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Generate embeddings
embeddings = model.encode(df['text'].tolist(), show_progress_bar=True)

# Cluster into narratives
K = 5
kmeans = KMeans(n_clusters=K, random_state=42)
df['narrative_id'] = kmeans.fit_predict(embeddings)

# Inspect narratives
for i in range(K):
    print(f"\n--- Silver Narrative {i} ---")
    samples = df[df.narrative_id == i]['text'].head(3).tolist()
    for s in samples:
        print("-", s[:120], "...")
