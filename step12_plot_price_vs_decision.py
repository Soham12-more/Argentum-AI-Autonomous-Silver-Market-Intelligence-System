import pandas as pd
import matplotlib.pyplot as plt

# -------------------------
# Load silver price data
# -------------------------
price_df = pd.read_csv("silver_price_signal.csv")
price_df["date"] = pd.to_datetime(price_df["date"], errors="coerce")
price_df["volatility"] = price_df["silver_close"].rolling(window=20).std()

# -------------------------
# Load agent decisions
# -------------------------
decisions_df = pd.read_csv("silver_agent_decision_history.csv")
decisions_df["date"] = pd.to_datetime(decisions_df["date"], errors="coerce")


# -------------------------
# Merge price with decisions
# -------------------------
merged = pd.merge(
    price_df,
    decisions_df,
    left_on="date",
    right_on="date",
    how="left"
)
merged = merged.sort_values("date")
# -------------------------
# Plot
# -------------------------
plt.figure(figsize=(14, 7))

# Price line
plt.plot(
    merged["date"],
    merged["silver_close"],
    label="Silver Price",
    linewidth=2
)

# INVEST markers
invest = merged[merged["decision"] == "INVEST"]
plt.scatter(
    invest["date"],
    invest["silver_close"] * 1.002,
    marker="^",
    s=140,
    label="ENTRY (INVEST)",
    zorder=5
)

# EXIT markers
exit_pts = merged[merged["decision"] == "EXIT"]
plt.scatter(
    exit_pts["date"],
    exit_pts["silver_close"] * 0.998,
    marker="v",
    s=140,
    label="EXIT",
    zorder=5
)

plt.title("Silver Price vs Agent Decisions")
plt.xlabel("Date")
plt.ylabel("Silver Price")
ax = plt.gca()
ax2 = ax.twinx()
lines1, labels1 = ax.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
plt.grid(True)

plt.show()
# =========================
# Polished Per-Day Decision Timeline
# =========================

decision_days = merged[merged["decision"].notna()].copy()
decision_days = decision_days.sort_values("date")

# Map decisions to colors and markers
color_map = {"INVEST": "green", "EXIT": "red"}
marker_map = {"INVEST": "^", "EXIT": "v"}

plt.figure(figsize=(14, 3))

for i, row in decision_days.iterrows():
    plt.scatter(
        row["date"],
        1,
        s=180,
        color=color_map[row["decision"]],
        marker=marker_map[row["decision"]],
        zorder=3
    )
    plt.text(
        row["date"],
        1.08,
        row["decision"],
        ha="center",
        fontsize=10,
        fontweight="bold"
    )
ax = plt.gca()
ax2 = ax.twinx()

ax2.plot(
    price_df["date"],
    price_df["volatility"],
    linestyle=":",
    alpha=0.3,
    label="Silver Volatility (20D)"
)

ax2.set_ylabel("Volatility")

# Horizontal baseline
plt.hlines(y=1, xmin=decision_days["date"].min(), xmax=decision_days["date"].max(), linewidth=2)

# Formatting
plt.yticks([])
plt.xlabel("Date")
plt.title("Agent Entry / Exit Timeline (Daily Decisions)", fontsize=13)
plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()
plt.show()
