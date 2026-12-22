@echo off
title ROHIT AI - Windows Companion
where python >nul 2>nul
if errorlevel 1 (
 echo Python not found. Install Python 3 first.
 pause
 exit /b 1
)
python "%~dp0pc_companion.py"
pause
