from flask import Flask, jsonify, request
import requests
import pandas as pd
import ta

app = Flask(__name__)

def fetch_binance_data(symbol="BTCUSDT", interval="1m", limit=100):
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    response = requests.get(url)
    data = response.json()
    df = pd.DataFrame(data, columns=[
        "timestamp", "open", "high", "low", "close", "volume",
        "close_time", "quote_asset_volume", "number_of_trades",
        "taker_buy_base_volume", "taker_buy_quote_volume", "ignore"
    ])
    df["close"] = pd.to_numeric(df["close"])
    return df

def calculate_signal(df):
    df["rsi"] = ta.momentum.RSIIndicator(df["close"], window=14).rsi()
    df["ema"] = ta.trend.EMAIndicator(df["close"], window=9).ema_indicator()

    latest = df.iloc[-1]
    if latest["rsi"] < 30 and latest["close"] > latest["ema"]:
        return "UP"
    elif latest["rsi"] > 70 and latest["close"] < latest["ema"]:
        return "DOWN"
    else:
        return "WAIT"

@app.route("/signal", methods=["GET"])
def get_signal():
    symbol = request.args.get("symbol", "BTCUSDT")
    try:
        df = fetch_binance_data(symbol)
        signal = calculate_signal(df)
        return jsonify({"symbol": symbol, "signal": signal})
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == "__main__":
    app.run()
