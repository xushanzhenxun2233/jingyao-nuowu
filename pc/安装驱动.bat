@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 靖妖傩舞 - 安装 Android USB 驱动

net session >nul 2>&1
if not "%errorlevel%"=="0" (
  echo 正在请求管理员权限…
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)

if not exist "%~dp0drivers\usb_driver\android_winusb.inf" (
  echo 未找到驱动文件 drivers\usb_driver\android_winusb.inf
  pause
  exit /b 1
)

echo 正在安装 Google USB 驱动（Android 通用）…
echo.
pnputil /add-driver "%~dp0drivers\usb_driver\android_winusb.inf" /install
echo.
echo 安装完成。请重新插拔手机数据线，然后双击「启动-靖妖傩舞PC版.bat」。
echo 提示：Windows 10/11 通常已自带通用驱动，若手机仍识别不到，可换一根数据线或换一个 USB 口再试。
echo.
pause
