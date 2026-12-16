@echo off
setlocal
cd /d "%~dp0"
set "PYTHONHOME="
set "PYTHONPATH="
set "QT_PLUGIN_PATH="
set "QT_QPA_PLATFORM_PLUGIN_PATH="
set "PYTHONNOUSERSITE=1"
call "_internal\setenv.bat"
set "QT_QPA_PLATFORM_PLUGIN_PATH=%PYTHON_LIB_PATH%\PyQt5\Qt5\plugins\platforms"
if not exist "%TEMP%" mkdir "%TEMP%"
if not exist "%USERPROFILE%" mkdir "%USERPROFILE%"
cd /d "%~dp0_internal\DeepFaceLab"
"..\python_common\python.exe" -m classic_gui --classic
if errorlevel 1 pause
endlocal
