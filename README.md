# FATEM OS

Windows 7 tarzı masaüstüyle gelen ücretsiz bir işletim sistemi. Sanal makinede çalışır, gerçek bilgisayar desteği **deneyseldir**.
*A free operating system with a classic glass-style desktop. Runs in virtual machines; real PC support is **experimental**. 100 languages.*

## İndir / Download

**[Son sürüm / Latest release](../../releases/latest)**

1. `FATEM-OS-1.4.iso`, `FATEM-VirtualBox-Kur.bat` ve `fatem-bios.bmp` dosyalarını aynı klasöre indir. *(Download all three into the same folder.)*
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
| Gerçek bilgisayar / Real PC | ✅ 1.3, Dell Inspiron laptopta (2012, Intel i5) diske kurulup test edildi ve çalıştı. Tek sorun, saat pili bittiği için geri kalan saatti; 1.4 bunu kendisi düzeltir. Diğer modellerde henüz denenmedi, destek hâlâ deneysel · *✅ 1.3 was installed and tested on a Dell Inspiron laptop (2012, Intel i5) and works. The only issue was a wrong clock caused by a dead battery, which 1.4 corrects by itself. Not yet tried on other models, so support is still experimental* |

VirtualBox dışında: yeni bir 64 bit Linux (Ubuntu) makinesi oluştur, 4 GB RAM ve 30 GB disk ver, `FATEM-OS-1.4.iso` dosyasını CD olarak tak ve başlat. Hyper-V'de Güvenli Önyükleme'yi (Secure Boot) kapat. `.bat` dosyaları yalnızca VirtualBox içindir.
*Elsewhere: create a 64-bit Linux (Ubuntu) VM with 4 GB RAM and a 30 GB disk, attach the ISO as a CD and start it. Turn off Secure Boot in Hyper-V. The .bat files are for VirtualBox only.*

## Gerçek bilgisayar / Real PC (deneysel · experimental)

> **Dikkat:** Diske kurulum o diskteki Windows dahil **her şeyi siler**. Önce yedek al. *Warning: installing erases **everything** on that disk, including Windows. Back up first.*

1. En az 2 GB'lık bir USB belleğe `FATEM-OS-1.4.iso` dosyasını [balenaEtcher](https://etcher.balena.io/) ile yaz. Bellekteki her şey silinir. *(Write the ISO to a USB stick of 2 GB or more. The stick is erased.)*
2. Bilgisayarı USB'den başlat. Secure Boot açıksa kapat. *(Boot from USB. Turn off Secure Boot if it is on.)*
3. **Önce denemek istiyorum** seçeneğiyle ekranı, Wi-Fi'yi ve sesi dene. Bu seçenek diske kurulum yapmaz. *(Choose to try it first. This does not install anything to the disk.)*
4. Görüntü gelmezse açılış menüsünden **Güvenli Mod**'u seç. *(No picture? Choose Safe Mode in the boot menu.)*

Intel, AMD ve eski NVIDIA ekran kartlarının ve yaygın Wi-Fi kartlarının sürücüleri içindedir. Bazı Broadcom Wi-Fi kartları ve yeni NVIDIA kartları düzgün çalışmayabilir. Denediysen modelini yazarak [bildir](../../issues). *Drivers for Intel, AMD, older NVIDIA and common Wi-Fi cards are included. Some Broadcom Wi-Fi and newer NVIDIA cards may not work properly. Please report your model.*

## Özellikler / Features

- 🎮 **GAMING MODE** (Win + G): işlemciyi tam güce alır, bildirimleri susturur, Gaming temasını ve canlı göstergeleri açar · *full power, quiet notifications, Gaming theme and live gauges*
- 🎨 5 tema: FATEM Klasik, Gaming, Kristal, Gece, Kod · *5 themes*
- 🛡️ FATEM Kalkan: ClamAV ile virüs tarama, karantina, güvenlik duvarı, izleyici engeli, kamera uyarısı · *Virus scan (ClamAV), quarantine, firewall, tracker blocking, camera alert*
- 🔐 Uygulama izinleri: her uygulama için kamera, mikrofon ve konum ayrı ayrı açılıp kapatılır · *Per-app camera, microphone and location permissions*
- 🪟 **Windows programları**: `.exe` ve `.msi` dosyasına çift tıkla, FATEM senin yerine kursun (Wine ile). Hepsi çalışmaz; hile korumalı oyunlar ve sürücüler çalışmaz · *Double-click .exe/.msi files and FATEM installs them (using Wine). Not every program works*
- 🕹️ Oyun kolları: marka tanıma, tuş ve titreşim testi · Oyun Merkezi'nde Steam ve Windows oyunları · *Controller detection and test; Steam and Windows games in the Game Center*
- 📱 **FATEM Link**: QR kodla telefon ve bilgisayar arasında dosya aktarma (aynı Wi-Fi) · *Phone file transfer over the same Wi-Fi*
- 🌨️ Canlı duvar kâğıdı ve pano geçmişi (Win + V) · *Live wallpaper, clipboard history*
- ⚙️ **FATEM SETTINGS** (açılış menüsünde F2): donanım testi, disk sağlığı, dosya kurtarma, parola sıfırlama, açılış ayarları. Anakartın kendi BIOS'unu değiştirmez · *Hardware tests, disk health, file rescue, password reset and startup options. Does not touch your motherboard's BIOS*
- 🔊 Ses giriş ve çıkış cihazı seçimi · *Sound input and output device selection*
- 💻 Yazılımcı Merkezi: VS Code, Git, Python, Node.js, C/C++, Docker ve dahası · *Developer Center*
- 📷 FATEM Kamera · *Camera app*
- 100 dil, 60+ klavye düzeni · *100 languages*
- Başlat menüsü, pencere önizlemeleri, bildirimler, araçlar · *Start menu, previews, notifications, gadgets*
- FATEM Mağaza ve `indir chrome` yazılabilen komut istemi · *Store and command prompt*
- FATEM Asistan (internetsiz çalışır) · *Offline assistant*
- Geri yükleme noktaları ve tek tıkla güncelleme · *Restore points, one-click updates*
- Oyun Merkezi (3D için `FATEM-Oyun-Ayari.bat`) · *Game Center*

## Gizlilik / Privacy

FATEM OS hesap açtırmaz, reklam göstermez ve kullanım verisi toplamaz. Kendiliğinden yalnızca şunlara bağlanır: GitHub (yeni sürüm), Ubuntu (programlar ve saat), ClamAV (virüs listesi). Saat bozuksa Google ve Cloudflare sunucularından da saat sorulur. Windows programları için gereken ek parçalar WineHQ, Microsoft ve winetricks kaynaklarından iner. Senin kurduğun programların (Chrome, Discord gibi) kendi gizlilik kuralları vardır.
*No accounts, no ads, no usage data. On its own it only connects to GitHub (new versions), Ubuntu (programs, time) and ClamAV (virus list); if the clock is wrong, Google and Cloudflare servers are also asked for the time. Extra parts for Windows programs come from WineHQ, Microsoft and winetricks sources. Programs you install have their own privacy rules.*

## Bilmen gerekenler / Good to know

- FATEM OS, Linux çekirdeği ve Ubuntu 24.04 paketleri üzerine kuruludur. Ubuntu, Canonical, Microsoft veya Oracle ile bağlantısı yoktur. *Built on Linux and Ubuntu packages. Not affiliated with Canonical, Microsoft or Oracle.*
- Hiçbir antivirüs her şeyi yakalayamaz; FATEM Kalkan bilinen tehditleri arar. *No antivirus catches everything; FATEM Shield looks for known threats.*
- Hile korumalı oyunlar (Valorant, Roblox gibi) çalışmaz. *Games with anti-cheat do not work.*
- Bu bir hobi projesi. Önemli dosyalarını yedekle. *A hobby project. Back up important files.*

## Lisanslar / Licenses

İçindeki programlar kendi lisanslarıyla dağıtılır (GPL, LGPL, MIT ve diğerleri). Donanım yazılımları (firmware) üreticilerin kendi lisanslarına tabidir (Ubuntu `linux-firmware` paketleri). Değiştirilmemiş Ubuntu paketlerinin kaynak kodu: https://packages.ubuntu.com/noble/ ve `apt-get source <paket>`.
FATEM'e ait parçalar bu depodaki `kaynak/` klasöründedir.
