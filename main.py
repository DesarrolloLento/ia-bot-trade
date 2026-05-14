import flet as ft
import requests
import os

# URL del servidor - puede ser configurada por variable de entorno
# Para desarrollo local: http://127.0.0.1:5000
# Para Render: https://tu-app.onrender.com
URL_NUBE = os.getenv('TRADING_BOT_URL', 'http://127.0.0.1:5000')

MAPA_TIEMPOS = {
    "5 Minutos": "5m",
    "15 Minutos": "15m",
    "30 Minutos": "30m",
    "1 Hora": "1h",
    "Diario": "1d"
}

def main(page: ft.Page):
    page.title = "i trading"
    page.theme_mode = ft.ThemeMode.DARK
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.scroll = ft.ScrollMode.AUTO

    txt_titulo = ft.Text("i trading", size=22, weight=ft.FontWeight.BOLD, color='blue200')
    txt_precio = ft.Text("$0.00 USDT", size=36, weight=ft.FontWeight.BOLD)
    txt_rsi = ft.Text("RSI: --", size=13, color='grey400')
    txt_balance_sim = ft.Text("Billetera Demo en la Nube: --", size=16, color='green200', weight=ft.FontWeight.BOLD)

    txt_orden_actual = ft.Text("Conectando con el servidor...", size=13, color='amber200', weight=ft.FontWeight.W_500)
    txt_historial = ft.Text("Sincronizando historial...", size=12, color='white70')

    lbl_senal = ft.Text("IA ANALIZANDO MERCADO", size=16, weight=ft.FontWeight.BOLD)
    lbl_prediccion = ft.Text("Probabilidades: --", size=13, italic=True)

    card_ia = ft.Container(
        content=ft.Column([lbl_senal, lbl_prediccion], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        margin=5, padding=12, border_radius=10, bgcolor='white10', width=340
    )

    # Nuevos controles para configuración
    switch_modo_real = ft.Switch(label="OPERAR CON DINERO REAL", value=False, label_position=ft.LabelPosition.LEFT)
    switch_usar_api = ft.Switch(label="USAR DATOS REALES DE API", value=False, label_position=ft.LabelPosition.LEFT)
    switch_online_learning = ft.Switch(label="APRENDIZAJE ONLINE ACTIVO", value=True, label_position=ft.LabelPosition.LEFT)

    # Campos para configuración de APIs
    txt_binance_api = ft.TextField(label="Binance API Key", width=300, password=True)
    txt_binance_secret = ft.TextField(label="Binance Secret Key", width=300, password=True)

    # Información del sistema
    txt_trades_count = ft.Text("Trades realizados: 0", size=12, color='blue300')
    txt_modo_actual = ft.Text("Modo: Simulado", size=12, color='orange300')

    def actualizar_desde_nube(intervalo_seleccionado):
        try:
            # Tu teléfono le pide la información al servidor de la nube por internet
            params = {
                "temporalidad": MAPA_TIEMPOS[intervalo_seleccionado],
                "modo_real": switch_modo_real.value,
                "usar_api": switch_usar_api.value
            }

            respuesta = requests.get(URL_NUBE, params=params, timeout=10).json()

            # Pintar las respuestas de la IA de la nube en la pantalla del celular
            txt_precio.value = f"${respuesta['precio']:,.2f} USDT"
            txt_rsi.value = f"RSI en Servidor: {respuesta['rsi']:.2f}"
            lbl_prediccion.value = f"Probabilidad Alza: {respuesta['prob_alza']:.1f}% | Baja: {(100-respuesta['prob_alza']):.1f}%"

            if respuesta['prob_alza'] >= 50:
                lbl_senal.value = "🟢 i trading: PREDICTOR ALCISTA"
            else:
                lbl_senal.value = "🔴 i trading: PREDICTOR BAJISTA"

            txt_balance_sim.value = f"Billetera Demo Total: ${respuesta['saldo_virtual']:,.2f} USDT"

            if respuesta['posicion_abierta'] == 1:
                txt_orden_actual.value = (
                    f"📈 ESTRATEGIA ACTIVA: {respuesta['tipo_posicion']}\n"
                    f"• Entrada: ${respuesta['precio_entrada']:.2f}\n"
                    f"• Límites actuales: SL ${respuesta['sl']:.2f} | TP ${respuesta['tp']:.2f}"
                )
            else:
                txt_orden_actual.value = "🤖 IA procesando siguiente entrada..."

            txt_historial.value = respuesta['historial']

            # Actualizar información del sistema
            txt_trades_count.value = f"Trades realizados: {respuesta.get('trades_count', 0)}"
            modo = "Real" if respuesta.get('modo_real', False) else "Simulado"
            api = " + API" if respuesta.get('usar_api', False) else ""
            online = " + Online Learning" if respuesta.get('online_learning', False) else ""
            txt_modo_actual.value = f"Modo: {modo}{api}{online}"

        except Exception as ex:
            txt_orden_actual.value = f"⚠️ Error al conectar con tu servidor en la nube. Revisa si está encendido.\nError: {str(ex)}"

        page.update()

    def cambio_temporalidad(e):
        page.update()
        actualizar_desde_nube(dropdown_tiempo.value)

    def guardar_config(e):
        # Aquí podrías enviar la configuración al servidor
        # Por ahora solo mostramos un mensaje
        page.snack_bar = ft.SnackBar(
            ft.Text("Configuración guardada localmente. Para producción, configura variables de entorno en Render."),
            bgcolor=ft.colors.GREEN
        )
        page.snack_bar.open = True
        page.update()

    def reiniciar_bot(e):
        try:
            respuesta = requests.post(f"{URL_NUBE}/reset", timeout=10)
            if respuesta.status_code == 200:
                page.snack_bar = ft.SnackBar(
                    ft.Text("Bot reiniciado exitosamente!"),
                    bgcolor=ft.colors.GREEN
                )
            else:
                page.snack_bar = ft.SnackBar(
                    ft.Text("Error al reiniciar el bot."),
                    bgcolor=ft.colors.RED
                )
        except Exception as ex:
            page.snack_bar = ft.SnackBar(
                ft.Text(f"Error de conexión: {str(ex)}"),
                bgcolor=ft.colors.RED
            )
        page.snack_bar.open = True
        page.update()
        actualizar_desde_nube(dropdown_tiempo.value)

    dropdown_tiempo = ft.Dropdown(
        label="Sincronizar Temporalidad", value="1 Hora",
        options=[ft.dropdown.Option(t) for t in MAPA_TIEMPOS.keys()],
        width=240, on_select=cambio_temporalidad
    )

    # Botón manual para refrescar el estado del servidor desde el teléfono
    btn_refrescar = ft.ElevatedButton("Actualizar Estado Actual", on_click=lambda e: actualizar_desde_nube(dropdown_tiempo.value))
    btn_guardar_config = ft.ElevatedButton("Guardar Configuración", on_click=guardar_config)
    btn_reiniciar = ft.ElevatedButton("Reiniciar Bot", on_click=reiniciar_bot, bgcolor=ft.colors.ORANGE)

    page.add(
        ft.Divider(height=5, color='transparent'),
        txt_titulo,
        ft.Divider(height=10),

        # Controles principales
        ft.Container(
            content=ft.Column([
                ft.Text("⚙️ CONFIGURACIÓN DEL SISTEMA", size=16, weight=ft.FontWeight.BOLD, color='blue200'),
                switch_modo_real,
                switch_usar_api,
                switch_online_learning,
                ft.Divider(height=5),
                txt_binance_api,
                txt_binance_secret,
                ft.Row([btn_guardar_config, btn_reiniciar], alignment=ft.MainAxisAlignment.CENTER)
            ]),
            padding=15, bgcolor='white5', border_radius=10, width=340
        ),

        ft.Divider(height=10),

        # Controles de trading
        dropdown_tiempo,
        btn_refrescar,
        ft.Divider(height=10),

        # Información del sistema
        ft.Container(
            content=ft.Column([
                txt_modo_actual,
                txt_trades_count
            ], alignment=ft.MainAxisAlignment.CENTER),
            padding=10, bgcolor='blue900', border_radius=5, width=340
        ),

        ft.Divider(height=10),

        # Datos de precio e indicadores
        txt_precio,
        txt_rsi,
        txt_balance_sim,
        card_ia,

        ft.Divider(height=5),

        # Estado de órdenes
        ft.Container(
            content=ft.Column([
                ft.Text("📊 MONITOREO EN VIVO (SERVIDOR)", size=14, weight=ft.FontWeight.BOLD, color='blue200'),
                txt_orden_actual,
                ft.Divider(height=5, color='white24'),
                ft.Text("📋 HISTORIAL DE ÓRDENES EN NUBE", size=13, weight=ft.FontWeight.BOLD, color='green200'),
                txt_historial
            ]),
            padding=15, bgcolor='white5', border_radius=10, width=340
        )
    )

    # Primera actualización
    actualizar_desde_nube("1 Hora")

if __name__ == "__main__":
    ft.run(main)