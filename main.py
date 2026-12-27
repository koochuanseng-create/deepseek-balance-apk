import os
import json
import socket
import threading
import urllib.request
import urllib.error
import ssl
import html
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime

# ---------------- Config ----------------
KEY_FILE = "/storage/emulated/0/python3/Deepseek_API_key.txt"
HOST = "127.0.0.1"
PORT = 8765

ACCOUNT_ID = "KcsdeepseekAPI#1"
DEEPSEEK_URL = "https://platform.deepseek.com/"

# ---------------- Kivy & Android ----------------
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.utils import platform

Window.clearcolor = (0.96, 0.91, 0.83, 1)  # #F5E9D3

try:
    from jnius import autoclass
    _IS_ANDROID = (platform == "android")
except Exception:
    _IS_ANDROID = False


# ---------------- Android helpers ----------------
def has_storage_access():
    if not _IS_ANDROID:
        return os.access(KEY_FILE, os.R_OK)
    try:
        Environment = autoclass("android.os.Environment")
        if Environment.isExternalStorageManager():
            return True
    except Exception:
        pass
    return os.access(KEY_FILE, os.R_OK)


def open_all_files_settings():
    if not _IS_ANDROID:
        return False
    try:
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        Intent = autoclass("android.content.Intent")
        Settings = autoclass("android.provider.Settings")
        Uri = autoclass("android.net.Uri")

        activity = PythonActivity.mActivity
        pkg = activity.getPackageName()

        try:
            intent = Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION)
            intent.setData(Uri.parse("package:" + pkg))
            activity.startActivity(intent)
            return True
        except Exception:
            intent = Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION)
            activity.startActivity(intent)
            return True
    except Exception as e:
        print("Settings intent failed:", e)
        return False


def open_browser(url):
    if not _IS_ANDROID:
        return False
    try:
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        Intent = autoclass("android.content.Intent")
        Uri = autoclass("android.net.Uri")

        activity = PythonActivity.mActivity
        intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        activity.startActivity(intent)
        return True
    except Exception as e:
        print("Browser intent failed:", e)
        return False


# ---------------- Balance logic ----------------
def read_api_key():
    if not os.path.exists(KEY_FILE):
        raise FileNotFoundError(f"Key file not found:\n{KEY_FILE}")
    with open(KEY_FILE, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f.read().splitlines() if line.strip()]
    if not lines:
        raise ValueError("API key file is empty.")
    return lines[0]


def fetch_balances():
    try:
        api_key = read_api_key()
        url = "https://api.deepseek.com/user/balance"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
        }
        req = urllib.request.Request(url, headers=headers)
        try:
            import certifi
            ssl_context = ssl.create_default_context(cafile=certifi.where())
        except Exception:
            ssl_context = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=30, context=ssl_context) as response:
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
    current_time = datetime.now().strftime("%d %b %Y · %H:%M:%S")

    if not has_storage_access():
        body = f"""
        <div class="card">
            <div class="label">Storage Permission Needed</div>
            <div class="error-msg">
                Grant <b>All files access</b> so the app can read:<br>
                <code>{KEY_FILE}</code>
            </div>
            <div class="btn-row">
                <button class="grant-btn" onclick="grantAccess()">Grant All Files Access</button>
                <button class="refresh-btn" onclick="location.reload()">I Granted — Refresh</button>
            </div>
        </div>
        """
    else:
        balances, error = fetch_balances()
        if error:
            safe_error = html.escape(str(error))
            body = f"""
            <div class="card">
                <div class="label">Unable to Load Balance</div>
                <div class="error-msg">{safe_error}</div>
            </div>
            """
        else:
            body = f"""
            <div class="card">
                <div class="label">Total Available · CNY</div>
                <div class="amount">¥ {balances["CNY"]}</div>
            </div>
            <div class="card">
                <div class="label">Total Available · USD</div>
                <div class="amount">$ {balances["USD"]}</div>
            </div>
            """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>DeepSeek Balance</title>
<style>
    * {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
    html, body {{
        margin: 0; padding: 0;
        height: 100vh; height: 100dvh;
        overflow: hidden;
        background-color: #F5E9D3;
        color: #3B2A1E;
        font-family: "Segoe UI", Roboto, Arial, sans-serif;
    }}
    .screen {{
        height: 100%; width: 100%;
        padding: 16px 16px 20px 16px;
        display: flex; flex-direction: column;
        justify-content: space-between; align-items: center;
    }}
    .header {{ text-align: center; width: 100%; }}
    h1 {{
        margin: 0 0 8px 0; font-size: 26px; font-weight: 700;
        color: #5A3A22; letter-spacing: 0.5px;
    }}
    .account-badge {{
        display: inline-block;
        background-color: #EFE0C6;
        border: 1.5px solid #D9C09B;
        border-radius: 12px;
        padding: 5px 12px;
        font-size: 16px; font-weight: 600;
        color: #5E432C;
        white-space: nowrap; max-width: 100%;
    }}
    .cards {{
        width: 100%; flex: 1;
        display: flex; flex-direction: column;
        justify-content: center; gap: 14px;
    }}
    .card {{
        width: 100%;
        background-color: #FFF8EB;
        border: 2px solid #E0C9A6;
        border-radius: 24px;
        padding: 18px 16px;
        box-shadow: 0 8px 24px rgba(90, 60, 30, 0.10);
        text-align: center;
    }}
    .label {{
        font-size: 20px; font-weight: 600;
        color: #7A5C44; margin-bottom: 8px;
    }}
    .amount {{
        font-size: 48px; font-weight: 800;
        color: #2E5038; line-height: 1.1;
        word-break: break-all;
    }}
    .error-msg {{
        font-size: 16px; color: #8A2E22;
        line-height: 1.4; margin-top: 8px;
        word-break: break-all;
    }}
    code {{ font-size: 12px; }}
    .btn-row {{ margin-top: 14px; display: flex; flex-direction: column; gap: 10px; }}
    .grant-btn, .refresh-btn {{
        width: 100%; border: none; border-radius: 14px;
        padding: 12px 0; font-size: 18px; font-weight: 700;
        cursor: pointer;
    }}
    .grant-btn {{ background-color: #C97B4A; color: #FFFDF9; }}
    .refresh-btn {{ background-color: #E8D7BD; color: #5A3A22; }}
    .footer-info {{
        text-align: center; width: 100%;
        margin: 10px 0 12px 0; line-height: 1.5;
    }}
    .timestamp {{ font-size: 15px; color: #7A5C44; margin-bottom: 4px; }}
    .platform-link {{
        font-size: 15px; color: #9A5B2E;
        text-decoration: underline; font-weight: 600;
    }}
    .close-btn {{
        width: 100%; max-width: 420px;
        background-color: #C97B4A;
        color: #FFFDF9; border: none;
        border-radius: 18px;
        padding: 16px 0;
        font-size: 24px; font-weight: 700;
        box-shadow: 0 5px 14px rgba(140, 70, 30, 0.25);
        cursor: pointer;
    }}
    .close-btn:active {{ background-color: #A86238; }}
</style>
</head>
<body>
<div class="screen">
    <div class="header">
        <h1>DeepSeek Balance</h1>
        <div class="account-badge">Account ID: {ACCOUNT_ID}</div>
    </div>
    <div class="cards">{body}</div>
    <div class="footer-info">
        <div class="timestamp">Checked: {current_time}</div>
        <a class="platform-link" href="{DEEPSEEK_URL}" target="_blank">platform.deepseek.com</a>
    </div>
    <button class="close-btn" onclick="closeWindow()">Close</button>
</div>
<script>
    function grantAccess() {{
        fetch('/grant').catch(() => {{}});
        setTimeout(() => {{
            const b = document.querySelector('.grant-btn');
            if (b) b.textContent = 'Settings opened — enable All files access';
        }}, 400);
    }}
    function closeWindow() {{
        const btn = document.querySelector('.close-btn');
        btn.textContent = 'Closed';
        btn.style.backgroundColor = '#9C846B';
        fetch('/shutdown').catch(() => {{}});
        setTimeout(() => {{
            window.open('', '_self');
            window.close();
            if (!window.closed) {{
                btn.textContent = 'Done — You can go back';
            }}
        }}, 250);
    }}
</script>
</body>
</html>
"""


# ---------------- HTTP server ----------------
server_ref = None
server_started = False


class BalanceHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global server_ref

        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        if self.path == "/grant":
            Clock.schedule_once(lambda dt: open_all_files_settings(), 0)
            self.send_response(204)
            self.end_headers()
            return

        if self.path == "/shutdown":
            self.send_response(200)
            self.end_headers()
            threading.Thread(target=self._shutdown_server).start()
            return

        html = build_html().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html)))
        self.end_headers()
        self.wfile.write(html)

    def _shutdown_server(self):
        if server_ref:
            try:
                server_ref.shutdown()
            except Exception:
                pass
        threading.Timer(0.5, lambda: os._exit(0)).start()

    def log_message(self, format, *args):
        pass


def start_server_if_needed():
    global server_ref, server_started
    if server_started:
        return

    HTTPServer.allow_reuse_address = True
    try:
        server_ref = HTTPServer((HOST, PORT), BalanceHandler)
    except OSError:
        # Port already bound; reuse existing running server
        server_started = True
        return

    t = threading.Thread(target=server_ref.serve_forever, daemon=True)
    t.start()
    server_started = True


def wait_for_server(timeout_seconds=5.0):
    deadline = datetime.now().timestamp() + timeout_seconds
    while datetime.now().timestamp() < deadline:
        try:
            with socket.create_connection((HOST, PORT), timeout=0.25):
                return True
        except OSError:
            pass
        threading.Event().wait(0.1)
    return False


# ---------------- Kivy UI ----------------
class BalanceRoot(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=24, spacing=16, **kwargs)

        self.title_lbl = Label(
            text="[b]DeepSeek Balance[/b]",
            markup=True,
            font_size="26sp",
            color=(0.35, 0.23, 0.13, 1),
        )
        self.add_widget(self.title_lbl)

        self.status_lbl = Label(
            text="Starting local server...",
            font_size="16sp",
            color=(0.48, 0.36, 0.27, 1),
            halign="center",
            valign="middle",
        )
        self.status_lbl.bind(size=self._update_text_size)
        self.add_widget(self.status_lbl)

        self.open_btn = self._make_btn("Open Balance in Browser", (0.79, 0.48, 0.29, 1))
        self.open_btn.bind(on_release=self._on_open)
        self.add_widget(self.open_btn)

        self.grant_btn = self._make_btn("Grant All Files Access", (0.73, 0.62, 0.45, 1))
        self.grant_btn.bind(on_release=self._on_grant)
        self.add_widget(self.grant_btn)

        self.exit_btn = self._make_btn("Exit App", (0.61, 0.52, 0.42, 1))
        self.exit_btn.bind(on_release=self._on_exit)
        self.add_widget(self.exit_btn)

    def _update_text_size(self, instance, value):
        instance.text_size = (value[0] - 20, None)

    def _make_btn(self, text, bg):
        btn = Button(
            text=text,
            font_size="18sp",
            bold=True,
            background_normal="",
            background_color=bg,
            color=(1, 0.99, 0.97, 1),
        )
        return btn

    def _on_open(self, *args):
        url = f"http://{HOST}:{PORT}"
        self.set_status("Starting local server...")
        threading.Thread(target=self._open_when_ready, args=(url,), daemon=True).start()

    def _open_when_ready(self, url):
        if not wait_for_server(5.0):
            Clock.schedule_once(
                lambda dt: self.set_status(
                    "Local server did not start.\nTap Open Balance in Browser to retry."
                ),
                0,
            )
            return
        Clock.schedule_once(
            lambda dt: self.set_status(
                f"Server ready.\nOpening browser...\n{url}"
            ),
            0,
        )
        Clock.schedule_once(lambda dt: open_browser(url), 0.2)

    def _on_grant(self, *args):
        if open_all_files_settings():
            self.set_status("Enable 'All files access' in Settings,\nthen tap Open Balance in Browser.")
        else:
            self.set_status("Open manually:\nSettings → Apps → DeepSeek Balance → Permissions")

    def _on_exit(self, *args):
        os._exit(0)

    def set_status(self, msg):
        self.status_lbl.text = msg


class DeepSeekBalanceApp(App):
    def build(self):
        self.root_widget = BalanceRoot()
        return self.root_widget

    def on_start(self):
        Clock.schedule_once(self._init_after_ui, 0.3)

    def _init_after_ui(self, dt):
        try:
            start_server_if_needed()
            granted = has_storage_access()

            if granted and os.path.exists(KEY_FILE):
                self.root_widget.set_status(
                    f"Server ready.\nTap Open Balance in Browser.\n"
                    f"http://{HOST}:{PORT}"
                )
            elif not granted:
                self.root_widget.set_status(
                    "Permission needed to read:\n"
                    f"{KEY_FILE}\n\n"
                    "1. Tap 'Grant All Files Access'\n"
                    "2. Enable it in Settings\n"
                    "3. Tap 'Open Balance in Browser'"
                )
            else:
                self.root_widget.set_status(
                    f"Key file missing:\n{KEY_FILE}\n\n"
                    "Create this file with your API key on line 1,\n"
                    "then tap 'Open Balance in Browser'."
                )
        except Exception as e:
            self.root_widget.set_status(f"Startup error:\n{e}")

    def on_resume(self):
        # Refresh permission status when user returns from Settings/browser
        try:
            if has_storage_access():
                self.root_widget.set_status(
                    f"Storage access OK.\nServer: http://{HOST}:{PORT}\n"
                    "Tap 'Open Balance in Browser' to refresh."
                )
        except Exception:
            pass

    def on_pause(self):
        return True


if __name__ == "__main__":
    DeepSeekBalanceApp().run()
