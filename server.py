from flask import Flask, request, jsonify
import random
import time
import os
import numpy as np
from sklearn.neural_network import MLPClassifier
import pandas as pd
import ta
import yfinance as yf
from binance.client import Client as BinanceClient
from dotenv import load_dotenv
import json
from datetime import datetime

# Cargar variables de entorno
load_dotenv()

app = Flask(__name__)

# Configuración desde variables de entorno
BINANCE_API_KEY = os.getenv('BINANCE_API_KEY')
BINANCE_SECRET_KEY = os.getenv('BINANCE_SECRET_KEY')
ONLINE_LEARNING = os.getenv('ONLINE_LEARNING', 'true').lower() == 'true'
MODEL_UPDATE_FREQUENCY = int(os.getenv('MODEL_UPDATE_FREQUENCY', '10'))
INITIAL_BALANCE = float(os.getenv('INITIAL_BALANCE', '10000'))
RISK_PER_TRADE = float(os.getenv('RISK_PER_TRADE', '0.03'))
STOP_LOSS_PERCENT = float(os.getenv('STOP_LOSS_PERCENT', '0.03'))
TAKE_PROFIT_PERCENT = float(os.getenv('TAKE_PROFIT_PERCENT', '0.06'))

# Estado del bot
saldo_virtual = INITIAL_BALANCE
posicion_abierta = 0
tipo_posicion = ""
precio_entrada = 0.0
sl = 0.0
tp = 0.0
historial = f"Historial de órdenes:\n- Inicio: ${INITIAL_BALANCE:,.2f}"

# Precio actual y datos
precio_actual = 50000.0
historial_precios = [50000.0 + random.uniform(-1000, 1000) for _ in range(200)]

# Modelo de IA con online learning
modelo = None
datos_entrenamiento = []  # Para almacenar datos para online learning
trades_count = 0

# Cliente Binance
binance_client = None
if BINANCE_API_KEY and BINANCE_SECRET_KEY:
    try:
        binance_client = BinanceClient(BINANCE_API_KEY, BINANCE_SECRET_KEY)
    except Exception as e:
        print(f"Error conectando a Binance: {e}")
        binance_client = None

def cargar_datos_historicos():
    """Carga datos históricos desde archivo si existe"""
    try:
        with open('datos_historicos.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def guardar_datos_historicos():
    """Guarda datos históricos en archivo"""
    try:
        with open('datos_historicos.json', 'w') as f:
            json.dump(datos_entrenamiento, f)
    except Exception as e:
        print(f"Error guardando datos históricos: {e}")

def obtener_datos_reales_binance(symbol='BTCUSDT', interval='1h', limit=200):
    """Obtiene datos reales de Binance"""
    if not binance_client:
        return None

    try:
        klines = binance_client.get_klines(symbol=symbol, interval=interval, limit=limit)
        precios = [float(kline[4]) for kline in klines]  # Precio de cierre
        return precios
    except Exception as e:
        print(f"Error obteniendo datos de Binance: {e}")
        return None

def obtener_datos_reales_yfinance(symbol='BTC-USD', period='200d'):
    """Obtiene datos reales de Yahoo Finance"""
    try:
        data = yf.download(symbol, period=period)
        precios = data['Close'].tolist()
        return precios[-200:]  # Últimos 200 precios
    except Exception as e:
        print(f"Error obteniendo datos de Yahoo Finance: {e}")
        return None

def entrenar_modelo_inicial():
    """Entrenamiento inicial del modelo"""
    global modelo
    np.random.seed(42)
    n_samples = 5000
    precios_sim = np.random.uniform(40000, 60000, n_samples)
    df = pd.DataFrame({'close': precios_sim})

    # Calcular indicadores
    df['rsi'] = ta.momentum.RSIIndicator(df['close'], window=14).rsi()
    df['sma_20'] = ta.trend.SMAIndicator(df['close'], window=20).sma_indicator()
    df['ema_12'] = ta.trend.EMAIndicator(df['close'], window=12).ema_indicator()
    df['macd'] = ta.trend.MACD(df['close']).macd()
    df['macd_signal'] = ta.trend.MACD(df['close']).macd_signal()
    df['bollinger_hband'] = ta.volatility.BollingerBands(df['close']).bollinger_hband()
    df['bollinger_lband'] = ta.volatility.BollingerBands(df['close']).bollinger_lband()

    # Etiqueta basada en cambio futuro
    df['future_change'] = df['close'].shift(-1) - df['close']
    df['label'] = (df['future_change'] > 0).astype(int)

    df = df.dropna()

    features = ['rsi', 'sma_20', 'ema_12', 'macd', 'macd_signal', 'bollinger_hband', 'bollinger_lband']
    X = df[features]
    y = df['label']

    modelo = MLPClassifier(hidden_layer_sizes=(50, 25), max_iter=1000, random_state=42, warm_start=True)
    modelo.fit(X, y)

def actualizar_modelo_online(features, resultado):
    """Actualiza el modelo con online learning"""
    global modelo, datos_entrenamiento, trades_count

    if not ONLINE_LEARNING:
        return

    # Añadir nuevo dato
    datos_entrenamiento.append(features + [resultado])

    # Mantener solo los últimos 1000 datos
    if len(datos_entrenamiento) > 1000:
        datos_entrenamiento = datos_entrenamiento[-1000:]

    trades_count += 1

    # Actualizar modelo cada N trades
    if trades_count % MODEL_UPDATE_FREQUENCY == 0 and len(datos_entrenamiento) >= 50:
        try:
            X_new = np.array([d[:-1] for d in datos_entrenamiento])
            y_new = np.array([d[-1] for d in datos_entrenamiento])

            # Online learning con partial_fit
            modelo.partial_fit(X_new, y_new, classes=[0, 1])
            guardar_datos_historicos()
            print(f"Modelo actualizado con {len(datos_entrenamiento)} muestras")
        except Exception as e:
            print(f"Error actualizando modelo: {e}")

def calcular_indicadores(precios):
    df = pd.DataFrame({'close': precios})
    rsi = ta.momentum.RSIIndicator(df['close'], window=14).rsi().iloc[-1]
    sma_20 = ta.trend.SMAIndicator(df['close'], window=20).sma_indicator().iloc[-1]
    ema_12 = ta.trend.EMAIndicator(df['close'], window=12).ema_indicator().iloc[-1]
    macd = ta.trend.MACD(df['close']).macd().iloc[-1]
    macd_signal = ta.trend.MACD(df['close']).macd_signal().iloc[-1]
    bollinger_hband = ta.volatility.BollingerBands(df['close']).bollinger_hband().iloc[-1]
    bollinger_lband = ta.volatility.BollingerBands(df['close']).bollinger_lband().iloc[-1]
    return rsi, sma_20, ema_12, macd, macd_signal, bollinger_hband, bollinger_lband

def predecir_alza(features):
    if modelo is None:
        entrenar_modelo_inicial()
    try:
        prob = modelo.predict_proba([features])[0][1]
        return prob * 100
    except:
        return 50.0  # Default si hay error

def simular_trading(prob_alza, features):
    global saldo_virtual, posicion_abierta, tipo_posicion, precio_entrada, sl, tp, historial, precio_actual, trades_count

    if posicion_abierta == 0 and random.random() < 0.03:  # 3% chance to open position
        if prob_alza > 60:
            tipo_posicion = "LONG"
            precio_entrada = precio_actual
            sl = precio_entrada * (1 - STOP_LOSS_PERCENT)
            tp = precio_entrada * (1 + TAKE_PROFIT_PERCENT)
            posicion_abierta = 1
            historial += f"\n- {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} Abierto LONG en ${precio_entrada:.2f}"
        elif prob_alza < 40:
            tipo_posicion = "SHORT"
            precio_entrada = precio_actual
            sl = precio_entrada * (1 + STOP_LOSS_PERCENT)
            tp = precio_entrada * (1 - TAKE_PROFIT_PERCENT)
            posicion_abierta = 1
            historial += f"\n- {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} Abierto SHORT en ${precio_entrada:.2f}"

    # Simular cierre si alcanza SL o TP
    if posicion_abierta == 1:
        resultado = None
        if tipo_posicion == "LONG":
            if precio_actual >= tp:
                ganancia = (tp - precio_entrada) / precio_entrada * saldo_virtual * RISK_PER_TRADE
                saldo_virtual += ganancia
                historial += f"\n- {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} Cerrado LONG en ${tp:.2f}, Ganancia: ${ganancia:.2f}"
                resultado = 1  # Éxito
                posicion_abierta = 0
            elif precio_actual <= sl:
                perdida = (precio_entrada - sl) / precio_entrada * saldo_virtual * RISK_PER_TRADE
                saldo_virtual -= perdida
                historial += f"\n- {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} Cerrado LONG en ${sl:.2f}, Pérdida: ${perdida:.2f}"
                resultado = 0  # Fallo
                posicion_abierta = 0
        else:  # SHORT
            if precio_actual <= tp:
                ganancia = (precio_entrada - tp) / precio_entrada * saldo_virtual * RISK_PER_TRADE
                saldo_virtual += ganancia
                historial += f"\n- {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} Cerrado SHORT en ${tp:.2f}, Ganancia: ${ganancia:.2f}"
                resultado = 1  # Éxito
                posicion_abierta = 0
            elif precio_actual >= sl:
                perdida = (sl - precio_entrada) / precio_entrada * saldo_virtual * RISK_PER_TRADE
                saldo_virtual -= perdida
                historial += f"\n- {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} Cerrado SHORT en ${sl:.2f}, Pérdida: ${perdida:.2f}"
                resultado = 0  # Fallo
                posicion_abierta = 0

        # Actualizar modelo si se cerró una posición
        if resultado is not None:
            actualizar_modelo_online(features, resultado)

@app.route('/', methods=['GET'])
def get_data():
    global precio_actual, historial_precios

    temporalidad = request.args.get('temporalidad', '1h')
    modo_real = request.args.get('modo_real', 'false').lower() == 'true'
    usar_api = request.args.get('usar_api', 'false').lower() == 'true'

    # Obtener datos reales si está habilitado
    if usar_api and modo_real:
        if binance_client:
            precios_reales = obtener_datos_reales_binance()
        else:
            precios_reales = obtener_datos_reales_yfinance()

        if precios_reales and len(precios_reales) >= 50:
            historial_precios = precios_reales
            precio_actual = precios_reales[-1]
        else:
            # Fallback a simulación si no hay datos reales
            cambio = random.uniform(-300, 300)
            precio_actual += cambio
            precio_actual = max(10000, precio_actual)
            historial_precios.append(precio_actual)
            if len(historial_precios) > 200:
                historial_precios.pop(0)
    else:
        # Modo simulado
        cambio = random.uniform(-300, 300)
        precio_actual += cambio
        precio_actual = max(10000, precio_actual)
        historial_precios.append(precio_actual)
        if len(historial_precios) > 200:
            historial_precios.pop(0)

    # Calcular indicadores
    rsi, sma_20, ema_12, macd, macd_signal, bollinger_hband, bollinger_lband = calcular_indicadores(historial_precios)
    features = [rsi, sma_20, ema_12, macd, macd_signal, bollinger_hband, bollinger_lband]
    prob_alza = predecir_alza(features)

    # Simular trading
    simular_trading(prob_alza, features)

    response = {
        "precio": precio_actual,
        "rsi": rsi,
        "prob_alza": prob_alza,
        "saldo_virtual": saldo_virtual,
        "posicion_abierta": posicion_abierta,
        "tipo_posicion": tipo_posicion,
        "precio_entrada": precio_entrada,
        "sl": sl,
        "tp": tp,
        "historial": historial,
        "modo_real": modo_real,
        "usar_api": usar_api,
        "online_learning": ONLINE_LEARNING,
        "trades_count": trades_count
    }

    return jsonify(response)

@app.route('/config', methods=['GET'])
def get_config():
    """Endpoint para obtener configuración actual"""
    return jsonify({
        "binance_configured": binance_client is not None,
        "online_learning": ONLINE_LEARNING,
        "model_update_frequency": MODEL_UPDATE_FREQUENCY,
        "initial_balance": INITIAL_BALANCE,
        "risk_per_trade": RISK_PER_TRADE,
        "stop_loss_percent": STOP_LOSS_PERCENT,
        "take_profit_percent": TAKE_PROFIT_PERCENT
    })

@app.route('/reset', methods=['POST'])
def reset_bot():
    """Endpoint para reiniciar el bot"""
    global saldo_virtual, posicion_abierta, tipo_posicion, precio_entrada, sl, tp, historial, trades_count
    saldo_virtual = INITIAL_BALANCE
    posicion_abierta = 0
    tipo_posicion = ""
    precio_entrada = 0.0
    sl = 0.0
    tp = 0.0
    historial = f"Historial de órdenes:\n- Reinicio: ${INITIAL_BALANCE:,.2f}"
    trades_count = 0
    return jsonify({"message": "Bot reiniciado"})

if __name__ == '__main__':
    # Cargar datos históricos previos
    datos_entrenamiento = cargar_datos_historicos()

    # Entrenar modelo inicial
    entrenar_modelo_inicial()

    # Configurar puerto para Render
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug_mode,
            host='0.0.0.0',
            port=port)