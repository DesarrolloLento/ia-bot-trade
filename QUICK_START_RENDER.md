# 🚀 Inicio Rápido - Deployment en Render

## 3 Pasos Simples para Subir tu Bot a Render

### Paso 1️⃣: Preparar GitHub

```bash
# En tu terminal local, en la carpeta del proyecto
git add .
git commit -m "Listo para Render"
git push origin main
```

### Paso 2️⃣: Crear Web Service en Render

1. Ir a https://render.com (crea cuenta si no tienes)
2. Click "New +" → "Web Service"
3. Seleccionar tu repositorio `ia-bot-trade`
4. Llenar los datos:
   - **Name**: `i-trading-bot`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn --workers 1 --timeout 60 --bind 0.0.0.0:$PORT server:app`
5. Click "Create Web Service"

### Paso 3️⃣: Configurar Variables (Opcional)

En Render, ir a **Environment** y agregar si lo deseas:

```
BINANCE_API_KEY=tu_key
BINANCE_SECRET_KEY=tu_secret
ONLINE_LEARNING=true
```

**Listo!** ✅ Tu bot está online. El URL será algo como: `https://i-trading-bot.onrender.com`

---

## Conectar tu Frontend Local al Bot en Render

### Opción 1: Modificar main.py

```python
# En main.py, cambiar:
URL_NUBE = "http://127.0.0.1:5000"

# Por:
URL_NUBE = "https://i-trading-bot.onrender.com"
```

Luego:
```bash
python main.py
```

### Opción 2: Variable de Entorno (Recomendado)

```bash
# En tu terminal
export TRADING_BOT_URL="https://i-trading-bot.onrender.com"
python main.py
```

### Opción 3: Archivo .env

Crear `.env` en la carpeta local:
```
TRADING_BOT_URL=https://i-trading-bot.onrender.com
```

---

## Verificar que Todo Funciona

### Probar la API
```bash
curl https://i-trading-bot.onrender.com/
```

Deberías ver una respuesta JSON con el estado del bot.

### Ver Logs en Render
1. Dashboard → Tu Web Service
2. Click en "Logs"
3. Verás todos los mensajes en tiempo real

### Reiniciar el Bot
```bash
curl -X POST https://i-trading-bot.onrender.com/reset
```

---

## Troubleshooting Rápido

| Problema | Solución |
|----------|----------|
| "504 Gateway Timeout" | El bot está cargando el modelo. Espera 2-3 min. |
| "Application failed to start" | Revisar los logs en Render |
| Las APIs no funcionan | Asegúrate de copiar las keys correctamente |
| Frontend no se conecta | Verifica que la URL sea correcta (https, no http) |

---

## Monitoreo Diario

1. **Ver estado**: https://i-trading-bot.onrender.com/
2. **Ver logs**: Dashboard de Render → Logs
3. **Reiniciar si falla**: `curl -X POST https://i-trading-bot.onrender.com/reset`

---

## Costos

- **Plan Gratis**: 750 horas/mes (suficiente para siempre activo)
- **Se suspende**: Después de 15 min. de inactividad (automático)
- **Se reactiva**: En 30 seg. cuando llega una solicitud

---

## ¡Listo! 🎉

Tu bot de trading está corriendo en la nube. ¡Monitorea tus ganancias ficticias!

Para más detalles, ver [DEPLOYMENT.md](DEPLOYMENT.md)
