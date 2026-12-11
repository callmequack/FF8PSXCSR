@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
    py -3 "FF8_CSR_FinalDisc_Patcher.pyw"
) else (
    python "FF8_CSR_FinalDisc_Patcher.pyw"
)
if errorlevel 1 (
    echo.
    echo The patcher could not start. Install Python 3.10+ with Tcl/Tk.
    pause
)
