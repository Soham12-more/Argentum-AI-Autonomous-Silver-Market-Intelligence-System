from flask import Flask, jsonify
import joblib

app = Flask(__name__)
model = joblib.load("ml/model.pkl")

@app.route("/narrative_status")
def narrative_status():
    return jsonify({
        "dominantNarrative": "Industrial Demand",
        "phase": "Momentum",
        "securityStatus": "VERIFIED",
        "confidence": 0.82
    })

app.run()
