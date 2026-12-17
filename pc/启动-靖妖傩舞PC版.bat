@echo off
chcp 65001 >nul
cd /d "%~dp0"
setlocal enabledelayedexpansion

set "PY="

call :try py -3
if not defined PY call :try python
if not defined PY call :try python3

if not defined PY (
  for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
    if not defined PY if exist "%%~D\python.exe" call :try "%%~D\python.exe"
  )
)
if not defined PY if exist "C:/Python313/python.exe" call :try "C:/Python313/python.exe"
if not defined PY if exist "C:/Python312/python.exe" call :try "C:/Python312/python.exe"
if not defined PY if exist "C:/Python311/python.exe" call :try "C:/Python311/python.exe"
if not defined PY if exist "C:/Python310/python.exe" call :try "C:/Python310/python.exe"
if not defined PY if exist "C:/Python39/python.exe" call :try "C:/Python39/python.exe"

if not defined PY (
  for /d %%D in ("%USERPROFILE%\.workbuddy-ai\binaries\python\versions\*") do (
    if not defined PY if exist "%%~D\python.exe" call :try "%%~D\python.exe"
  )
)

if not defined PY (
  echo.
  echo 未找到可用的 Python 3。
  echo 请安装 Python 3.8+（安装时勾选 Add python.exe to PATH）后重试：https://www.python.org/downloads/
  echo.
  pause
  exit /b 1
)

%PY% qingyu_pc.py %*
echo.
pause
exit /b 0

:try
"%~1" --version >nul 2>nul
if not errorlevel 1 (
  set "PY=%~1"
  if not "%~2"=="" set "PY=%~1 %~2"
)
exit /b 0
