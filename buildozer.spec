[app]
title = Fares Gomea
package.name = faresgomea
package.domain = com.fares
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,json,otf
source.include_patterns = assets/*,assets/fonts/*
version = 1.0
requirements = python3,kivy==2.3.0,kivymd==1.2.0,pillow,requests,urllib3,certifi,chardet,idna,pyjnius
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,ACCESS_NETWORK_STATE,BROWSER
android.api = 33
android.minapi = 23
android.archs = arm64-v8a
android.allow_backup = True
android.release_artifact = apk
android.debug_artifact = apk
presplash.filename = %(source.dir)s/assets/splash.png
icon.filename = %(source.dir)s/assets/icon.png
android.apptheme = "@android:style/Theme.NoTitleBar"