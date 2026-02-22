import os
import subprocess
import json
import pandas as pd
import threading
import time
import sys
import matplotlib.pyplot as plt
from flask import Flask, jsonify, request, send_file
from flask_cors import CORS

app = Flask(__name__)
CORS(app) # Enable Cross-Origin Resource Sharing for React/Web compatibility

# Lock to prevent multiple users from running the pipeline at the exact same time
pipeline_lock = threading.Lock()

# --- CONFIG: PATHS ---
# If your scripts are in a subfolder, define it here. Otherwise, use "."
SYSTEM_FOLDER = "." 

# Ensure all required steps are included
PIPELINE_STEPS = [
    "step2_load_data.py",
    "step10_usd_index_signal.py",
    "step10_gold_price_signal.py",
    "step11_silver_price_signal.py",
    "step7_sentiment_aggregation.py",
    "step8_lifecycle_detection.py",
    "step13_generate_decision_history.py",
    "step9_autonomous_agent.py",
    "stepA_export_latest_json.py"
]

def normalize_date(date_str):
    try:
        return pd.to_datetime(date_str, dayfirst=True).strftime("%Y-%m-%d")
    except Exception:
        return None

def generate_graph_image():
    """Generates the market graph and saves it as a PNG for the Android app."""
    try:
        price_csv = os.path.join(SYSTEM_FOLDER, "silver_price_signal.csv")
        decision_csv = os.path.join(SYSTEM_FOLDER, "silver_agent_decision_history.csv")

        if not os.path.exists(price_csv) or not os.path.exists(decision_csv):
            print("Graphing error: Required CSV files missing.")
            return

        price_df = pd.read_csv(price_csv)
        decisions_df = pd.read_csv(decision_csv)
        
        price_df["date"] = pd.to_datetime(price_df["date"])
        decisions_df["date"] = pd.to_datetime(decisions_df["date"])

        merged = pd.merge(price_df, decisions_df, on="date", how="left").sort_values("date")
        merged = merged.tail(180)

        plt.style.use('dark_background')
        plt.figure(figsize=(10, 5), facecolor='#0A0E1A')
        ax = plt.gca()
        ax.set_facecolor('#0A0E1A')

        plt.plot(merged["date"], merged["silver_close"], color='#3B82F6', linewidth=2, label="Price")
        
        invest = merged[merged["decision"] == "INVEST"]
        plt.scatter(invest["date"], invest["silver_close"], marker="^", color='#10B981', s=80, label="Buy")
        
        exit_pts = merged[merged["decision"] == "EXIT"]
        plt.scatter(exit_pts["date"], exit_pts["silver_close"], marker="v", color='#EF4444', s=80, label="Sell")

        plt.title("Silver Market Trend & AI Signals", color='white', fontsize=12)
        plt.grid(True, alpha=0.1)
        
        output_dir = os.path.join(SYSTEM_FOLDER, "output")
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        plt.savefig(os.path.join(output_dir, "market_graph.png"), bbox_inches='tight', facecolor='#0A0E1A')
        plt.close() 
        print("Successfully updated market_graph.png")
    except Exception as e:
        print(f"Graph generation error: {e}")

# --- NEW: Health Check Route ---
@app.route("/health", methods=["GET"])
def health_check():
    """Returns the current status of the Argentum system."""
    return jsonify({
        "status": "online",
        "last_ping": time.strftime("%H:%M:%S"),
        "pipeline_locked": pipeline_lock.locked()
    }), 200

@app.route("/latest-signal", methods=["GET"])
def latest_signal():
    date_str = request.args.get("date")
    if not date_str:
        return jsonify({"error": "date required"}), 400

    normalized_date = normalize_date(date_str)
    if not normalized_date:
        return jsonify({"error": "invalid date"}), 400

    if not pipeline_lock.acquire(blocking=False):
        return jsonify({"status": "busy", "message": "Analyzing data..."}), 202

    try:
        # 1. Update config
        config_path = os.path.join(SYSTEM_FOLDER, "config.json")
        with open(config_path, "w") as f:
            json.dump({"analysis_date": normalized_date}, f)

        # 2. Run Pipeline
        python_exe = sys.executable
        for step in PIPELINE_STEPS:
            step_path = os.path.join(SYSTEM_FOLDER, step)
            print(f"Executing {step}...")
            result = subprocess.run([python_exe, step_path], capture_output=True, text=True)
            if result.returncode != 0:
                raise Exception(f"Error in {step}: {result.stderr}")

        # 3. Generate Graph
        generate_graph_image()

        # 4. Return JSON Data with Metadata
        json_path = os.path.join(SYSTEM_FOLDER, "output", "latest_signal.json")
        if os.path.exists(json_path):
            with open(json_path, "r") as f:
                data = json.load(f)
            
            # --- NEW: Enhanced Metadata ---
            data["analysis_date"] = normalized_date
            data["sync_time"] = time.strftime("%H:%M:%S")
            data["generated_at"] = time.time() # For cache busting on Android
            
            return jsonify(data), 200
        else:
            return jsonify({"error": "latest_signal.json not generated"}), 500

    except Exception as e:
        print(f"Pipeline failure: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        pipeline_lock.release()

@app.route("/get-graph", methods=["GET"])
def get_graph():
    """Endpoint to serve the graph for Android."""
    graph_path = os.path.join(SYSTEM_FOLDER, "output", "market_graph.png")
    if os.path.exists(graph_path):
        # Use as_attachment=False to display in browser/app
        return send_file(graph_path, mimetype='image/png')
    return jsonify({"error": "Graph not found"}), 404

if __name__ == "__main__":
    try:
        print("--- ARGENTUM API ONLINE ---")
        # Ensure debug=True is set for development as per previous discussion
        app.run(host="0.0.0.0", port=5000, debug=True, threaded=True)
    except Exception as e:
        print(f"Critical Startup Error: {e}")