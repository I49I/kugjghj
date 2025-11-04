from flask import Flask
from threading import Thread

app = Flask(__name__)

@app.route('/')
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Discord Bot Status</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
                margin: 0;
            }
            .container {
                text-align: center;
                background: rgba(255, 255, 255, 0.1);
                padding: 40px;
                border-radius: 20px;
                backdrop-filter: blur(10px);
            }
            h1 { margin: 0 0 20px 0; }
            .status {
                font-size: 24px;
                margin: 20px 0;
            }
            .icon {
                font-size: 60px;
                margin: 20px 0;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="icon">🐾</div>
            <h1>Bot de Monitoreo de Discord</h1>
            <div class="status">✅ Activo y funcionando 24/7</div>
            <p>Monitoreando Jobs de Roblox</p>
            <p>WebSocket: ws://0.0.0.0:1488</p>
        </div>
    </body>
    </html>
    """

@app.route('/ping')
def ping():
    return {'status': 'alive', 'message': 'Bot is running'}

def run():
    app.run(host='0.0.0.0', port=5000)

def keep_alive():
    t = Thread(target=run)
    t.daemon = True
    t.start()
    print("✅ Keep Alive servidor HTTP iniciado en puerto 5000")
