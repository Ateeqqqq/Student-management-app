@echo off
cd /d "%~dp0"
python student_management.py
if errorlevel 1 pause
