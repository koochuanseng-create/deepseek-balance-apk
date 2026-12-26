[app]

# Application metadata
title = DeepSeek Balance
package.name = deepseekbalance
package.domain = org.deepseekbalance

# Source
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf,txt
source.exclude_dirs = tests,bin,.buildozer,.git,__pycache__,venv,env,.github

version = 1.0.0

# Requirements — keep minimal. stdlib urllib is used for HTTP, so no
# requests/urllib3 needed. certifi ensures HTTPS works on Android.
requirements = python3,kivy==2.3.0,certifi

# UI
orientation = portrait
fullscreen = 0

# Android SDK / NDK
android.api = 33
android.minapi = 21
android.ndk = 25b
android.ndk_api = 21
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

# Permissions
android.permissions = INTERNET

# Misc
android.allow_backup = True
android.add_src =
android.add_assets =
android.add_jars =

# Logcat filters
android.logcat_filters = *:S python:D

# python-for-android
p4a.branch = develop
p4a.local_recipes =

[buildozer]
log_level = 2
warn_on_root = 1
