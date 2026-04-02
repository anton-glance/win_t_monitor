@echo off
echo === Temperature Monitor Installer ===
echo.

set EXE_NAME=TempMonitor.exe
set SOURCE=dist\%EXE_NAME%
set STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
set DESKTOP=%USERPROFILE%\Desktop

if not exist "%SOURCE%" (
    echo ERROR: %SOURCE% not found. Run build.bat first.
    pause
    exit /b 1
)

echo Copying to Startup folder (auto-launch on login)...
copy /Y "%SOURCE%" "%STARTUP%\%EXE_NAME%"

echo Copying to Desktop...
copy /Y "%SOURCE%" "%DESKTOP%\%EXE_NAME%"

echo.
echo ========================================
echo Installed successfully!
echo  - Startup: %STARTUP%\%EXE_NAME%
echo  - Desktop: %DESKTOP%\%EXE_NAME%
echo.
echo The app will auto-start on next login.
echo To run now, double-click TempMonitor.exe on your Desktop.
echo ========================================
pause
