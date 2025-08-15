import config
import requests
import time
import hmac
import hashlib
from flask import Flask, request

app = Flask(__name__)

# === FUNCIÓN PARA ENVIAR MENSAJE A TELEGRAM ===
def enviar_telegram(mensaje):
    try:
        url = f"https://api.telegram.org/bot{config.TELEGRAM_TOKEN}/sendMessage"
        payload = {
            "chat_id": config.TELEGRAM_CHAT_ID,
            "text": mensaje
        }
        requests.post(url, data=payload)
    except Exception as e:
        print(f"❌ Error al enviar mensaje Telegram: {e}")

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        data = request.json
        side = data.get("side", "").upper()
        if side not in ["BUY", "SELL", "LONG", "SHORT"]:
            return "Dirección inválida", 400

        real_side = "BUY" if side in ["BUY", "LONG"] else "SELL"

        symbol = "SOLUSDT"
        quantity = 30

        timestamp = int(time.time() * 1000)
        params = f"symbol={symbol}&side={real_side}&type=MARKET&quantity={quantity:.2f}&timestamp={timestamp}"
        signature = hmac.new(config.BINANCE_SECRET.encode(), params.encode(), hashlib.sha256).hexdigest()

        url = f"https://fapi.binance.com/fapi/v1/order?{params}&signature={signature}"
        headers = {"X-MBX-APIKEY": config.BINANCE_API}

        response = requests.post(url, headers=headers)

        if response.status_code == 200:
            mensaje = f"✅ ORDEN {real_side} ejecutada ✅\nCantidad: {quantity} {symbol}"
            enviar_telegram(mensaje)
            return mensaje
        else:
            mensaje = f"❌ Error en orden {real_side}:\n{response.text}"
            enviar_telegram(mensaje)
            return mensaje, 400

    except Exception as e:
        enviar_telegram(f"❌ Error general:\n{e}")
        return f"Error: {e}", 500

if __name__ == "__main__":
    app.run(port=5000)
