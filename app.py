from flask import Flask, jsonify
from flask_cors import CORS
import pandas as pd
import ta
import random

app = Flask(__name__)
CORS(app)

# Simulated market list with payout
markets = [
    {"name": "EURUSD", "payout": 82},
    {"name": "GBPUSD", "payout": 85},
    {"name": "USDJPY", "payout": 80},
    {"name": "AUDUSD", "payout": 78},
    {"name": "NZDUSD", "payout": 76},
    {"name": "USDCHF", "payout": 79},
    {"name": "USDCAD", "payout": 77},
    {"name": "EURJPY", "payout": 81},
    {"name": "GBPJPY", "payout": 83},
    {"name": "EURGBP", "payout": 75}
    # Add more markets as needed
]

def generate_dummy_candles():
    data = {
        "open": [random.uniform(1.1, 1.2) for _ in range(50)],
        "high": [random.uniform(1.2, 1.25) for _ in range(50)],
        "low": [random.uniform(1.05, 1.1) for _ in range(50)],
        "close": [random.uniform(1.1, 1.2) for _ in range(50)],
    }
    return pd.DataFrame(data)

def get_signal(df):
    df["rsi"] = ta.momentum.RSIIndicator(close=df["close"]).rsi()
    df["ema"] = ta.trend.EMAIndicator(close=df["close"], window=10).ema_indicator()
    latest = df.iloc[-1]
    if latest["rsi"] < 30 and latest["close"] > latest["ema"]:
        return "UP"
    elif latest["rsi"] > 70 and latest["close"] < latest["ema"]:
        return "DOWN"
    else:
        return "WAIT"

@app.route("/signals", methods=["GET"])
def get_signals():
    sorted_markets = sorted(markets, key=lambda x: x["payout"], reverse=True)
    result = []
    for market in sorted_markets:
        df = generate_dummy_candles()
        signal = get_signal(df)
        result.append({
            "market": market["name"],
            "payout": market["payout"],
            "signal": signal
        })
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
