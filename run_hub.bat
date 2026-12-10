@echo off
rem ============================================================
rem  AdvPrint Pro hub v3.5.34 - Windows starter (the REAL engine)
rem  Double-click = the hub runs in THIS window (errors stay
rem  visible). Stop it with Ctrl+C or by closing the window.
rem  The hub serves http://127.0.0.1:9235 (or the port from the
rem  ONE config file). Full check: python advprint.py doctor
rem ============================================================
cd /d "%~dp0"
set "HUBPY=%~dp0tool\windows\portable\hub\advprint.py"
title AdvPrint Pro hub 3.5.34
echo  AdvPrint Pro hub 3.5.34 - starting...
echo  Hub source : %HUBPY%
echo  Health     : http://127.0.0.1:9235/health  (after start)
echo.
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "%HUBPY%" serve %*
) else (
  python "%HUBPY%" serve %*
)
echo.
echo [!] The hub exited (code %errorlevel%). Read the message above,
echo    or run the doctor:  py -3 tool\windows\portable\hub\advprint.py doctor
pause
