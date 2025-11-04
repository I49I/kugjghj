import asyncio
import websockets
import aiohttp
import json
import re
import os
from threading import Thread
from keep_alive import keep_alive

connected = set()
jobs_data = {}


async def handle_client(websocket):
    connected.add(websocket)
    try:
        await websocket.wait_closed()
    finally:
        connected.remove(websocket)


async def send_to_clients(data):
    if not connected:
        return
    results = await asyncio.gather(
        *[client.send(json.dumps(data)) for client in connected],
        return_exceptions=True)
    for i, result in enumerate(results):
        if isinstance(result,
                      (websockets.ConnectionClosed, ConnectionResetError)):
            connected.discard(list(connected)[i])


async def notify_job(webhook_url, jobid, job):
    async with aiohttp.ClientSession() as session:
        try:
            embed = {
                "title":
                f"🐾 Nuevo Job: {job['name']}",
                "description": (f"💰 ${job['money']}/s\n"
                                f"👥 Players: {job['players']}\n"
                                f"🆔 ID Móvil: `{jobid}`\n"
                                f"🆔 ID PC: ```{jobid}```"),
                "color":
                0xFFD700
            }
            payload = {
                "embeds": [embed],
                "components": [{
                    "type":
                    1,
                    "components": [{
                        "type":
                        2,
                        "label":
                        f"🌐 Join {job['name']}",
                        "style":
                        5,
                        "url":
                        f"https://www.roblox.com/games/109983668079237/?placeId=109983668079237&jobId={jobid}"
                    }, {
                        "type":
                        2,
                        "label":
                        f"📋 Copy ID {job['name']}",
                        "style":
                        5,
                        "url":
                        f"https://www.roblox.com/games/109983668079237/?placeId=109983668079237&jobId={jobid}"
                    }]
                }]
            }
            async with session.post(webhook_url, json=payload) as response:
                if response.status in (200, 204):
                    print(f"✅ Notificación enviada: {job['name']} ({jobid})")
                elif response.status == 429:
                    print(f"⚠️ Rate limit alcanzado pero continuando...")
                else:
                    print(
                        f"⚠️ Error al enviar notificación: {response.status}")
        except Exception as e:
            print(f"❌ Error al enviar notificación: {e}")


async def update_dashboard(webhook_url, message_id=None):
    async with aiohttp.ClientSession() as session:
        try:
            total_money = sum(
                float(job['money']) for job in jobs_data.values())
            embed = {
                "title": "🐾 Dashboard de Jobs Activos",
                "description": f"💰 Money/sec acumulado: ${total_money}",
                "color": 0xFFD700,
                "fields": []
            }
            components = []

            button_count = 0
            for jobid, job in jobs_data.items():
                embed['fields'].append({
                    "name":
                    f"{job['name']} ({job['players']})",
                    "value": (f"💰 ${job['money']}/s\n"
                              f"🆔 ID Móvil: `{jobid}`\n"
                              f"🆔 ID PC: ```{jobid}```"),
                    "inline":
                    False
                })

                if button_count < 5:
                    row = {
                        "type":
                        1,
                        "components": [{
                            "type":
                            2,
                            "label":
                            f"🌐 Join {job['name'][:20]}",
                            "style":
                            5,
                            "url":
                            f"https://www.roblox.com/games/109983668079237/?placeId=109983668079237&jobId={jobid}"
                        }, {
                            "type":
                            2,
                            "label":
                            f"📋 Copy ID",
                            "style":
                            5,
                            "url":
                            f"https://www.roblox.com/games/109983668079237/?placeId=109983668079237&jobId={jobid}"
                        }]
                    }
                    components.append(row)
                    button_count += 1

            payload = {"embeds": [embed], "components": components}

            if message_id:
                url = f"{webhook_url}/messages/{message_id}"
                async with session.patch(url, json=payload) as response:
                    if response.status in (200, 204):
                        return message_id
                    elif response.status == 429:
                        print(
                            f"⚠️ Rate limit en dashboard pero continuando...")
                        return message_id
                    else:
                        print(
                            f"⚠️ Error al actualizar dashboard: {response.status}"
                        )
                        return message_id
            else:
                url_with_wait = f"{webhook_url}?wait=true"
                async with session.post(url_with_wait,
                                        json=payload) as response:
                    if response.status == 200:
                        msg_data = await response.json()
                        new_id = msg_data.get("id")
                        print(f"📊 Dashboard creado con ID: {new_id}")
                        return new_id
                    elif response.status == 429:
                        print(
                            f"⚠️ Rate limit al crear dashboard pero continuando..."
                        )
                        return None
                    elif response.status == 204:
                        return None
        except Exception as e:
            print(f"❌ Error al actualizar dashboard: {e}")
            return message_id


async def process_message(message, webhook_url, dashboard_message_id):
    target_channel_id = 1401775181025775738
    if str(message['channel_id']) != str(target_channel_id):
        return dashboard_message_id

    if 'embeds' in message and message['embeds']:
        for embed in message['embeds']:
            if 'fields' in embed and embed['fields']:
                jobId, moneyPerSec, petName, players = None, 0, 'Unknown', 'N/A'
                for field in embed['fields']:
                    fval = field.get('value', '')
                    fname = field.get('name', '')

                    if 'Job ID' in fname:
                        jobId = fval.replace('`', '')
                    if 'Name' in fname:
                        petName = fval
                    if 'Players' in fname:
                        players = fval

                    match = re.search(r'\$(\d+\.?\d*)\s*(M|K)/s', fval)
                    if match:
                        value, unit = match.groups()
                        moneyPerSec = float(value) * (1_000_000 if unit == 'M'
                                                      else 1_000)

                if jobId and moneyPerSec > 0 and petName:
                    is_new_job = jobId not in jobs_data
                    jobs_data[jobId] = {
                        "money": str(moneyPerSec),
                        "name": petName,
                        "players": players
                    }
                    print(f"🚀 Job actualizado: {jobs_data[jobId]}")
                    await send_to_clients(jobs_data)
                    dashboard_message_id = await update_dashboard(
                        webhook_url, dashboard_message_id)
                    if is_new_job:
                        await notify_job(webhook_url, jobId, jobs_data[jobId])
    return dashboard_message_id


async def monitor_discord_channel(token, channel_id, webhook_url):
    headers = {
        'Authorization': token,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0'
    }
    dashboard_message_id = None

    async with aiohttp.ClientSession() as session:
        last_message_id = None
        while True:
            try:
                url = f"https://discord.com/api/v9/channels/{channel_id}/messages?limit=10"
                if last_message_id:
                    url += f"&after={last_message_id}"

                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        messages = await response.json()
                        for message in reversed(messages):
                            dashboard_message_id = await process_message(
                                message, webhook_url, dashboard_message_id)
                            last_message_id = message['id']
                    else:
                        print(f"⚠️ Error API Discord: {response.status}")
            except Exception as e:
                print(f"❌ Error durante polling: {e}")
            await asyncio.sleep(1)


async def main():
    discord_token = os.getenv('DISCORD_TOKEN')
    webhook_url = os.getenv('WEBHOOK_URL')

    if not discord_token:
        print(
            "❌ Error: DISCORD_TOKEN no configurado en las variables de entorno"
        )
        print(
            "Por favor, configura la variable de entorno DISCORD_TOKEN con tu token de Discord"
        )
        return

    if not webhook_url:
        print(
            "❌ Error: WEBHOOK_URL no configurado en las variables de entorno")
        print(
            "Por favor, configura la variable de entorno WEBHOOK_URL con tu webhook de Discord"
        )
        return

    channel_id = 1401775181025775738

    print("🚀 Iniciando Bot de Monitoreo de Discord...")
    print(f"📡 Canal ID: {channel_id}")
    print("🌐 Servidor Keep Alive activo en puerto 5000")

    keep_alive()

    async with websockets.serve(handle_client, "0.0.0.0", 1488):
        print("✅ WebSocket iniciado en ws://0.0.0.0:1488")
        print(
            "🔄 Conectando a Discord, dashboard en vivo + notificaciones ilimitadas..."
        )
        await monitor_discord_channel(discord_token, channel_id, webhook_url)


if __name__ == "__main__":
    asyncio.run(main())
