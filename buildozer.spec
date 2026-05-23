[app]

title = PyLator
package.name = pylator
package.domain = org.utpal

source.dir = mobile_version
source.include_exts = py,kv,ttf,ttc
source.exclude_dirs = __pycache__

version = 1.0

requirements = python3,kivy,googletrans==4.0.0rc1,gTTS,certifi,charset-normalizer,idna,requests,urllib3

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 35
android.minapi = 24
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True

[buildozer]

log_level = 2
warn_on_root = 0
