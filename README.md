# i trading

Bot de trading con IA que analiza y aprende, utilizando dinero ficticio para operaciones simuladas. Ahora con integración de APIs reales y aprendizaje online.

## Descripción

Este proyecto consiste en un bot de trading que utiliza inteligencia artificial avanzada (red neuronal con aprendizaje online) para predecir movimientos de precios y ejecutar operaciones. Incluye integración con APIs de exchanges como Binance y Yahoo Finance, además de una interfaz de usuario construida con Flet para monitoreo en tiempo real.

## Características

- **🤖 IA Avanzada con Aprendizaje Online**: Red neuronal que se actualiza automáticamente después de cada trade
- **📊 Indicadores Técnicos Avanzados**:
  - RSI (Relative Strength Index)
  - SMA (Simple Moving Average)
  - EMA (Exponential Moving Average)
  - MACD (Moving Average Convergence Divergence)
  - Bollinger Bands (Upper y Lower)
- **🔗 Integración con APIs**:
  - Binance API para datos reales de criptomonedas
  - Yahoo Finance como alternativa gratuita
  - Configuración automática de credenciales
- **💰 Trading Simulado**: Opera con dinero ficticio ($10,000 inicial)
- **🎯 Gestión de Riesgos**: Stop Loss y Take Profit automáticos
- **📱 Interfaz Web**: Monitoreo en tiempo real desde cualquier dispositivo
- **☁️ Ready for Cloud**: Optimizado para deployment en Render, Heroku, etc.

## Estructura del Proyecto

- `main.py`: Interfaz de usuario del cliente (Flet)
- `server.py`: Servidor Flask con IA y APIs
- `requirements.txt`: Dependencias del proyecto
- `.env`: Configuración de APIs y parámetros (NO subir a git)
- `render.yaml`: Configuración para deployment en Render

## Instalación y Configuración

### 1. Clonar y instalar dependencias
```bash
git clone <tu-repo>
cd ia-bot-trade
pip install -r requirements.txt
```

### 2. Configurar APIs (Opcional pero recomendado)

Crea un archivo `.env` en la raíz del proyecto:

```env
# APIs de Binance (obtén tus claves en https://www.binance.com/)
BINANCE_API_KEY=tu_api_key_aqui
BINANCE_SECRET_KEY=tu_secret_key_aqui

# Configuración del modelo
ONLINE_LEARNING=true
MODEL_UPDATE_FREQUENCY=10

# Configuración de trading
INITIAL_BALANCE=10000
RISK_PER_TRADE=0.03
STOP_LOSS_PERCENT=0.03
TAKE_PROFIT_PERCENT=0.06

# Configuración del servidor
FLASK_ENV=development
FLASK_DEBUG=true
```

### 3. Ejecutar localmente

**Servidor:**
```bash
python server.py
```

**Interfaz (en otra terminal):**
```bash
python main.py
```

## Deployment en Render

### 1. Preparar el proyecto
- Asegúrate de que `.env` NO esté en el repositorio (está en .gitignore)
- El proyecto está configurado para usar variables de entorno de Render

### 2. Crear servicio en Render
1. Ve a [Render](https://render.com) y crea una nueva cuenta
2. Conecta tu repositorio de GitHub
3. Crea un nuevo **Web Service**
4. Configura:
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python server.py`

### 3. Configurar Variables de Entorno en Render
En la configuración de tu servicio, añade estas variables de entorno:

```
BINANCE_API_KEY=tu_api_key_real
BINANCE_SECRET_KEY=tu_secret_key_real
ONLINE_LEARNING=true
MODEL_UPDATE_FREQUENCY=10
INITIAL_BALANCE=10000
RISK_PER_TRADE=0.03
STOP_LOSS_PERCENT=0.03
TAKE_PROFIT_PERCENT=0.06
FLASK_ENV=production
FLASK_DEBUG=false
PORT=10000
```

### 4. Deploy
- Render detectará automáticamente los cambios en tu repo
- Tu bot estará disponible en la URL que Render te proporcione
- Actualiza `URL_NUBE` en `main.py` con tu URL de Render

## Uso

### Modos de Operación

1. **Simulado**: Usa datos generados aleatoriamente
2. **API Real**: Obtiene datos reales de Yahoo Finance (gratuito)
3. **Binance**: Datos en tiempo real de Binance (requiere API keys)

### Controles de la Interfaz

- **OPERAR CON DINERO REAL**: Cambia entre simulación y trading real
- **USAR DATOS REALES DE API**: Activa obtención de datos de APIs
- **APRENDIZAJE ONLINE ACTIVO**: Permite que el modelo aprenda de trades
- **Reiniciar Bot**: Resetea el saldo y historial

### Endpoints de la API

- `GET /`: Obtiene estado actual del bot
- `GET /config`: Obtiene configuración actual
- `POST /reset`: Reinicia el bot

## Tecnologías Utilizadas

- **Flet**: Interfaz de usuario web/móvil
- **Flask**: Servidor backend
- **Scikit-learn**: Red neuronal con aprendizaje online
- **TA Library**: Indicadores técnicos
- **Binance API**: Datos de criptomonedas
- **Yahoo Finance**: Datos alternativos gratuitos
- **python-dotenv**: Gestión de configuración

## Seguridad

- Las claves API se almacenan en variables de entorno
- Nunca subas `.env` a control de versiones
- Usa HTTPS en producción
- Implementa rate limiting para las APIs

## Próximos Pasos

- [ ] Añadir más indicadores técnicos (Stochastic, Williams %R)
- [ ] Implementar backtesting con datos históricos
- [ ] Añadir notificaciones push
- [ ] Crear dashboard avanzado
- [ ] Optimizar hiperparámetros automáticamente
- [ ] Integrar múltiples exchanges

## Soporte

Si tienes problemas:
1. Verifica que las dependencias estén instaladas
2. Comprueba las variables de entorno
3. Revisa los logs del servidor
4. Asegúrate de que las APIs de Binance estén activas

## Licencia

Este proyecto es para fines educativos. No uses dinero real sin entender completamente los riesgos del trading.
- Implementar aprendizaje en línea (online learning)
- Añadir backtesting con datos históricos
- Optimizar parámetros del modelo
