import config
import requests
import time
import hashlib
import hmac

def enviar_orden(lado):
    try:
        timestamp = int(time.time() * 1000)
        symbol = "SOLUSDT"
        side = lado.upper()
        quantity = "1"  # ← más adelante esto se va a calcular dinámicamente según el riesgo

        params = f"symbol={symbol}&side={side}&type=MARKET&quantity={quantity}&timestamp={timestamp}"
        signature = hmac.new(config.BINANCE_SECRET.encode(), params.encode(), hashlib.sha256).hexdigest()
        url = f"https://fapi.binance.com/fapi/v1/order?{params}&signature={signature}"
        headers = {
            "X-MBX-APIKEY": config.BINANCE_API
        }

        response = requests.post(url, headers=headers)
        if response.status_code == 200:
            return f"✅ Orden {side} ejecutada correctamente."
        else:
            return f"❌ Error al ejecutar orden: {response.text}"
    except Exception as e:
        return f"❌ Excepción al ejecutar orden: {e}"
