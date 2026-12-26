[app]
title = DeepSeek Balance
package.name = deepseekbalance
package.domain = org.kcs
source.dir = .
source.include_exts = py,txt
version = 1.0

requirements = python3,kivy,android,pyjnius
orientation = portrait
fullscreen = 0

android.permissions = INTERNET,ACCESS_NETWORK_STATE,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,MANAGE_EXTERNAL_STORAGE
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

android.extra_manifest_application_arguments = ./application-attributes.xml