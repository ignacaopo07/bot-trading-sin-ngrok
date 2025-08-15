import config
import requests
import time
import hmac
import hashlib
from flask import Flask, request

app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        data = request.json
        side = data.get("side", "").upper()
        if side not in ["BUY", "SELL", "LONG", "SHORT"]:
            return "Dirección inválida", 400

        real_side = "BUY" if side in ["BUY", "LONG"] else "SELL"

        symbol = "SOLUSDT"
        quantity = 2.5  # Cambiar aquí si querés otro tamaño

        timestamp = int(time.time() * 1000)
        params = f"symbol={symbol}&side={real_side}&type=MARKET&quantity={quantity:.2f}&timestamp={timestamp}"
        signature = hmac.new(config.BINANCE_SECRET.encode(), params.encode(), hashlib.sha256).hexdigest()

        url = f"https://fapi.binance.com/fapi/v1/order?{params}&signature={signature}"
        headers = {"X-MBX-APIKEY": config.BINANCE_API}

        response = requests.post(url, headers=headers)

        if response.status_code == 200:
            return f"Orden {real_side} ejecutada ({quantity} SOL)."
        else:
            return f"Error en la orden: {response.text}", 400

    except Exception as e:
        return f"Error: {e}", 500

if __name__ == "__main__":
    app.run(port=5000)
