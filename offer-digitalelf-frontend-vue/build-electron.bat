@echo off
chcp 65001 > nul
set ELECTRON_MIRROR=https://npmmirror.com/mirrors/electron/
call "C:\Program Files\nodejs\npm.cmd" run electron:build
