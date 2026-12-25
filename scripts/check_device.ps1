# Inspect and back up a connected Oppo A31 (2020) via ADB or fastboot on Windows.
param(
    [string]$PlatformTools = "$env:USERPROFILE\Desktop\platform-tools",
    [string]$OutDir = "$PSScriptRoot\..\backup"
)

$adb = Join-Path $PlatformTools "adb.exe"
$fastboot = Join-Path $PlatformTools "fastboot.exe"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

Write-Host "=== Fastboot devices ==="
& $fastboot devices
$fbOut = & $fastboot getvar all 2>&1
$fbOut | Out-File -FilePath (Join-Path $OutDir "fastboot_getvar.txt") -Encoding utf8
$fbOut | Select-String -Pattern "product:|unlocked:|secure:|slot-count:|version-bootloader:|version-baseband:"

Write-Host "`n=== ADB devices ==="
& $adb devices -l
$state = (& $adb get-state 2>$null)
if ($state -eq "device") {
    Write-Host "Collecting device properties..."
    & $adb shell "getprop | grep -E 'ro\.build\.|ro\.product\.|ro\.treble|ro\.vndk|ro\.boot\.|ro\.hardware'" |
        Out-File -FilePath (Join-Path $OutDir "getprop.txt") -Encoding utf8
    & $adb shell "cat /proc/cmdline" |
        Out-File -FilePath (Join-Path $OutDir "cmdline.txt") -Encoding utf8
    & $adb shell "ls -la /dev/block/platform/bootdevice/by-name/" |
        Out-File -FilePath (Join-Path $OutDir "partitions.txt") -Encoding utf8
    Write-Host "Saved ADB diagnostics to $OutDir"
    Write-Host "If rooted, back up critical partitions with:"
    Write-Host "  adb shell su -c 'dd if=/dev/block/platform/bootdevice/by-name/boot of=/sdcard/boot_stock.img'"
    Write-Host "  adb shell su -c 'dd if=/dev/block/platform/bootdevice/by-name/vbmeta of=/sdcard/vbmeta_stock.img'"
    Write-Host "  adb shell su -c 'dd if=/dev/block/platform/bootdevice/by-name/dtbo of=/sdcard/dtbo_stock.img'"
    Write-Host "  adb shell su -c 'dd if=/dev/block/platform/bootdevice/by-name/nvram of=/sdcard/nvram_stock.img'"
}
