"""
DeepSeek Balance Checker — Kivy Android app.

Uses only Python standard library (urllib) for HTTP so the APK stays small
and the build is reliable. HTTPS trust is provided by certifi.
"""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.metrics import dp

import json
import ssl
import threading
import urllib.request
import urllib.error

API_URL = "https://api.deepseek.com/user/balance"


def _ssl_context():
    ctx = ssl.create_default_context()
    try:
        import certifi
        ctx.load_verify_locations(cafile=certifi.where())
    except Exception:
        pass
    return ctx


class BalanceApp(App):
    def build(self):
        self.title = "DeepSeek Balance"
        Window.clearcolor = (0.05, 0.06, 0.08, 1)

        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))

        header = Label(
            text="[b]DeepSeek Balance Checker[/b]",
            markup=True,
            font_size="20sp",
            size_hint_y=None,
            height=dp(40),
            color=(0.9, 0.95, 1, 1),
        )
        root.add_widget(header)

        self.key_input = TextInput(
            hint_text="Enter your DeepSeek API key (sk-...)",
            multiline=False,
            password=True,
            size_hint_y=None,
            height=dp(48),
            padding=[dp(8), dp(12), dp(8), dp(12)],
        )
        root.add_widget(self.key_input)

        check_btn = Button(
            text="Check Balance",
            size_hint_y=None,
            height=dp(48),
            background_color=(0.2, 0.5, 1, 1),
        )
        check_btn.bind(on_release=self.check_balance)
        root.add_widget(check_btn)

        scroll = ScrollView(size_hint=(1, 1))
        self.output = Label(
            text="Enter your API key and tap 'Check Balance'.",
            size_hint_y=None,
            halign="left",
            valign="top",
            color=(0.85, 0.9, 1, 1),
            padding=[dp(8), dp(8), dp(8), dp(8)],
            text_size=(Window.width - dp(48), None),
        )
        self.output.bind(
            texture_size=lambda inst, val: setattr(inst, "height", val[1] + dp(16))
        )
        Window.bind(size=self._update_text_width)
        scroll.add_widget(self.output)
        root.add_widget(scroll)

        return root

    def _update_text_width(self, *_):
        self.output.text_size = (Window.width - dp(48), None)

    def _set_text(self, text):
        Clock.schedule_once(lambda *_: setattr(self.output, "text", text))

    def check_balance(self, *_):
        api_key = self.key_input.text.strip()
        if not api_key:
            self.output.text = "Please enter your API key."
            return
        self.output.text = "Checking balance..."
        threading.Thread(
            target=self._fetch_balance, args=(api_key,), daemon=True
        ).start()

    def _fetch_balance(self, api_key):
        try:
            req = urllib.request.Request(
                API_URL,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Accept": "application/json",
                },
            )
            with urllib.request.urlopen(
                req, timeout=15, context=_ssl_context()
            ) as resp:
                data = json.loads(resp.read().decode("utf-8"))

            is_available = bool(data.get("is_available", False))
            balances = data.get("balance_infos") or []

            if not balances:
                text = (
                    f"API reachable.\n"
                    f"Account available: {'yes' if is_available else 'no'}\n"
                    f"No balance records returned."
                )
            else:
                lines = [f"Account available: {'yes' if is_available else 'no'}"]
                for b in balances:
                    lines.append(
                        "\n"
                        f"Currency:    {b.get('currency', '?')}\n"
                        f"Total:       {b.get('total_balance', '?')}\n"
                        f"Granted:     {b.get('granted_balance', '?')}\n"
                        f"Topped up:   {b.get('topped_up_balance', '?')}"
                    )
                text = "\n".join(lines)

            self._set_text(text)

        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", errors="ignore")
            except Exception:
                pass
            self._set_text(f"HTTP {e.code}: {body or e.reason}")
        except urllib.error.URLError as e:
            self._set_text(f"Network error: {e.reason}")
        except Exception as e:
            self._set_text(f"Error: {e}")


if __name__ == "__main__":
    BalanceApp().run()
