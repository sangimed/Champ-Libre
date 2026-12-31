@echo off
rem Champs-Libre: the camera as a webcam (arguments pass through, e.g. champs-libre.bat --no-vcam).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0champs-libre.ps1" %*
rem Keep the window open after an error, so the message can be read.
if errorlevel 1 pause
