@echo off
echo Starting HK Background Remover...

cd backend
call venv\Scripts\activate

echo Checking system requirements...
python check_deps.py
if %errorlevel% neq 0 (
    echo.
    echo CRITICAL ERROR: Missing dependencies.
    echo Please read the popup message or the error above.
    pause
    exit /b
)

echo Starting Server...
echo Open http://localhost:8000 in your browser.
echo Model: %RMBG_MODEL% (blank means u2netp)
python main.py
pause
