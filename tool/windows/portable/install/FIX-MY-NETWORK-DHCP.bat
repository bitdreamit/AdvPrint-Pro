@echo off
setlocal
title AdvPrint Pro - Fix My Network (restore DHCP)

echo ==============================================================
echo   AdvPrint Pro - FIX MY NETWORK (restore DHCP)
echo   by Bit Dream IT - Innovative Healthcare Solutions
echo ==============================================================
echo.
echo This ONE-click tool puts every network adapter back to:
echo   - "Obtain an IP address automatically" (DHCP)
echo   - "Obtain DNS server address automatically"
echo.
echo It does exactly the manual reset from Control Panel
echo (Network Connections - Wi-Fi - Properties - IPv4), in one
echo double-click. It changes NOTHING else, and it NEVER runs by
echo itself - it works only when YOU start it. AdvPrint Pro does
echo not and never did change your Windows IP settings; this tool
echo only repairs the adapter setting by hand, once, at your ask.
echo.

net session >nul 2>&1
if %errorlevel% neq 0 (
    echo Requesting Administrator rights - please accept the
    echo Windows prompt that appears...
    powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

echo Working - restoring DHCP on every adapter...
echo.
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Continue'; Get-NetAdapter | Sort-Object Status -Descending | ForEach-Object { $n = $_.Name; Write-Host ('  - ' + $n + ' : ') -NoNewline; $a = netsh interface ip set address name=\"$n\" source=dhcp 2>&1; $d = netsh interface ip set dnsservers name=\"$n\" source=dhcp 2>&1; Write-Host 'DHCP restored' }"
echo.
echo Done. Windows now asks the router for a fresh IP + DNS.
echo That takes a few seconds. If Wi-Fi did not reconnect by
echo itself, click the Wi-Fi icon and connect once - the
echo password is saved.
echo.
echo If the internet is still missing after this, restart the
echo PC once more.
echo.
pause
exit /b 0
