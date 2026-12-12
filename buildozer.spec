[app]
title = Helicopter Shoot
package.name = choppershoot
package.domain = org.jude
source.dir = .
source.include_exts = py,png,jpg,ogg,wav,mp3,ttf,json,txt
source.include_patterns = assets/*,levels/*
source.exclude_dirs = build,bin,.git,.github,__pycache__
version = 0.1
requirements = python3,pygame
orientation = landscape
fullscreen = 1
android.archs = arm64-v8a
android.api = 33
android.minapi = 24
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1