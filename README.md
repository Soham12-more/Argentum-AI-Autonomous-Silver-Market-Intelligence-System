# Argentum AI — Autonomous Silver-Market Intelligence Agent

Argentum AI reads silver-market news, works out what story the market is telling, and turns it into a daily **INVEST / HOLD / EXIT** signal with a confidence score and a plain-English reason. It runs as a step-by-step Python pipeline and is served through a small **Flask REST API** (used by an Android client).

> Built as a learning project in financial NLP and rule-based decision agents. It is **not** financial advice.

---

## What it does

1. **Loads news for the chosen date** — headlines and descriptions from a silver news dataset (2013–2025).
2. **Scores sentiment** — every article gets an NLTK **VADER** compound score; scores are averaged per day.
3. **Finds the main narratives** — the top keywords of the day (e.g. *inflation, fed, solar, mining*) are grouped as **monetary**, **industrial** or **mixed**.
4. **Detects the narrative lifecycle** — news volume and sentiment against a rolling 7-day baseline give a phase: **GESTATION / GROWTH / PEAK / DECLINE**.
5. **Adds market context** — USD Index (DXY), gold and silver prices from `yfinance`, each turned into a trend against a rolling average, plus a 20-day volatility check on silver.
6. **Makes a decision** — a rule-based agent combines phase, USD trend, gold trend, volatility and news momentum into INVEST / HOLD / EXIT with a confidence score and a reason.
7. **Backtests** — a simple trade simulation enters on INVEST, exits on EXIT, skips entries when volatility is above 1.5× its average, and reports trades, win rate and return per trade.

### Decision rules (simplified)

| Situation | Decision |
|---|---|
| GROWTH phase, USD not strengthening, volatility normal | **INVEST** |
| GROWTH phase but volatility too high | **HOLD** |
| PEAK phase with rising momentum and USD not strengthening | **INVEST** |
| DECLINE phase, or PEAK with falling momentum | **EXIT** |
| Anything else | **HOLD** |

Confidence starts from a base per decision and is adjusted for high volatility, a falling gold trend, and whether the narrative lines up with gold (safe-haven) or with industrial demand.

---

## Architecture

```
 news dataset ─► step2  load + filter by date
                   │
 yfinance ──────► step10/11  USD, gold, silver price signals
                   │
                 step7  VADER sentiment + top narratives (daily)
                   │
                 step8  lifecycle phase detection
                   │
                 step13 decision history ─► step9  autonomous agent (INVEST/HOLD/EXIT)
                   │
                 stepA  export latest_signal.json
                   │
            agent_api.py  (Flask)  ─► Android / web client
```

`agent_api.py` runs the whole pipeline in order for the requested date, then returns the signal as JSON and draws a price-vs-signal chart.

---

## API

Start the server:

```bash
python agent_api.py        # runs on http://localhost:5000
```

| Method | Endpoint | What it returns |
|---|---|---|
| GET | `/health` | Server status and whether the pipeline is busy |
| GET | `/latest-signal?date=YYYY-MM-DD` | Runs the pipeline for that date and returns the decision JSON |
| GET | `/get-graph` | PNG chart of silver price with buy/sell markers |

Example response from `/latest-signal`:

```json
{
  "analysis_date": "2024-03-15",
  "decision": "INVEST",
  "confidence": 0.75,
  "lifecycle_phase": "GROWTH",
  "momentum": "RISING",
  "usd_trend": "WEAKENING",
  "gold_context": "UP",
  "volatility_status": "STABLE",
  "narrative_factor": "MONETARY",
  "reason": "Growth phase with stable volatility and USD weakening. ..."
}
```
*(Field values above are an illustration of the format, not a real result.)*

Only one pipeline run happens at a time: a lock returns `202 busy` if a second request arrives while the first is still running.

---

## How to run

```bash
pip install -r requirements.txt
python agent_api.py
```

To run the backtest on its own:

```bash
python step13_generate_decision_history.py
python step13_trade_performance.py
```

---

## Tech stack

Python · pandas · NumPy · NLTK (VADER) · yfinance · Flask · flask-cors · Matplotlib

---

## Project structure

```
agent_api.py                  Flask API that runs the pipeline
step2_load_data.py            load + filter news for the analysis date
step5_4_filter_silver_reuters.py, step6_silver_narratives.py   dataset prep
step7_sentiment_aggregation.py   VADER sentiment + daily narratives
step8_lifecycle_detection.py     lifecycle phase
step9_autonomous_agent.py        decision agent
step10_*/step11_*                USD, gold and silver price signals
step12_plot_price_vs_decision.py chart
step13_*                         decision history + trade simulation
stepA_export_latest_json.py      JSON export for the API
config.json                      analysis date
dataset/, sentiment_analysis/, utils/, output/
```

---

## Limitations and next steps

- The rules and thresholds are hand-set, not learned; a next step is to tune them on a held-out period.
- The backtest ignores fees and slippage.
- Large CSV data files are committed in the repo; they should move to Git LFS or a download script.
- Steps are separate scripts linked by CSV files; they could be refactored into one package with tests.

---

*Author: [Soham More](https://github.com/Soham12-more)*
