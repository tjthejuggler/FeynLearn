@echo off
REM FeynLearn Startup Script for Windows
REM Activates virtual environment and starts the server

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0

REM Activate virtual environment
call "%SCRIPT_DIR%venv\Scripts\activate.bat"

REM Change to backend directory and start server
cd /d "%SCRIPT_DIR%backend"
feynlearn serve