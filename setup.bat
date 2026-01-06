@echo off
echo ========================================
echo Interview Coach - Quick Setup Script
echo ========================================
echo.

REM Check if .env file exists
if exist .env (
    echo .env file already exists!
) else (
    echo Creating .env file...
    copy .env.example .env
    echo.
    echo IMPORTANT: Please edit the .env file and add your OpenAI API key!
    echo Get your API key from: https://platform.openai.com/api-keys
    echo.
)

echo.
echo Setup complete! To run the application:
echo   1. Make sure you've added your OPENAI_API_KEY to the .env file
echo   2. Run: .\venv\Scripts\python.exe app.py
echo   3. Open your browser to: http://localhost:5000
echo.
pause
