# FATEM OS

Windows 7 tarzı masaüstüyle gelen, sanal makinede çalışan ücretsiz bir işletim sistemi. VirtualBox önerilir ama zorunlu değildir.
*A free operating system for virtual machines with a classic glass-style desktop. VirtualBox is recommended, not required. 100 languages.*

## İndir / Download

**[Son sürüm / Latest release](../../releases/latest)**

1. `FATEM-OS-1.2.iso`, `FATEM-VirtualBox-Kur.bat` ve `fatem-bios.bmp` dosyalarını aynı klasöre indir. *(Download all three into the same folder.)*
2. [VirtualBox](https://www.virtualbox.org/) kurulu olsun. *(Install VirtualBox.)*
3. `FATEM-VirtualBox-Kur.bat` dosyasını çalıştır. *(Run the .bat file. It creates and starts the virtual machine.)*

Gereken / Needs: Windows 64 bit, 8 GB RAM (4 GB makineye ayrılır), 30 GB disk.

## VirtualBox zorunlu mu? / Is VirtualBox required?

Hayır. ISO, 64 bit bir sanal makinede açılabilir. *(No. The ISO can boot in a 64-bit virtual machine.)*

| Nerede / Where | Durum / Status |
|---|---|
| VirtualBox | Önerilen, otomatik kurulum dosyası var · *Recommended, setup file included* |
| QEMU | Denendi, çalışıyor · *Tested, works* |
| VMware, Hyper-V | Sürücüleri içinde, henüz denenmedi · *Drivers included, not tested yet* |
| Gerçek bilgisayar / Real PC | Önerilmez, denenmedi · *Not recommended, not tested* |

VirtualBox dışında: yeni bir 64 bit Linux (Ubuntu) makinesi oluştur, 4 GB RAM ve 30 GB disk ver, `FATEM-OS-1.2.iso` dosyasını CD olarak tak ve başlat. Hyper-V'de Güvenli Önyükleme'yi (Secure Boot) kapat. `.bat` dosyaları yalnızca VirtualBox içindir.
*Elsewhere: create a 64-bit Linux (Ubuntu) VM with 4 GB RAM and a 30 GB disk, attach the ISO as a CD and start it. Turn off Secure Boot in Hyper-V. The .bat files are for VirtualBox only.*

## Özellikler / Features

- 100 dil, 60+ klavye düzeni · *100 languages*
- Başlat menüsü, pencere önizlemeleri, bildirimler, araçlar · *Start menu, previews, notifications, gadgets*
- FATEM Mağaza ve `indir chrome` yazılabilen komut istemi · *Store and command prompt*
- FATEM Asistan (internetsiz çalışır) · *Offline assistant*
- Geri yükleme noktaları ve tek tıkla güncelleme · *Restore points, one-click updates*
- Oyun Merkezi (3D için `FATEM-Oyun-Ayari.bat`) · *Game Center*

## Bilmen gerekenler / Good to know

- FATEM OS, Linux çekirdeği ve Ubuntu 24.04 paketleri üzerine kuruludur. Ubuntu, Canonical, Microsoft veya Oracle ile bağlantısı yoktur. *Built on Linux and Ubuntu packages. Not affiliated with Canonical, Microsoft or Oracle.*
- Gerçek bilgisayara kurma: Wi-Fi ve ekran kartı sürücüleri yok, diske kurulum seçilen diskteki **her şeyi siler**. *Do not install on a real computer: there are no Wi-Fi or graphics card drivers, and installing to a disk **erases everything** on it.*
- Hile korumalı oyunlar (Valorant, Roblox gibi) çalışmaz. *Games with anti-cheat do not work.*
- Bu bir hobi projesi. Önemli dosyalarını yedekle. *A hobby project. Back up important files.*

## Lisanslar / Licenses

İçindeki programlar kendi lisanslarıyla dağıtılır (GPL, LGPL, MIT ve diğerleri). Değiştirilmemiş Ubuntu paketlerinin kaynak kodu: https://packages.ubuntu.com/noble/ ve `apt-get source <paket>`.
FATEM'e ait parçalar bu depodaki `kaynak/` klasöründedir.
