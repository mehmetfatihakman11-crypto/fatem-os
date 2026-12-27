# FATEM OS

Windows 7 tarzı masaüstüyle gelen ücretsiz bir işletim sistemi. Sanal makinede çalışır, gerçek bilgisayar desteği **deneyseldir**.
*A free operating system with a classic glass-style desktop. Runs in virtual machines; real PC support is **experimental**. 100 languages.*

## İndir / Download

**[Son sürüm / Latest release](../../releases/latest)**

1. `FATEM-OS-1.3.iso`, `FATEM-VirtualBox-Kur.bat` ve `fatem-bios.bmp` dosyalarını aynı klasöre indir. *(Download all three into the same folder.)*
2. [VirtualBox](https://www.virtualbox.org/) kurulu olsun. *(Install VirtualBox.)*
3. `FATEM-VirtualBox-Kur.bat` dosyasını çalıştır. *(Run the .bat file. It creates and starts the virtual machine.)*

Gereken / Needs: Windows 64 bit, 8 GB RAM (4 GB makineye ayrılır), 30 GB disk.

## VirtualBox zorunlu mu? / Is VirtualBox required?

Hayır. ISO, 64 bit başka sanal makinelerde de açılabilir. *(No. The ISO can also boot in other 64-bit virtual machines.)*

| Nerede / Where | Durum / Status |
|---|---|
| VirtualBox | Önerilen, otomatik kurulum dosyası var · *Recommended, setup file included* |
| QEMU | Denendi, çalışıyor · *Tested, works* |
| VMware, Hyper-V | Sürücüleri içinde, henüz denenmedi · *Drivers included, not tested yet* |
| Gerçek bilgisayar / Real PC | ✅ Dell Inspiron laptopta (2012, Intel i5) diske kurulup test edildi, sorunsuz çalıştı. Diğer modellerde henüz denenmedi, bu yüzden destek hâlâ deneysel · *✅ Installed and tested on a Dell Inspiron laptop (2012, Intel i5), works without problems. Not yet tried on other models, so support is still experimental* |

VirtualBox dışında: yeni bir 64 bit Linux (Ubuntu) makinesi oluştur, 4 GB RAM ve 30 GB disk ver, `FATEM-OS-1.3.iso` dosyasını CD olarak tak ve başlat. Hyper-V'de Güvenli Önyükleme'yi (Secure Boot) kapat. `.bat` dosyaları yalnızca VirtualBox içindir.
*Elsewhere: create a 64-bit Linux (Ubuntu) VM with 4 GB RAM and a 30 GB disk, attach the ISO as a CD and start it. Turn off Secure Boot in Hyper-V. The .bat files are for VirtualBox only.*

## Gerçek bilgisayar / Real PC (deneysel · experimental)

> **Dikkat:** Diske kurulum o diskteki Windows dahil **her şeyi siler**. Önce yedek al. *Warning: installing erases **everything** on that disk, including Windows. Back up first.*

1. En az 2 GB'lık bir USB belleğe `FATEM-OS-1.3.iso` dosyasını [balenaEtcher](https://etcher.balena.io/) ile yaz. Bellekteki her şey silinir. *(Write the ISO to a USB stick of 2 GB or more. The stick is erased.)*
2. Bilgisayarı USB'den başlat. Secure Boot açıksa kapat. *(Boot from USB. Turn off Secure Boot if it is on.)*
3. **Önce denemek istiyorum** seçeneğiyle ekranı, Wi-Fi'yi ve sesi dene. Bu seçenek diske kurulum yapmaz. *(Choose to try it first. This does not install anything to the disk.)*
4. Görüntü gelmezse açılış menüsünden **Güvenli Mod**'u seç. *(No picture? Choose Safe Mode in the boot menu.)*

Intel, AMD ve eski NVIDIA ekran kartlarının ve yaygın Wi-Fi kartlarının sürücüleri içindedir. Bazı Broadcom Wi-Fi kartları ve yeni NVIDIA kartları düzgün çalışmayabilir. Denediysen modelini yazarak [bildir](../../issues). *Drivers for Intel, AMD, older NVIDIA and common Wi-Fi cards are included. Some Broadcom Wi-Fi and newer NVIDIA cards may not work properly. Please report your model.*

## Özellikler / Features

- 100 dil, 60+ klavye düzeni · *100 languages*
- Başlat menüsü, pencere önizlemeleri, bildirimler, araçlar · *Start menu, previews, notifications, gadgets*
- FATEM Mağaza ve `indir chrome` yazılabilen komut istemi · *Store and command prompt*
- FATEM Asistan (internetsiz çalışır) · *Offline assistant*
- Geri yükleme noktaları ve tek tıkla güncelleme · *Restore points, one-click updates*
- Oyun Merkezi (3D için `FATEM-Oyun-Ayari.bat`) · *Game Center*

## Bilmen gerekenler / Good to know

- FATEM OS, Linux çekirdeği ve Ubuntu 24.04 paketleri üzerine kuruludur. Ubuntu, Canonical, Microsoft veya Oracle ile bağlantısı yoktur. *Built on Linux and Ubuntu packages. Not affiliated with Canonical, Microsoft or Oracle.*
- Hile korumalı oyunlar (Valorant, Roblox gibi) çalışmaz. *Games with anti-cheat do not work.*
- Bu bir hobi projesi. Önemli dosyalarını yedekle. *A hobby project. Back up important files.*

## Lisanslar / Licenses

İçindeki programlar kendi lisanslarıyla dağıtılır (GPL, LGPL, MIT ve diğerleri). Donanım yazılımları (firmware) üreticilerin kendi lisanslarına tabidir (Ubuntu `linux-firmware` paketleri). Değiştirilmemiş Ubuntu paketlerinin kaynak kodu: https://packages.ubuntu.com/noble/ ve `apt-get source <paket>`.
FATEM'e ait parçalar bu depodaki `kaynak/` klasöründedir.
