# Bot de Monitoreo de Discord - Jobs de Roblox

## 📋 Descripción del Proyecto

Bot automatizado que monitorea un canal específico de Discord para rastrear Jobs activos de Roblox. El bot detecta automáticamente nuevos Jobs, envía notificaciones personalizadas vía webhook de Discord, mantiene un dashboard actualizado en tiempo real, y transmite datos a través de un servidor WebSocket.

**Estado**: ✅ Activo 24/7

## 🎯 Características Principales

1. **Monitoreo en Tiempo Real**: Rastrea continuamente mensajes del canal de Discord para detectar nuevos Jobs de Roblox
2. **Notificaciones Automáticas**: Envía notificaciones Discord con embeds personalizados cuando se detecta un nuevo Job
3. **Dashboard Actualizado**: Mantiene un mensaje de dashboard con todos los Jobs activos y estadísticas
4. **Servidor WebSocket**: Transmite datos en tiempo real a clientes conectados (puerto 1488)
5. **Keep Alive 24/7**: Servidor HTTP que mantiene el bot activo continuamente en Replit (puerto 5000)
6. **Detección Inteligente**: Extrae automáticamente información como Job ID, dinero/segundo, nombre de mascota, y jugadores

## 🏗️ Arquitectura del Proyecto

```
/
├── main.py              # Código principal del bot
├── keep_alive.py        # Servidor HTTP Flask para mantener el bot activo
├── pyproject.toml       # Configuración de dependencias Python
├── .gitignore           # Archivos ignorados por Git
└── replit.md            # Documentación del proyecto
```

### Componentes Principales

- **main.py**: Contiene toda la lógica del bot incluyendo:
  - Servidor WebSocket (puerto 1488)
  - Monitoreo de Discord API
  - Sistema de notificaciones
  - Dashboard en vivo
  - Procesamiento de mensajes

- **keep_alive.py**: Servidor Flask simple que:
  - Mantiene el Repl activo respondiendo a pings
  - Proporciona una página de estado visible
  - Expone endpoint `/ping` para verificación de salud

## 🔧 Configuración

### Variables de Entorno Requeridas

El bot requiere dos secretos configurados en Replit Secrets:

1. **DISCORD_TOKEN**: Token para acceder a la API de Discord
   - ⚠️ **ADVERTENCIA IMPORTANTE**: El uso de un token de usuario de Discord viola los Términos de Servicio de Discord y puede resultar en el baneo de tu cuenta.
   - **RECOMENDACIÓN**: Usa un token de bot oficial de Discord:
     - Crea una aplicación en https://discord.com/developers/applications
     - Crea un bot y copia su token
     - Invita el bot a tu servidor con permisos de lectura de mensajes
   - Solo si no puedes usar un bot: Abre Discord en navegador → F12 → Network → Busca "authorization" en headers
   - **RIESGO**: Usar token de usuario puede resultar en suspensión permanente de cuenta

2. **WEBHOOK_URL**: URL del webhook de Discord para enviar notificaciones
   - Formato: `https://discord.com/api/webhooks/[ID]/[TOKEN]`

### Canal Monitoreado

- **Channel ID**: `1401775181025775738` (configurado en el código)

## 🚀 Ejecución

El bot se ejecuta automáticamente mediante el workflow de Replit:

```bash
python main.py
```

### Procesos Activos

1. **Servidor HTTP Keep Alive**: Puerto 5000 (mantiene el Repl activo)
2. **Servidor WebSocket**: Puerto 1488 (transmisión de datos en tiempo real)
3. **Monitor de Discord**: Polling continuo cada 1 segundo

## 📊 Funcionamiento

### Flujo de Trabajo

1. **Polling de Discord**: El bot consulta la API de Discord cada segundo para obtener nuevos mensajes
2. **Procesamiento de Mensajes**: Extrae información de embeds usando regex:
   - Job ID
   - Dinero por segundo (convierte K/M a valores numéricos)
   - Nombre de la mascota/Job
   - Número de jugadores
3. **Detección de Nuevos Jobs**: Compara con Jobs previamente detectados
4. **Acciones**:
   - Si es nuevo: Envía notificación individual
   - Actualiza el dashboard con todos los Jobs activos
   - Transmite datos a clientes WebSocket conectados

### Formato de Notificaciones

Cada notificación incluye:
- Título con emoji y nombre del Job
- Dinero por segundo
- Cantidad de jugadores
- Job ID (formato móvil y PC)
- Botones para unirse al Job y copiar ID

## 🔄 Keep Alive / Uptime

### Servidor HTTP Interno

El bot incluye un servidor Flask que:
- Responde en `http://0.0.0.0:5000`
- Muestra página de estado con diseño visual
- Proporciona endpoint `/ping` para verificación

### Mantenimiento 24/7

Para mantener el bot activo continuamente en Replit:
- El servidor HTTP responde automáticamente a las peticiones del sistema
- Replit mantiene activo el Repl mientras el servidor esté respondiendo
- El workflow está configurado para reiniciar automáticamente si hay errores

### Opcional: Servicio Externo de Ping

Para mayor confiabilidad, puedes usar servicios como **UptimeRobot** (gratuito):
1. Crea una cuenta en uptimerobot.com
2. Agrega un nuevo monitor HTTP(S)
3. URL: La URL de tu Repl (ejemplo: `https://[tu-repl].replit.dev`)
4. Intervalo: 5 minutos
5. Esto enviará pings regulares para mantener el Repl activo

## 📝 Datos Almacenados

### En Memoria (jobs_data)

```python
{
  "job_id_hex": {
    "money": "11400000.0",
    "name": "La Cucaracha",
    "players": "**6/8**"
  }
}
```

## 🛠️ Tecnologías Utilizadas

- **Python 3.11**: Lenguaje principal
- **websockets**: Servidor WebSocket para transmisión en tiempo real
- **aiohttp**: Cliente HTTP asíncrono para Discord API
- **Flask**: Servidor web Keep Alive
- **asyncio**: Programación asíncrona

## 📈 Cambios Recientes

### 2025-10-20
- ✅ Migración de código original a estructura de proyecto Replit
- ✅ Implementación de servidor Keep Alive para uptime 24/7
- ✅ Configuración de variables de entorno para seguridad
- ✅ Corrección de manejo de respuestas HTTP 204
- ✅ Corrección de dashboard para actualizar un solo mensaje (usando ?wait=true)
- ✅ Implementación de manejo de rate limiting (429) con retry automático
- ✅ Advertencia sobre tokens de usuario vs tokens de bot (ToS Discord)
- ✅ Optimización del workflow para ejecución continua

## 🔐 Seguridad

- Credenciales almacenadas en Replit Secrets (no en código)
- `.gitignore` configurado para prevenir commits de datos sensibles
- No se registran tokens en logs

## 🚧 Limitaciones Conocidas

1. **Rate Limiting**: Discord limita la frecuencia de peticiones. El bot ahora maneja errores 429 con retry automático.
2. **Polling Interval**: Intervalo fijo de 1 segundo (puede ajustarse según necesidad)
3. **Sin Persistencia**: Los datos de Jobs y el ID del dashboard se almacenan solo en memoria (se pierden al reiniciar)
4. **Compliance**: El uso de tokens de usuario de Discord viola los ToS. Se recomienda usar un bot oficial de Discord.

## 💡 Posibles Mejoras Futuras

1. **Base de Datos**: Agregar PostgreSQL para persistir historial de Jobs
2. **Rate Limit Handling**: Implementar backoff exponencial para manejar límites de Discord
3. **Filtros Configurables**: Permitir configurar umbrales mínimos de dinero/jugadores
4. **Panel Web Admin**: Interfaz web para configurar el bot sin editar código
5. **Estadísticas**: Generar reportes de Jobs más rentables o populares
6. **Alertas Personalizadas**: Notificaciones basadas en criterios específicos del usuario

## 📞 Soporte

Si el bot deja de funcionar:
1. Verifica que las variables de entorno estén configuradas
2. Revisa los logs del workflow en la consola de Replit
3. Asegúrate de que el token de Discord siga siendo válido
4. Verifica que el webhook de Discord esté activo

## 🎨 Preferencias del Usuario

- Idioma preferido: Español
- El usuario valora la disponibilidad 24/7 del bot
- Proyecto para monitoreo automatizado de Jobs de Roblox
