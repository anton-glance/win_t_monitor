@echo off
echo === Temperature Monitor Build ===
echo.

echo Installing dependencies...
pip install -r requirements.txt
pip install pyinstaller
if errorlevel 1 (
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)

echo.
echo Generating app icon...
python generate_icon.py
if errorlevel 1 (
    echo ERROR: Failed to generate icon.
    pause
    exit /b 1
)

echo.
echo Building executable...
python -m PyInstaller --onefile --noconsole --name "TempMonitor" ^
    --icon=app.ico ^
    --uac-admin ^
    --add-data "config.py;." ^
    --add-data "sensor_reader.py;." ^
    --add-data "icon_renderer.py;." ^
    --add-data "tray_app.py;." ^
    --collect-all HardwareMonitor ^
    temp_monitor.py
if errorlevel 1 (
    echo ERROR: PyInstaller build failed.
    pause
    exit /b 1
)

echo.
echo ========================================
echo Build complete: dist\TempMonitor.exe
echo ========================================
pause
