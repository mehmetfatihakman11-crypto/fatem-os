# İndirilebilir programlar. tur: deb (resmî siteden), apt (Ubuntu deposu), tar
U = 'https://'
K = {
 'chrome':  dict(ad='Google Chrome', tur='deb', url=U+'dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb', paket='google-chrome-stable', masa='google-chrome.desktop', simge='applications-internet', bilgi='İnternet tarayıcısı'),
 'firefox': dict(ad='Mozilla Firefox', tur='tar', url=U+'download.mozilla.org/?product=firefox-latest-ssl&os=linux64&lang=tr', paket='firefox', masa='firefox.desktop', simge='internet-web-browser', bilgi='İnternet tarayıcısı'),
 'discord': dict(ad='Discord', tur='deb', url=U+'discord.com/api/download?platform=linux&format=deb', paket='discord', masa='discord.desktop', simge='im-user', bilgi='Sohbet ve sesli görüşme'),
 'vscode':  dict(kod=True, ad='Visual Studio Code', tur='deb', url=U+'code.visualstudio.com/sha/download?build=stable&os=linux-deb-x64', paket='code', masa='code.desktop', simge='applications-development', bilgi='Kod editörü'),
 'vlc':     dict(ad='VLC', tur='apt', paket='vlc', masa='vlc.desktop', simge='applications-multimedia', bilgi='Video ve müzik oynatıcı'),
 'libreoffice': dict(ad='LibreOffice', tur='apt', paket='libreoffice-writer libreoffice-calc libreoffice-impress libreoffice-gtk3 libreoffice-l10n-tr', masa='libreoffice-writer.desktop', simge='applications-office', bilgi='Belge, tablo, sunu'),
 'gimp':    dict(ad='GIMP', tur='apt', paket='gimp', masa='gimp.desktop', simge='applications-graphics', bilgi='Fotoğraf düzenleme'),
 'blender': dict(ad='Blender', tur='apt', paket='blender', masa='blender.desktop', simge='applications-graphics', bilgi='3D modelleme'),
 'obs':     dict(ad='OBS Studio', tur='apt', paket='obs-studio', masa='com.obsproject.Studio.desktop', simge='camera-video', bilgi='Ekran kaydı ve yayın'),
 'audacity':dict(ad='Audacity', tur='apt', paket='audacity', masa='audacity.desktop', simge='audio-x-generic', bilgi='Ses düzenleme'),
 'wine':    dict(ad='Windows desteği', tur='apt', paket='wine wine64 wine32:i386 winetricks cabextract icoutils libgl1:i386 libgl1-mesa-dri:i386 libvulkan1:i386 mesa-vulkan-drivers mesa-vulkan-drivers:i386 libasound2-plugins:i386', masa='fatem-exe.desktop', simge='fatem-exe', bilgi='.exe ve .msi dosyalarını açar', i386=True),
 '7zip':    dict(ad='7-Zip', tur='apt', paket='7zip', masa='', simge='package-x-generic', bilgi='.7z arşivleri'),
 'python':  dict(kod=True, ad='Python IDLE', tur='apt', paket='idle', masa='idle.desktop', simge='text-x-python', bilgi='Python kodlama'),
 'git':     dict(kod=True, ad='Git', tur='apt', paket='git', masa='', simge='applications-development', bilgi='Sürüm denetimi'),
 'inkscape':dict(ad='Inkscape', tur='apt', paket='inkscape', masa='org.inkscape.Inkscape.desktop', simge='applications-graphics', bilgi='Vektör çizim'),
 'krita':   dict(ad='Krita', tur='apt', paket='krita krita-l10n', masa='org.kde.krita.desktop', simge='applications-graphics', bilgi='Dijital boyama'),
 'kdenlive':dict(ad='Kdenlive', tur='apt', paket='kdenlive', masa='org.kde.kdenlive.desktop', simge='applications-multimedia', bilgi='Video düzenleme'),
 'thonny':  dict(kod=True, ad='Thonny', tur='apt', paket='thonny', masa='org.thonny.Thonny.desktop', simge='text-x-python', bilgi='Python öğrenmek için editör'),
 'steam':   dict(ad='Steam', tur='apt', paket='steam-installer', masa='steam.desktop', simge='applications-games', bilgi='Oyun mağazası. 3D hızlandırma açık olmalı', i386=True, oneri=True, oyun=True),
 'retroarch':dict(ad='RetroArch', tur='apt', paket='retroarch', masa='com.libretro.RetroArch.desktop', simge='applications-games', bilgi='Eski konsol oyunları (oyun dosyası sende olmalı)', oneri=True, oyun=True),
 'dosbox':  dict(ad='DOSBox-X', tur='apt', paket='dosbox-x', masa='com.dosbox_x.DOSBox-X.desktop', simge='applications-games', bilgi='Eski DOS oyunları', oyun=True),
 'openarena':dict(ad='OpenArena', tur='apt', paket='openarena', masa='openarena.desktop', simge='applications-games', bilgi='Hızlı nişancı oyunu, ücretsiz', oyun=True),
 '0ad':     dict(ad='0 A.D.', tur='apt', paket='0ad', masa='0ad.desktop', simge='applications-games', bilgi='Strateji oyunu, ücretsiz', oyun=True),
 'xmoto':   dict(ad='X-Moto', tur='apt', paket='xmoto', masa='xmoto.desktop', simge='applications-games', bilgi='Motosiklet oyunu', oyun=True),
 'balon':   dict(ad='Frozen Bubble', tur='apt', paket='frozen-bubble', masa='frozen-bubble.desktop', simge='applications-games', bilgi='Balon patlatma', oyun=True),
 'neverball':dict(ad='Neverball', tur='apt', paket='neverball', masa='neverball.desktop', simge='applications-games', bilgi='Top yuvarlama', oyun=True),
 'mangohud':dict(ad='MangoHud', tur='apt', paket='mangohud', masa='', simge='fatem-oyun', bilgi='Oyun içinde FPS ve sıcaklık gösterir (Oyun Modunda)', oyun=True),
 'nodejs':  dict(ad='Node.js', tur='apt', paket='nodejs npm', masa='', simge='fatem-kod', bilgi='JavaScript çalıştırma ortamı ve npm', kod=True),
 'pip':     dict(ad='Python araçları', tur='apt', paket='python3-pip python3-venv', masa='', simge='text-x-python', bilgi='pip ve sanal ortamlar', kod=True),
 'c':       dict(ad='C / C++', tur='apt', paket='build-essential gdb cmake', masa='', simge='text-x-c++src', bilgi='Derleyici, hata ayıklayıcı ve CMake', kod=True),
 'java':    dict(ad='Java', tur='apt', paket='default-jdk', masa='', simge='text-x-java', bilgi='Java geliştirme kiti (JDK)', kod=True),
 'go':      dict(ad='Go', tur='apt', paket='golang-go', masa='', simge='fatem-kod', bilgi='Go dili', kod=True),
 'rust':    dict(ad='Rust', tur='apt', paket='rustc cargo', masa='', simge='fatem-kod', bilgi='Rust dili ve cargo', kod=True),
 'docker':  dict(ad='Docker', tur='apt', paket='docker.io docker-compose-v2', masa='', simge='fatem-kod', bilgi='Kapsayıcılar (sudo docker ile kullanılır)', kod=True),
 'geany':   dict(ad='Geany', tur='apt', paket='geany', masa='geany.desktop', simge='fatem-kod', bilgi='Hafif kod editörü, eski bilgisayarlar için', kod=True),
 'sqlite':  dict(ad='DB Browser', tur='apt', paket='sqlitebrowser sqlite3', masa='sqlitebrowser.desktop', simge='fatem-kod', bilgi='SQLite veritabanı', kod=True),
 'gamemode':dict(ad='GameMode', tur='apt', paket='gamemode', masa='', simge='applications-games', bilgi='Oyunlara öncelik verir'),
 'minetest':dict(oyun=True, ad='Minetest', tur='apt', paket='minetest', masa='net.minetest.minetest.desktop', simge='applications-games', bilgi='Blok dünyası, ücretsiz'),
 'kart':    dict(oyun=True, ad='SuperTuxKart', tur='apt', paket='supertuxkart', masa='supertuxkart.desktop', simge='applications-games', bilgi='Araba yarışı (3D, VirtualBox içinde yavaş olabilir)'),
 'tux':     dict(oyun=True, ad='SuperTux', tur='apt', paket='supertux', masa='supertux2.desktop', simge='applications-games', bilgi='Platform oyunu'),
}
ES = {'dosbox-x': 'dosbox', 'frozen-bubble': 'balon', 'steam-installer': 'steam', 'google-chrome': 'chrome', 'googlechrome': 'chrome', 'google': 'chrome', 'google-chrome-stable': 'chrome', 'mozilla': 'firefox', 'code': 'vscode', 'vs-code': 'vscode',
      'office': 'libreoffice', 'word': 'libreoffice', 'excel': 'libreoffice', 'obs-studio': 'obs', 'exe': 'wine', '7-zip': '7zip', '7z': '7zip', 'supertux': 'tux',
      'chromium': 'chrome', 'chromium-browser': 'chrome'}
def bul(ad):
    a = ad.lower().replace('i̇', 'i'); a = ES.get(a, a); return a, K.get(a)
def kurulu(p):
    import subprocess, os
    if p['tur'] == 'tar': return os.path.exists('/opt/firefox/firefox')
    r = subprocess.run(['dpkg-query', '-W', '-f', '${db:Status-Status}', p['paket'].split()[0]], capture_output=True, text=True)
    return r.stdout.strip() == 'installed'
