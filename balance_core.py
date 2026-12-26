import os
import json
import urllib.request
import urllib.error
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime

HOST = "127.0.0.1"
PORT = 8765

ACCOUNT_ID = "KcsdeepseekAPI#1"
DEEPSEEK_URL = "https://platform.deepseek.com/"

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
KEY_CANDIDATES = [
    "/storage/emulated/0/python3/Deepseek_API_key.txt",
    "/storage/emulated/0/python3/Deepseek-API-key.txt",
    "/sdcard/python3/Deepseek_API_key.txt",
    "/sdcard/python3/Deepseek-API-key.txt",
    os.path.join(SCRIPT_DIR, "Deepseek_API_key.txt"),
    os.path.join(SCRIPT_DIR, "Deepseek-API-key.txt"),
]


def read_api_key():
    for path in KEY_CANDIDATES:
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                lines = [line.strip() for line in f.read().splitlines() if line.strip()]
            if lines:
                return lines[0]
    raise FileNotFoundError(
        "Deepseek_API_key.txt not found. Ensure it is in /storage/emulated/0/python3/ "
        "and grant All files access to this app."
    )


def fetch_balances():
    try:
        api_key = read_api_key()
        url = "https://api.deepseek.com/user/balance"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
        }
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))

        balances = {"CNY": "0.00", "USD": "0.00"}
        for info in data.get("balance_infos", []):
            cur = info.get("currency", "").upper()
            if cur in balances:
                balances[cur] = info.get("total_balance", "0.00")

        return balances, None

    except urllib.error.HTTPError as e:
        return None, f"HTTP Error {e.code}: {e.reason}"
    except urllib.error.URLError as e:
        return None, f"Network Error: {e.reason}"
    except Exception as e:
        return None, str(e)


def build_html():
    balances, error = fetch_balances()
    current_time = datetime.now().strftime("%d %b %Y · %H:%M:%S")

    if error:
        body = f"""
        <div class="card">
            <div class="label">Unable to Load Balance</div>
            <div class="error-msg">{error}</div>
        </div>
        """
    else:
        cny = balances["CNY"]
        usd = balances["USD"]
        body = f"""
        <div class="card">
            <div class="label">Total Available · CNY</div>
            <div class="amount">¥ {cny}</div>
        </div>
        <div class="card">
            <div class="label">Total Available · USD</div>
            <div class="amount">$ {usd}</div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>DeepSeek Balance</title>
<style>
    * {{
        box-sizing: border-box;
        -webkit-tap-highlight-color: transparent;
    }}
    html, body {{
        margin: 0;
        padding: 0;
        height: 100vh;
        height: 100dvh;
        overflow: hidden;
        background-color: #F5E9D3;
        color: #3B2A1E;
        font-family: "Segoe UI", Roboto, Arial, sans-serif;
    }}
    .screen {{
        height: 100%;
        width: 100%;
        padding: 20px 18px 28px 18px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        align-items: center;
    }}
    .header {{
        text-align: center;
        width: 100%;
    }}
    h1 {{
        margin: 0 0 8px 0;
        font-size: 26px;
        font-weight: 700;
        color: #5A3A22;
        letter-spacing: 0.5px;
    }}
    .account-badge {{
        display: inline-block;
        background-color: #EFE0C6;
        border: 1.5px solid #D9C09B;
        border-radius: 12px;
        padding: 5px 12px;
        font-size: 16px;
        font-weight: 600;
        color: #5E432C;
        white-space: nowrap;
        max-width: 100%;
    }}
    .cards {{
        width: 100%;
        flex: 1;
        display: flex;
        flex-direction: column;
        justify-content: center;
        gap: 16px;
    }}
    .card {{
        width: 100%;
        background-color: #FFF8EB;
        border: 2px solid #E0C9A6;
        border-radius: 24px;
        padding: 22px 16px;
        box-shadow: 0 8px 24px rgba(90, 60, 30, 0.10);
        text-align: center;
    }}
    .label {{
        font-size: 20px;
        font-weight: 600;
        color: #7A5C44;
        margin-bottom: 8px;
    }}
    .amount {{
        font-size: 48px;
        font-weight: 800;
        color: #2E5038;
        line-height: 1.1;
        word-break: break-all;
    }}
    .error-msg {{
        font-size: 20px;
        color: #8A2E22;
        line-height: 1.4;
        margin-top: 8px;
        word-break: break-word;
    }}
    .footer-info {{
        text-align: center;
        width: 100%;
        margin: 14px 0 6px 0;
        line-height: 1.6;
    }}
    .timestamp {{
        font-size: 15px;
        color: #7A5C44;
        margin-bottom: 4px;
    }}
    .platform-link {{
        font-size: 15px;
        color: #9A5B2E;
        text-decoration: underline;
        font-weight: 600;
    }}
</style>
</head>
<body>
<div class="screen">
    <div class="header">
        <h1>DeepSeek Balance</h1>
        <div class="account-badge">Account ID: {ACCOUNT_ID}</div>
    </div>

    <div class="cards">
        {body}
    </div>

    <div class="footer-info">
        <div class="timestamp">Checked: {current_time}</div>
        <a class="platform-link" href="{DEEPSEEK_URL}" target="_blank">platform.deepseek.com</a>
    </div>
</div>
</body>
</html>
"""


server_ref = None


class BalanceHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        html = build_html().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html)))
        self.end_headers()
        self.wfile.write(html)

    def log_message(self, format, *args):
        pass


def start_server():
    global server_ref
    HTTPServer.allow_reuse_address = True
    server_ref = HTTPServer((HOST, PORT), BalanceHandler)
    server_ref.serve_forever()


def stop_server():
    global server_ref
    if server_ref:
        try:
            server_ref.shutdown()
            server_ref.server_close()
        except Exception:
            pass