@echo off
REM ============================================================
REM  AdvPrint Pro v3.5.33 - FIX-FIREWALL.bat
REM  One double-click fixes: "other PCs / phones cannot open
REM  http://<this-PC-ip>:9235/ui or /send - only this PC works".
REM
REM  Adds the inbound allow rules Windows Firewall needs:
REM    - TCP 9235 : the hub (/ui console, /send portal, extension,
REM                 IPP printer, /api) - answers on this PC's LAN IP
REM    - UDP 5353 : mDNS (the advprint.local name other devices
REM                 resolve)
REM
REM  If you changed the hub port in config.json (default 9235),
REM  edit BOTH localport=9235 lines below first.
REM
REM  HOW TO USE: double-click this file - Windows asks for admin
REM  rights (the UAC prompt), press YES. When it says OK, other
REM  devices can connect right away - no hub restart needed.
REM ============================================================
title AdvPrint Pro - firewall fix
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo Requesting administrator rights - press YES on the UAC prompt...
    powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)
echo.
echo Adding the AdvPrint Pro inbound firewall rules...
netsh advfirewall firewall delete-rule name="AdvPrint Pro" dir=in >nul 2>&1
netsh advfirewall firewall add rule name="AdvPrint Pro" dir=in action=allow protocol=TCP localport=9235
netsh advfirewall firewall delete-rule name="AdvPrint Pro mDNS" dir=in >nul 2>&1
netsh advfirewall firewall add rule name="AdvPrint Pro mDNS" dir=in action=allow protocol=UDP localport=5353
echo.
echo DONE. Other PCs / phones can reach this hub now, for example:
echo     http://^<THIS-PC-IP^>:9235/ui
echo The hub URL with the token is in the console LAN tab
REM (open the console on this PC: http://127.0.0.1:9235/ui).
echo.
echo If you changed the hub port in config.json, edit localport=9235
echo in this file to the same port and run it again.
echo.
pause
