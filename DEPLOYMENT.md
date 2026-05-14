# Guía de Deployment - i trading en Render

## Prerrequisitos

1. **Cuenta en Render**: Crear cuenta en https://render.com
2. **Cuenta en GitHub**: Conectar tu repositorio de GitHub con Render
3. **APIs (Opcional)**: Keys de Binance si deseas usar datos reales

## Paso 1: Preparar tu Repositorio GitHub

1. Asegúrate de que tu repositorio contiene:
   - `server.py` - Backend del bot
   - `main.py` - Frontend (Flet)
   - `requirements.txt` - Dependencias
   - `render.yaml` - Configuración de Render
   - `.env` - Variables de entorno (NO subir este archivo a GitHub)

2. Crear `.gitignore` con:
```
.env
__pycache__/
*.pyc
.DS_Store
venv/
```

3. Hacer push del código a GitHub:
```bash
git add .
git commit -m "Preparar para deployment a Render"
git push origin main
```

## Paso 2: Crear Web Service en Render

1. **Ir a Render Dashboard**: https://dashboard.render.com

2. **Crear nuevo Web Service**:
   - Click en "New +" → "Web Service"
   - Conectar con GitHub (si no está conectado)
   - Seleccionar el repositorio `ia-bot-trade`
   - Configurar:
     - **Name**: `i-trading-bot`
     - **Environment**: `Python 3`
     - **Region**: Seleccionar la más cercana
     - **Plan**: `Free` (para probar) o `Paid` (para producción)

3. **Build Command**:
```bash
pip install -r requirements.txt
```

4. **Start Command**:
```bash
gunicorn --workers 1 --timeout 60 --bind 0.0.0.0:$PORT server:app
```

## Paso 3: Configurar Variables de Entorno

1. En la página del Web Service, ir a **"Environment"**

2. Agregar las siguientes variables de entorno:

```
FLASK_DEBUG=false
ONLINE_LEARNING=true
MODEL_UPDATE_FREQUENCY=10
INITIAL_BALANCE=10000
RISK_PER_TRADE=0.03
STOP_LOSS_PERCENT=0.03
TAKE_PROFIT_PERCENT=0.06
BINANCE_API_KEY=your_key_here
BINANCE_SECRET_KEY=your_secret_here
```

**Importante**: 
- `BINANCE_API_KEY` y `BINANCE_SECRET_KEY` son opcionales
- Si no agregas estas keys, el bot funcionará en modo simulado
- Mantén tus keys seguras (Render las cifra automáticamente)

## Paso 4: Acceder a tu Bot

Una vez que el deployment está completo:

1. Tu bot estará disponible en: `https://i-trading-bot.onrender.com`

2. Para ver los logs en tiempo real:
   - Dashboard de Render → Tu Web Service → "Logs"

3. Para acceder a la API:
   - GET: `https://i-trading-bot.onrender.com/` - Obtener estado actual
   - POST: `https://i-trading-bot.onrender.com/reset` - Reiniciar bot

## Paso 5: Conectar el Frontend (Flet)

En el archivo `main.py`, cambiar la URL de conexión:

```python
# Cambiar esto:
URL_NUBE = "http://127.0.0.1:5000"

# Por esto:
URL_NUBE = "https://i-trading-bot.onrender.com"
```

Luego ejecutar el frontend localmente:
```bash
python main.py
```

## Troubleshooting

### El Bot no inicia

**Problema**: Error en los logs de Render
**Solución**:
1. Verificar que `requirements.txt` está completo
2. Revisar variables de entorno en Render
3. Ver los logs para errores específicos

### Tiempo de espera excedido

**Problema**: Error "504 Gateway Timeout"
**Solución**:
1. El bot tarda en entrenar el modelo al inicio
2. Aumentar el timeout en render.yaml
3. Esperar 2-3 minutos para que se complete

### Variables de entorno no cargadas

**Problema**: El bot usa valores por defecto
**Solución**:
1. Ir a Environment en Render
2. Verificar que las variables están correctamente escritas
3. Hacer un "Manual Deploy" después de agregarlas

### API Keys no funcionan

**Problema**: Error de autenticación con Binance
**Solución**:
1. Verificar que las keys son correctas
2. Asegurarse de que Binance API está habilitada en tu cuenta
3. Si no usas APIs, dejar los campos vacíos

## Monitoreo

1. **Ver logs en tiempo real**:
   - Dashboard Render → Logs

2. **Estadísticas**:
   - Dashboard Render → Analytics

3. **Reiniciar el bot**:
   - Dashboard Render → Manual Deploy

## Costos

- **Plan Free**: 
  - 750 horas/mes (suficiente para 24/7)
  - Se suspende después de 15 minutos de inactividad
  - Perfecto para pruebas

- **Plan Paid**:
  - Siempre activo
  - Mejor rendimiento
  - Recomendado para producción

## Siguiente Paso: Monitoreo

Una vez deployado, puedes:

1. **Monitorear el bot**:
   ```bash
   curl https://i-trading-bot.onrender.com/
   ```

2. **Ver historial de trades**:
   - La respuesta JSON incluye todo el historial

3. **Reiniciar si es necesario**:
   ```bash
   curl -X POST https://i-trading-bot.onrender.com/reset
   ```

## Recursos Útiles

- [Documentación de Render](https://render.com/docs)
- [Documentación de Flask](https://flask.palletsprojects.com)
- [Documentación de Gunicorn](https://gunicorn.org)
- [Binance API Documentation](https://binance-docs.github.io/apidocs)

---

**¡Tu bot está listo para producción!** 🚀
