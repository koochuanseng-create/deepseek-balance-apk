[app]
title = DeepSeek Balance
package.name = deepseekbalance
package.domain = com.kcs
bootstrap = webview
source.dir = .
source.include_exts = py

version = 0.1

# pyjnius is needed to open Android settings + browser
requirements = python3, pyjnius

# CRITICAL: MANAGE_EXTERNAL_STORAGE allows reading /storage/emulated/0/...
android.permissions = INTERNET, ACCESS_NETWORK_STATE, MANAGE_EXTERNAL_STORAGE

android.api = 33
android.minapi = 21
android.archs = arm64-v8a
android.accept_sdk_license = True

orientation = portrait
fullscreen = 0

# Pin python-for-android to avoid moving develop branch breakage
p4a.branch = master
