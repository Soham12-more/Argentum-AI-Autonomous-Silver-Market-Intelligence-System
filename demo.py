import pandas as pd

df = pd.read_csv("silver_agent_decisions.csv")
print(df[df["decision"] == "INVEST"].head(10))
