@echo off
setlocal EnableExtensions
cd /d "%~dp0"
if errorlevel 1 (
    echo ERROR: Could not enter the build-kit folder.
    pause
    exit /b 1
)

set "LOG=%~dp0Build_Log.txt"
set "VENV_PY=%~dp0.build-venv\Scripts\python.exe"
set "APP_DIR=dist\FF8_CSR_1.69a_FinalDisc_Patcher"

> "%LOG%" echo FF8 CSR Patcher - Windows OneDir build log
>> "%LOG%" echo Started: %DATE% %TIME%
>> "%LOG%" echo Build-kit folder: %CD%
>> "%LOG%" echo.

echo ============================================================
echo FF8 CSR Patcher - Windows OneDir Build (diagnostic)
echo Company: FF8 Community
echo Version: 1.0
echo.
echo This window will remain open when the build finishes.
echo A detailed log will be saved as Build_Log.txt.
echo ============================================================
echo.

echo [1/5] Checking for 64-bit Python 3.10+...
where py >nul 2>&1
if errorlevel 1 (
    set "PY_CMD=python"
) else (
    set "PY_CMD=py -3"
)
%PY_CMD% --version >> "%LOG%" 2>&1
if errorlevel 1 goto fail_python

if exist "%VENV_PY%" goto test_existing_venv
if exist ".build-venv" (
    echo Removing an incomplete .build-venv folder...
    rmdir /s /q ".build-venv" >> "%LOG%" 2>&1
)
goto create_venv

:test_existing_venv
"%VENV_PY%" -c "import sys,struct,tkinter; assert sys.version_info >= (3,10), 'Python 3.10 or newer is required'; assert struct.calcsize('P') == 8, '64-bit Python is required'; print('Existing build environment is valid') " >> "%LOG%" 2>&1
if errorlevel 1 goto recreate_venv
goto venv_ready

:recreate_venv
echo Existing .build-venv is incomplete; recreating it...
rmdir /s /q ".build-venv" >> "%LOG%" 2>&1
if exist ".build-venv" goto fail_venv

:create_venv
echo [2/5] Creating isolated build environment...
%PY_CMD% -m venv ".build-venv" >> "%LOG%" 2>&1
if errorlevel 1 goto fail_venv
if not exist "%VENV_PY%" goto fail_venv

:venv_ready
echo [3/5] Checking Python version, architecture and Tkinter...
"%VENV_PY%" -c "import sys,struct,tkinter; assert sys.version_info >= (3,10), 'Python 3.10 or newer is required'; assert struct.calcsize('P') == 8, '64-bit Python is required'; print('Python',sys.version); print('64-bit Python and Tkinter OK')" >> "%LOG%" 2>&1
if errorlevel 1 goto fail_python_config

echo [4/5] Installing PyInstaller (requires internet access)...
"%VENV_PY%" -m pip install --upgrade pip "PyInstaller>=6.0,<7" >> "%LOG%" 2>&1
if errorlevel 1 goto fail_pip

echo [5/5] Building the application (UPX disabled)...
"%VENV_PY%" -m PyInstaller --noconfirm --clean "FF8_CSR_FinalDisc_Patcher_OneDir.spec" >> "%LOG%" 2>&1
if errorlevel 1 goto fail_pyinstaller

if not exist "%APP_DIR%\FF8_CSR_1.69a_FinalDisc_Patcher.exe" goto fail_missing_exe

echo Copying release documentation...
copy /Y "README_FOR_USERS.txt" "%APP_DIR%\README.txt" >> "%LOG%" 2>&1
if errorlevel 1 goto fail_copy
copy /Y "SECURITY_AND_RELEASE_NOTES.txt" "%APP_DIR%\SECURITY_AND_RELEASE_NOTES.txt" >> "%LOG%" 2>&1
if errorlevel 1 goto fail_copy

echo Creating checksums and distribution ZIP...
"%VENV_PY%" "make_release_package.py" "%APP_DIR%" >> "%LOG%" 2>&1
if errorlevel 1 goto fail_package
if not exist "dist\FF8_CSR_Patcher_v1.0_Windows_x64.zip" goto fail_package

>> "%LOG%" echo.
>> "%LOG%" echo BUILD COMPLETE
>> "%LOG%" echo Finished: %DATE% %TIME%

echo.
echo ============================================================
echo BUILD COMPLETE
echo ============================================================
echo Application folder:
echo %CD%\%APP_DIR%
echo.
echo Distribution ZIP:
echo %CD%\dist\FF8_CSR_Patcher_v1.0_Windows_x64.zip
echo.
echo Detailed log:
echo %LOG%
echo.
echo Distribute the ZIP, not the EXE by itself.
echo Users must extract it and keep the _internal folder.
echo.
pause
exit /b 0

:fail_python
set "FAIL_HINT=Python was not found. Install 64-bit Python 3.10+ and enable Tcl/Tk."
goto failure
:fail_venv
set "FAIL_HINT=Could not create .build-venv. See the log for the Python/venv error."
goto failure
:fail_python_config
set "FAIL_HINT=Python must be 64-bit, version 3.10+, and include Tcl/Tk. See the log."
goto failure
:fail_pip
set "FAIL_HINT=PyInstaller installation failed. Check internet access, proxy/firewall, and the pip error in the log."
goto failure
:fail_pyinstaller
set "FAIL_HINT=PyInstaller failed while building. Review the complete PyInstaller output in Build_Log.txt."
goto failure
:fail_missing_exe
set "FAIL_HINT=PyInstaller returned, but the expected EXE was not created. Review the log."
goto failure
:fail_copy
set "FAIL_HINT=Could not copy the release documentation. Check folder permissions and the log."
goto failure
:fail_package
set "FAIL_HINT=Could not create the release ZIP/checksum manifest. Review the log."
goto failure

:failure
>> "%LOG%" echo.
>> "%LOG%" echo BUILD FAILED: %FAIL_HINT%
>> "%LOG%" echo Finished: %DATE% %TIME%
echo.
echo ============================================================
echo BUILD FAILED
echo %FAIL_HINT%
echo ============================================================
echo.
echo Detailed build log follows:
echo ------------------------------------------------------------
type "%LOG%"
echo ------------------------------------------------------------
echo.
echo Please send Build_Log.txt so the exact failure can be diagnosed.
echo The log is saved beside this BAT file.
echo.
pause
exit /b 1
