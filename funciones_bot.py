# funciones_bot.py
import requests
import time
import hmac
import hashlib
import json
from config import API_KEY, API_SECRET, SYMBOL, BASE_URL

def abrir_operacion(sentido, cantidad):
    url = f"{BASE_URL}/api/v1/private/order/submit"
    timestamp = int(time.time() * 1000)

    side = 1 if sentido == "long" else 2

    body = {
        "apiKey": API_KEY,
        "reqTime": timestamp,
        "marketCode": SYMBOL,
        "orderType": 1,
        "price": 0,
        "side": side,
        "volume": cantidad,
        "positionType": 1
    }

    sign_string = f"apiKey={API_KEY}&marketCode={SYMBOL}&orderType=1&positionType=1&price=0&reqTime={timestamp}&side={side}&volume={cantidad}"
    signature = hmac.new(API_SECRET.encode(), sign_string.encode(), hashlib.sha256).hexdigest()
    body["sign"] = signature

    headers = {
        "Content-Type": "application/json"
    }

    response = requests.post(url, headers=headers, data=json.dumps(body))

    if response.status_code == 200:
        print("✅ Orden enviada con éxito")
    else:
        print("❌ Error al enviar la orden:")
        print(response.text)
def hay_operacion_abierta():
    # Versión simplificada. Se puede mejorar si tu estrategia lo requiere.
    return False
#Hasta aca codigo de papi


#A partir de aca agrego nachi, codigo necesario para webhook

from flask import Flask, request, jsonify

app = Flask(__name__)


@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        # Recibir datos de TradingView
        data = request.json
        print(f"Señal recibida de TradingView: {data}")

        # Extraer información del webhook
        action = data.get('action', '').lower()  # 'buy' o 'sell'
        symbol = data.get('symbol', '')
        quantity = data.get('quantity', 0.001)  # Cantidad por defecto

        # Convertir acción de TradingView a tu formato
        if action == 'buy':
            sentido = 'long'
            cantidad = abs(float(quantity))
        elif action == 'sell':
            sentido = 'short'
            cantidad = abs(float(quantity))
        else:
            return jsonify({"error": "Acción no válida"}), 400

        # Ejecutar tu función existente
        resultado = abrir_operacion(sentido, cantidad)

        if resultado:
            print(f"✅ Orden ejecutada: {action} {quantity} {symbol}")
            return jsonify({"status": "success", "message": "Orden ejecutada"})
        else:
            print(f"❌ Error al ejecutar orden")
            return jsonify({"status": "error", "message": "Error al ejecutar"}), 500

    except Exception as e:
        print(f"❌ Error en webhook: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "Bot funcionando correctamente"})


if __name__ == '__main__':
    import os

    port = int(os.environ.get('PORT', 8000))
    print(f"🤖 Bot iniciado en puerto {port}")
    app.run(host='0.0.0.0', port=port, debug=False)