[app]

# (str) Title of your application
title = Mo.dark Telethon

# (str) Package name
package.name = modarktelethon

# (str) Package domain (needed for android packaging)
package.domain = org.modark

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json

# (str) Application versioning (method 1)
version = 2.0

# (list) Application requirements
requirements = python3,kivy==2.3.0,telethon,cryptography,pyaes,rsa,idna,certifi,urllib3,charset-normalizer

# (str) Supported orientations (landscape, portrait, all)
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Permissions
android.permissions = INTERNET,ACCESS_NETWORK_STATE,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE

# (int) Target Android API, should be as high as possible.
android.api = 33

# (int) Minimum API your device will support.
android.minapi = 21

# (int) Android NDK version to use
android.ndk = 25b

# (str) Android build-tools version to use
android.build_tools_version = 33.0.2

# (bool) Accept SDK license automatically
android.accept_sdk_license = True

# (str) Android arch to build for (arm64-v8a, armeabi-v7a)
android.archs = arm64-v8a

# (bool) enables Android auto backup feature
android.allow_backup = True

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if run as root
warn_on_root = 1
