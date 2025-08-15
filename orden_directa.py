from flask import Flask, request
import json
import binance
import config
import telegram

app = Flask(__name__)

@app.route('/')
def home():
    return 'Bot funcionando ✅'

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.data.decode('utf-8')
    try:
        payload = json.loads(data)
        print(f"✅ Webhook recibido: {payload}")

        # Validamos si es alerta válida (acepta message o side)
        lado = payload.get("message", "").lower()

        if not lado:
            side = payload.get("side", "").lower()
            if side == "long":
                lado = "buy"
            elif side == "short":
                lado = "sell"

        if lado not in ["buy", "sell"]:
            print("❌ Alerta no válida (falta 'buy' o 'sell')")
            return {'status': 'error', 'message': 'No es una alerta válida'}

        # Ejecutamos orden en Binance
        resultado = binance.enviar_orden(lado)

        # Enviamos mensaje a Telegram
        telegram.notificar(f"🚀 Señal {lado.upper()} recibida y ejecutada.\n\n{resultado}")

        return {'status': 'ok'}

    except Exception as e:
        print(f"❌ Error en webhook: {e}")
        telegram.notificar(f"❌ Error al procesar señal: {e}")
        return {'status': 'error', 'message': str(e)}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
