import os
from flask import Flask, render_template_string
import requests
from bs4 import BeautifulSoup
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

def obtener_tasa_bcv():
    url = "https://www.bcv.org.ve/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers, verify=False, timeout=8)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, "html.parser")
            div_dolar = soup.find("div", id="dolar")
            if div_dolar:
                tasa_texto = div_dolar.find("strong").text.strip()
                return float(tasa_texto.replace(",", "."))
    except Exception as e:
        print(f"Error BCV: {e}")
    return None

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Monitor de Brecha Cambiaria</title>
    <style>
        body { background-color: #0f1319; color: #ffffff; font-family: 'Segoe UI', sans-serif; margin: 0; padding: 20px; display: flex; justify-content: center; align-items: center; min-height: 100vh; }
        .container { background-color: #161c24; border-radius: 16px; box-shadow: 0 8px 24px rgba(0,0,0,0.3); padding: 30px; width: 100%; max-width: 600px; text-align: center; border: 1px solid #222b36; }
        h1 { font-size: 24px; margin-bottom: 25px; }
        .grid-tasas { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 25px; }
        @media (max-width: 480px) { .grid-tasas { grid-template-columns: 1fr; } }
        .card { background-color: #212b36; padding: 15px; border-radius: 12px; border: 1px solid #2e3b4e; }
        .card-title { font-size: 13px; color: #919eab; margin-bottom: 8px; text-transform: uppercase; }
        .card-value { font-size: 26px; font-weight: bold; }
        .divider { height: 1px; background-color: #222b36; margin: 25px 0; }
        .brecha-title { font-size: 15px; color: #919eab; margin-bottom: 5px; }
        .brecha-value { font-size: 42px; font-weight: bold; }
        .btn-refresh { background-color: #212b36; color: #1890ff; border: 1px solid #1890ff; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-weight: bold; margin-top: 20px; transition: 0.3s; }
        .btn-refresh:hover { background-color: #1890ff; color: white; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Monitor de Brecha Cambiaria</h1>
        <div class="grid-tasas">
            <div class="card">
                <div class="card-title">🟢 Binance P2P (Promedio)</div>
                <div class="card-value">Bs. {{ "%.2f"|format(tasa_p2p) }}</div>
            </div>
            <div class="card">
                <div class="card-title">🏛️ Banco Central (BCV)</div>
                <div class="card-value">
                    {% if tasa_bcv %}Bs. {{ "%.2f"|format(tasa_bcv) }}{% else %}Error{% endif %}
                </div>
            </div>
        </div>
        <div class="divider"></div>
        <div class="brecha-title">Brecha Cambiaria Comercial</div>
        <div class="brecha-value" style="color: {{ '#ff4d4d' if brecha > 7.0 else '#00ff66' }}">
            {{ "%.2f"|format(brecha) }}%
        </div>
        <button class="btn-refresh" onclick="window.location.reload();">🔄 Actualizar</button>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    tasa_binance = 745.61  
    tasa_oficial = obtener_tasa_bcv()
    if tasa_oficial:
        brecha_calc = ((tasa_binance - tasa_oficial) / tasa_oficial) * 100
    else:
        brecha_calc = 0.0
    return render_template_string(HTML_TEMPLATE, tasa_p2p=tasa_binance, tasa_bcv=tasa_oficial, brecha=brecha_calc)

if __name__ == '__main__':
    puerto = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=puerto)
