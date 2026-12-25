@echo off
rem Champ Libre: the camera as a webcam (arguments pass through, e.g. champ-libre.bat --no-vcam).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0champ-libre.ps1" %*
rem Keep the window open after an error, so the message can be read.
if errorlevel 1 pause
