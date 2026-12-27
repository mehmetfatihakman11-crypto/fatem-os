@echo off
setlocal
title FATEM OS - VirtualBox
cd /d "%~dp0"
set "AD=FATEM OS"
set "ISO=%~dp0FATEM-OS-1.3.iso"
set "LOGO=%~dp0fatem-bios.bmp"
set "VB=%ProgramFiles%\Oracle\VirtualBox\VBoxManage.exe"
if defined VBOX_MSI_INSTALL_PATH set "VB=%VBOX_MSI_INSTALL_PATH%VBoxManage.exe"
if not exist "%VB%" echo VirtualBox bulunamadi. Once VirtualBox'i kur. & pause & exit /b 1
if not exist "%ISO%" echo FATEM-OS-1.3.iso bu dosyayla ayni klasorde olmali. & pause & exit /b 1
"%VB%" showvminfo "%AD%" >nul 2>&1
if not errorlevel 1 goto baslat

echo FATEM OS sanal makinesi olusturuluyor...
"%VB%" createvm --name "%AD%" --ostype Ubuntu_64 --register || goto hata
"%VB%" modifyvm "%AD%" --memory 4096 --cpus 2 --vram 128 --graphicscontroller vmsvga --ioapic on || goto hata
"%VB%" modifyvm "%AD%" --usb-ohci on --mouse usbtablet >nul 2>&1
"%VB%" modifyvm "%AD%" --rtc-use-utc on >nul 2>&1
"%VB%" modifyvm "%AD%" --nic1 nat --boot1 disk --boot2 dvd --boot3 none --boot4 none --clipboard-mode bidirectional || goto hata
"%VB%" modifyvm "%AD%" --audio-enabled on --audio-out on >nul 2>&1
if exist "%LOGO%" "%VB%" modifyvm "%AD%" --bios-logo-fade-in on --bios-logo-fade-out on --bios-logo-display-time 2500 --bios-logo-image-path "%LOGO%" >nul 2>&1
for /f "tokens=1,* delims==" %%a in ('call "%VB%" showvminfo "%AD%" --machinereadable ^| findstr /b "CfgFile="') do set "CFG=%%~b"
for %%i in ("%CFG:\\=\%") do set "KLASOR=%%~dpi"
"%VB%" createmedium disk --filename "%KLASOR%FATEM OS.vdi" --size 30720 --variant Standard || goto hata
"%VB%" storagectl "%AD%" --name SATA --add sata --controller IntelAhci --portcount 2 || goto hata
"%VB%" storageattach "%AD%" --storagectl SATA --port 0 --device 0 --type hdd --medium "%KLASOR%FATEM OS.vdi" || goto hata
"%VB%" storageattach "%AD%" --storagectl SATA --port 1 --device 0 --type dvddrive --medium "%ISO%" || goto hata

:baslat
echo FATEM OS baslatiliyor...
"%VB%" startvm "%AD%" || goto hata
exit /b 0

:hata
echo.
echo Bir hata olustu. Yukaridaki mesaji kopyalayip Claude'a gonder.
pause
exit /b 1
