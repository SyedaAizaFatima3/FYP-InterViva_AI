@echo off
REM One-time setup for Windows 10 (run from the project folder).
echo === Backend ===
cd backend
py -m venv venv || goto :error
call venv\Scripts\activate.bat
pip install -r requirements.txt || goto :error
if not exist .env copy .env.example .env
python manage.py migrate || goto :error
cd ..
echo === Frontend ===
cd frontend
call npm install || goto :error
if not exist .env copy .env.example .env
cd ..
echo.
echo Setup complete. Run start_backend.bat and start_frontend.bat (two separate windows).
pause
exit /b 0
:error
echo Setup failed. Read the message above.
pause
exit /b 1
