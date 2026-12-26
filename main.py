from kivy.app import App
from kivy.clock import Clock
from kivy.uix.label import Label
from kivy.core.window import Window
from android import mActivity
from jnius import autoclass
import threading
import balance_core

WebView = autoclass("android.webkit.WebView")
WebViewClient = autoclass("android.webkit.WebViewClient")
ViewGroup = autoclass("android.view.ViewGroup")
LayoutParams = autoclass("android.view.ViewGroup$LayoutParams")
Environment = autoclass("android.os.Environment")
Settings = autoclass("android.provider.Settings")
Uri = autoclass("android.net.Uri")
Intent = autoclass("android.content.Intent")


class BalanceApp(App):
    def build(self):
        Window.clearcolor = (0.96, 0.91, 0.83, 1)
        return Label(
            text="Loading DeepSeek Balance...",
            color=(0.23, 0.16, 0.12, 1),
            font_size="26sp",
        )

    def on_start(self):
        threading.Thread(target=balance_core.start_server, daemon=True).start()
        Clock.schedule_once(self.check_storage_permission, 0.5)
        Clock.schedule_once(self.show_webview, 1.5)

    def check_storage_permission(self, dt):
        try:
            if not Environment.isExternalStorageManager():
                pkg = mActivity.getPackageName()
                uri = Uri.parse("package:" + pkg)
                try:
                    intent = Intent(
                        Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION, uri
                    )
                except Exception:
                    intent = Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION)
                mActivity.startActivity(intent)
        except Exception as e:
            print("Permission check error:", e)

    def show_webview(self, dt):
        if hasattr(self, "webview") and self.webview:
            return
        url = f"http://{balance_core.HOST}:{balance_core.PORT}"
        self.webview = WebView(mActivity)
        settings = self.webview.getSettings()
        settings.setJavaScriptEnabled(True)
        settings.setDomStorageEnabled(True)
        settings.setUseWideViewPort(True)
        settings.setLoadWithOverviewMode(True)
        self.webview.setWebViewClient(WebViewClient())
        params = LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT,
            ViewGroup.LayoutParams.MATCH_PARENT,
        )
        mActivity.addContentView(self.webview, params)
        self.webview.loadUrl(url)

    def on_resume(self):
        # Reload balance page after returning from Huawei permission settings
        if hasattr(self, "webview") and self.webview:
            Clock.schedule_once(lambda dt: self.webview.reload(), 0.5)

    def on_stop(self):
        balance_core.stop_server()


if __name__ == "__main__":
    BalanceApp().run()