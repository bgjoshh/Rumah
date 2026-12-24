@echo off
title AI Academic Reviewer & Telegram Bot Studio
color 0b

echo =========================================================
echo       AI ACADEMIC REVIEWER & TELEGRAM BOT STUDIO
echo =========================================================
echo.
echo [1/2] Menyalakan Web Server (http://localhost:8000)...
start "AI Web Server" /min cmd /c ".\venv\Scripts\python.exe app.py"

echo [2/2] Menyalakan Bot Telegram (@akademik_cbr_cjr_bot)...
start "Telegram Bot" /min cmd /c ".\venv\Scripts\python.exe telegram_bot.py"

echo.
echo =========================================================
echo  Sistem Berhasil Dijalankan!
echo  - Web Browser: http://localhost:8000
echo  - Telegram Bot: @akademik_cbr_cjr_bot
echo =========================================================
echo.
timeout /t 2 >nul
start http://localhost:8000
exit
