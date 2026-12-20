#!/usr/bin/env powershell
# Reboot phone using PowerShell
$adbPath = "C:\Users\l\android-sdk\platform-tools\adb.exe"
Write-Host "=== Rebooting Phone ==="
& $adbPath reboot
Start-Sleep -Seconds 10
Write-Host "=== Checking Device Status ==="
& $adbPath devices
& $adbPath shell echo "test"