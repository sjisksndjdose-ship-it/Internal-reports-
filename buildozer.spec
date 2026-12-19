[app]
title = Telegram Bot Control
package.name = tgbotcontrol
package.domain = org.example
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,mp4,mov
version = 1.0.0
requirements = python3,kivy,requests,urllib3,certifi,charset-normalizer,idna,telethon,pyaes,rsa
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,ACCESS_NETWORK_STATE,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.api = 33
android.minapi = 21
android.sdk = 33
android.ndk = 25b
android.build_tools_version = 33.0.2
android.accept_sdk_license = True
android.archs = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
