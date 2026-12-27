@echo off
setlocal
title FATEM OS - Oyun Ayari
set "AD=FATEM OS"
set "VB=%ProgramFiles%\Oracle\VirtualBox\VBoxManage.exe"
if defined VBOX_MSI_INSTALL_PATH set "VB=%VBOX_MSI_INSTALL_PATH%VBoxManage.exe"
if not exist "%VB%" echo VirtualBox bulunamadi. & pause & exit /b 1
"%VB%" list runningvms | findstr /c:"\"%AD%\"" >nul && (echo Once FATEM OS'u kapat, sonra bu dosyayi yeniden calistir. & pause & exit /b 1)
echo  1 - 3D hizlandirmayi AC  (oyunlar icin)
echo  2 - 3D hizlandirmayi KAPAT  (goruntu bozulursa)
choice /c 12 /n /m "Seciminiz: "
if errorlevel 2 (set D=off) else (set D=on)
"%VB%" modifyvm "%AD%" --accelerate-3d %D% >nul 2>&1 || "%VB%" modifyvm "%AD%" --accelerate3d %D% || (echo Olmadi. & pause & exit /b 1)
"%VB%" modifyvm "%AD%" --vram 128 >nul 2>&1
echo Tamam. FATEM OS'u simdi baslatabilirsin.
pause
