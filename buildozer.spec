[app]

title = Erald Bot
package.name = qwenchat
package.domain = org.offlineai
version = 1.0

source.dir = .
# gguf: the model the GitHub workflow downloads into models/ is packed into the APK
source.include_exts = py,png,jpg,kv,json,gguf
# Build inputs that must NOT end up inside the APK's Python files
source.exclude_dirs = android_src,res_widget,native,tools,libs,model-cache,.github,.git,bin,.buildozer,tests,__pycache__
# Big models (Qwen3 14B is ~9 GB) are copied to the phone, never packed into the APK - even if one is sitting in
# models/ on the build machine (see models/README.md)
source.exclude_patterns = models/*14B*,models/*14b*

# python-for-android recipes. "android" + "pyjnius" give access to Android APIs (storage folders,
# native library dir). certifi: CA certificates for HTTPS model downloads. llama.cpp is NOT a requirement here: it is built separately with the NDK
# (native/build_android.sh) and added below as a prebuilt .so.
requirements = python3,kivy,pyjnius,android,certifi,pypdf==6.14.2

orientation = portrait
fullscreen = 0
android.presplash_color = #075E54
# App icon (launcher, 512x512) and the start screen shown while the app loads (800x800).
# Both are drawn by tools/make_logo.py.
icon.filename = %(source.dir)s/assets/icon.png
presplash.filename = %(source.dir)s/assets/presplash.png

# INTERNET is used only by the Models menu, to download a model once. Chatting is fully offline.
# Models are stored in Android/data/org.offlineai.qwenchat/files (no storage permission needed).
android.permissions = INTERNET
# Lets the app find Android's text-to-speech engine and speech recognizer (see the file)
android.extra_manifest_xml = ./tools/manifest_queries.xml

# Home screen widget: Java provider, its resources, and a hook that adds it to the manifest
android.add_src = android_src
android.add_resources = res_widget
p4a.hook = tools/p4a_hook.py

# Attachments: on-device text recognition for images and scanned PDFs (model is inside the APK)
android.gradle_dependencies = com.google.mlkit:text-recognition:16.0.1
android.enable_androidx = True

# ---- Android SDK / NDK ---------------------------------------------------------------------------
android.api = 35
# Android 9+. Must match ANDROID_PLATFORM (android-28) used to compile libchatbridge.so
android.minapi = 28
android.ndk_api = 28
# NDK used by python-for-android. The GitHub workflow downloads NDK r28c once, compiles llama.cpp with
# it, and points buildozer at the same folder through the APP_ANDROID_NDK_PATH environment variable.
android.ndk = 28c
android.accept_sdk_license = True

# 64-bit ARM only: the Helio G85 is arm64, and llama.cpp needs 64-bit for models this size
android.archs = arm64-v8a

# ---- llama.cpp --------------------------------------------------------------------------------------
# libchatbridge.so = llama.cpp + native/chat_bridge.cpp, cross-compiled for arm64-v8a with the NDK by
# native/build_android.sh (run it BEFORE buildozer; the workflow does). It is copied into the APK's
# native library folder (lib/arm64-v8a/), where main.py loads it with ctypes.
android.add_libs_arm64_v8a = libs/arm64-v8a/*.so

android.allow_backup = False
android.debug_artifact = apk
android.release_artifact = apk

# Pinned python-for-android release (Python 3.14, Kivy 2.3.1, recommends NDK r28c)
p4a.branch = v2026.05.09


[buildozer]
log_level = 2
warn_on_root = 1
