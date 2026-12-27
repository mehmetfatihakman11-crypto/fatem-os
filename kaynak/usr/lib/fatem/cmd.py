#!/usr/bin/python3
# FATEM OS - Komut İstemi yorumlayıcısı
import os, sys, re, shlex, shutil, subprocess, time, datetime, glob, readline, socket, io, contextlib, random, tempfile, signal
sys.path.insert(0, '/usr/lib/fatem')
import katalog, ortak
EV = os.path.expanduser('~'); KUL = os.path.basename(EV)
TAKMA = {'desktop': 'Masaüstü', 'masaustu': 'Masaüstü', 'documents': 'Belgeler', 'downloads': 'İndirilenler', 'indirilenler': 'İndirilenler', 'pictures': 'Resimler', 'music': 'Müzik', 'muzik': 'Müzik', 'videos': 'Videolar'}
UYG = {'notepad': 'mousepad', 'calc': 'galculator', 'mspaint': 'mtpaint', 'taskmgr': 'xfce4-taskmanager', 'control': 'fatem-control', 'explorer': 'thunar', 'winver': 'fatem-control sistem',
       'chrome': 'google-chrome-stable', 'google-chrome': 'google-chrome-stable', 'store': 'fatem-magaza', 'magaza': 'fatem-magaza'}
cev = dict(os.environ); istem = '$P$G'; yanki = True; son = 0
def win(p):
    p = os.path.abspath(p)
    if p == '/home' or p.startswith('/home/'):
        q = p.split('/')[2:]
        if q and q[0] == 'fatem': q[0] = 'FATEM'
        return 'C:\\Users' + ''.join('\\' + x for x in q)
    return 'C:' + p.replace('/', '\\') if p != '/' else 'C:\\'
def yol(w):
    w = w.strip().strip('"'); w = re.sub(r'%(\w+)%', lambda m: cev.get(m[1], cev.get(m[1].upper(), m[0])), w)
    if w.startswith('~'): w = os.path.expanduser(w)
    m = re.match(r'^[A-Za-z]:(.*)$', w); w = (m[1] or os.getcwd()) if m else w
    w = w.replace('\\', '/')
    if m and not w.startswith('/'): w = os.path.join(os.getcwd(), w)
    if re.match(r'^/users(/|$)', w, re.I): w = '/home' + w[6:]
    p = '/' if w.startswith('/') else os.getcwd()
    for b in w.split('/'):          # büyük/küçük harf fark etmez
        if b in ('', '.'): continue
        if b == '..': p = os.path.dirname(p); continue
        t = os.path.join(p, b)
        if not os.path.lexists(t) and '*' not in b and '?' not in b:
            try:
                l = os.listdir(p); e = [x for x in l if x.casefold() == b.casefold()] or [x for x in l if x == TAKMA.get(b.lower())]
                if e: t = os.path.join(p, e[0])
            except OSError: pass
        p = t
    return p
def arg(s):
    return [x.strip('"') for x in re.findall(r'"[^"]*"|\S+', s)]
def ayir(s):
    a = arg(s); return [x for x in a if not re.match(r'^/[A-Za-z?](:\S*)?$', x)], [x.lower() for x in a if re.match(r'^/[A-Za-z?](:\S*)?$', x)]
def hata(m, k=1):
    global son; son = k; print(m)
def esle(a):
    p = yol(a); return sorted(glob.glob(p)) if any(c in a for c in '*?') else ([p] if os.path.lexists(p) else [])
bin_ = lambda n: f'{n:,}'.replace(',', '.')
def sor(m):
    try: return input(m).strip().lower()[:1] in ('e', 'y')
    except (EOFError, KeyboardInterrupt): print(); return False
def kos(k, **kw):
    global son; sys.stdout.flush()
    try: son = subprocess.run(k, shell=isinstance(k, str), executable='/bin/bash' if isinstance(k, str) else None, env=cev, **kw).returncode
    except KeyboardInterrupt: print('^C'); son = 130
    except FileNotFoundError: hata(f"'{k[0]}' bulunamadı."); son = 9009
    return son
YET = ortak.YETKI
def liste_taze():
    l = glob.glob('/var/lib/apt/lists/*Packages*')
    if not l: print('Program listesi güncelleniyor...'); return kos(YET + ['liste-guncelle']) == 0
    return True
def ag_var():
    try: socket.getaddrinfo('archive.ubuntu.com', 80); return True
    except OSError: return False
def masaya(m):
    s = '/usr/share/applications/' + m
    if m and os.path.exists(s):
        h = ortak.masaustu(); os.makedirs(h, exist_ok=True); shutil.copy(s, h); os.chmod(os.path.join(h, m), 0o755)
def c_indir(s):
    a, _ = ayir(s)
    if a and a[0].lower() in ('install', 'indir', 'kur'): a = a[1:]
    if not a:
        print('Kullanım:  indir <program>        Örnek:  indir chrome\n'); return c_programlar('')
    if not ag_var(): return hata('İnternet bağlantısı yok. VirtualBox ayarlarında Ağ > "NAT" seçili olmalı.' if ortak.sanalbox() else 'İnternet bağlantısı yok. Görev çubuğundaki ağ simgesinden bağlan.')
    if 'duzeldi' in ortak.yetki('saat-duzelt')[1]: print('Bilgisayarın saati yanlıştı, internetten düzeltildi.')
    for ad in a:
        n, p = katalog.bul(ad)
        if not p:                       # depodaki herhangi bir paket
            if not re.match(r'^[a-z0-9][a-z0-9+.\-]+$', n): hata(f"'{ad}' geçerli bir program adı değil."); continue
            liste_taze()
            if not ortak.cikti(['apt-cache', 'show', n]): hata(f"'{ad}' bulunamadı. Aramak için:  ara {ad}"); continue
            p = dict(ad=n, tur='apt', paket=n, masa=n + '.desktop')
        if katalog.kurulu(p): print(f"{p['ad']} zaten kurulu."); continue
        if ortak.canli():
            bos = shutil.disk_usage('/').free >> 20
            print(f'Not: FATEM OS diske kurulu değil; indirilenler yeniden başlatınca silinir. (Boş alan: {bin_(bos)} MB)')
        print(f"\n{p['ad']} indiriliyor...\n"); ok = False
        print('Geri yükleme noktası oluşturuluyor...'); ok = kos(YET + (['katalog', n] if n in katalog.K else ['kur', n])) == 0
        if ok:
            masaya(p['masa']); print(f"\n{p['ad']} kuruldu." + (' Masaüstüne kısayol eklendi.' if p['masa'] and os.path.exists('/usr/share/applications/' + p['masa']) else ''))
            if n == 'wine': print('Artık .exe dosyalarını çift tıklayarak açmayı deneyebilirsin.')
        else: hata(f"\n{p['ad']} kurulamadı.")
def c_kaldir(s):
    a, _ = ayir(s)
    if not a: return hata('Kullanım:  kaldir <program>')
    n, p = katalog.bul(a[0]); p = p or dict(ad=n, tur='apt', paket=n)
    if not katalog.kurulu(p): return hata(f"{p['ad']} kurulu değil.")
    if not sor(f"{p['ad']} kaldırılsın mı (E/H)? "): return
    kos(YET + (['katalog-kaldir', n] if n in katalog.K else ['kaldir', n]))
    m = os.path.join(ortak.masaustu(), p.get('masa') or 'x')
    if os.path.isfile(m): os.remove(m)
def c_programlar(s):
    for k, p in katalog.K.items(): print(f"  {k:<13}{p['ad']:<22}{p['bilgi']}" + ('  [kurulu]' if katalog.kurulu(p) else ''))
    print('\nBunların dışında on binlerce program için:  ara <kelime>')
def c_ara(s):
    if not s: return hata('Kullanım:  ara <kelime>')
    liste_taze(); r = ortak.cikti(['apt-cache', 'search', '--names-only', *arg(s)]).splitlines()
    print('\n'.join(r[:40]) or 'Sonuç yok.'); print(f'\n{len(r)} sonuç. Kurmak için:  indir <ad>')
def c_guncelle(s): kos(YET + ['yukselt'])
# ---------------- klasik komutlar
def c_dir(s):
    a, f = ayir(s); hedef = a[0] if a else '.'; p = yol(hedef)
    if any(c in hedef for c in '*?'): l = [(x, os.path.basename(x)) for x in sorted(glob.glob(p))]; k = os.path.dirname(p)
    elif os.path.isdir(p):
        k = p
        try: l = [(p, '.'), (os.path.dirname(p), '..')] * (p != '/') + [(os.path.join(p, x), x) for x in sorted(os.listdir(p), key=str.casefold) if '/a' in f or not x.startswith('.')]
        except PermissionError: return hata('Erişim engellendi.')
    elif os.path.exists(p): l = [(p, os.path.basename(p))]; k = os.path.dirname(p)
    else: l = []; k = p
    if '/b' in f: print('\n'.join(n for _, n in l if n not in ('.', '..'))); return
    print(f' C sürücüsündeki birimin adı FATEM\n Birim Seri Numarası: FA7E-2026\n\n {win(k)} dizini\n')
    if not l: return hata('Dosya Bulunamadı')
    df = dd = t = 0
    for x, n in l:
        try: st = os.stat(x)
        except OSError: st = os.lstat(x)
        z = datetime.datetime.fromtimestamp(st.st_mtime).strftime('%d.%m.%Y  %H:%M')
        if os.path.isdir(x): dd += 1; print(f'{z}    <DIR>          {n}')
        else: df += 1; t += st.st_size; print(f'{z}    {bin_(st.st_size):>14} {n}')
    print(f'{df:>16} Dosya {bin_(t):>18} bayt\n{dd:>16} Dizin {bin_(shutil.disk_usage("/").free):>18} bayt boş')
def c_cd(s):
    s = re.sub(r'^/d\s+', '', s.strip(), flags=re.I)
    if not s: return print(win('.'))
    p = yol(s)
    if not os.path.isdir(p): return hata('Sistem belirtilen yolu bulamıyor.')
    try: os.chdir(p)
    except PermissionError: hata('Erişim engellendi.')
def c_cls(s): print('\033[2J\033[3J\033[H', end='')
def c_echo(s):
    global yanki
    if s.lower() in ('on', 'off'): yanki = s.lower() == 'on'; return
    print(s if s else 'ECHO açık.' if yanki else 'ECHO kapalı.')
def c_type(s):
    for x in ayir(s)[0]:
        l = esle(x)
        if not l: hata('Sistem belirtilen dosyayı bulamıyor.')
        for p in l:
            if os.path.isdir(p): hata('Erişim engellendi.')
            else: print(open(p, errors='replace').read(), end=''); print()
def _kop(s, f, ad):
    a = ayir(s)[0]
    if not a: return hata('Komutun sözdizimi yanlış.')
    l = esle(a[0]); h = yol(a[1]) if len(a) > 1 else os.getcwd(); n = 0
    if not l: return hata('Sistem belirtilen dosyayı bulamıyor.')
    for p in l:
        if f is shutil.copy2 and os.path.isdir(p): continue
        t = os.path.join(h, os.path.basename(p)) if os.path.isdir(h) else h
        if os.path.abspath(t) == os.path.abspath(p): hata('Dosya kendi üzerine kopyalanamaz.'); continue
        if os.path.isfile(t) and not sor(f'{os.path.basename(t)} üzerine yazılsın mı (E/H)? '): continue
        f(p, t); n += 1
    print(f'{n:>9} dosya {ad}.')
def c_copy(s): _kop(s, shutil.copy2, 'kopyalandı')
def c_move(s): _kop(s, shutil.move, 'taşındı')
def c_xcopy(s):
    a = ayir(s)[0]
    if len(a) < 2: return hata('Kullanım:  xcopy <kaynak> <hedef>')
    shutil.copytree(yol(a[0]), yol(a[1]), dirs_exist_ok=True); print('Kopyalandı.')
def c_del(s):
    a, f = ayir(s)
    if not a: return hata('Komutun sözdizimi yanlış.')
    for x in a:
        l = [p for p in esle(x) if not os.path.isdir(p)]
        if not l: hata(f'{win(yol(x))} bulunamadı.'); continue
        if len(l) > 1 and '/q' not in f and not sor(f'{len(l)} dosya silinsin mi (E/H)? '): continue
        for p in l: os.remove(p)
def c_ren(s):
    a = ayir(s)[0]
    if len(a) != 2: return hata('Komutun sözdizimi yanlış.')
    p = yol(a[0]); t = os.path.join(os.path.dirname(p), a[1])
    if not os.path.exists(p): return hata('Sistem belirtilen dosyayı bulamıyor.')
    if os.path.exists(t): return hata('Aynı adda bir dosya zaten var.')
    os.rename(p, t)
def c_md(s):
    a = ayir(s)[0]
    if not a: return hata('Komutun sözdizimi yanlış.')
    for x in a:
        p = yol(x)
        if os.path.exists(p): hata(f'{x} alt dizini veya dosyası zaten var.')
        else: os.makedirs(p)
def c_rd(s):
    a, f = ayir(s)
    if not a: return hata('Komutun sözdizimi yanlış.')
    for x in a:
        p = yol(x)
        if not os.path.isdir(p): hata('Sistem belirtilen dosyayı bulamıyor.')
        elif p in ('/', '/home', EV) : hata('Bu dizin silinemez.')
        elif '/s' in f:
            if '/q' in f or sor(f'{x} ve içindeki her şey silinsin mi (E/H)? '): shutil.rmtree(p)
        elif os.listdir(p): hata('Dizin boş değil. (İçindekilerle silmek için: rd /s)')
        else: os.rmdir(p)
def c_tree(s):
    p = yol(ayir(s)[0][0]) if ayir(s)[0] else '.'; kos(['tree', '-d', '-L', '3', p])
def c_ver(s): print('\nFATEM OS [Sürüm ' + ortak.SURUM + ']\nÇekirdek: Linux ' + os.uname().release + '\n')
def c_date(s): print('Geçerli tarih: ' + datetime.date.today().strftime('%d.%m.%Y'))
def c_time(s): print('Geçerli saat: ' + datetime.datetime.now().strftime('%H:%M:%S,%f')[:-4])
def c_ipconfig(s):
    print('\nFATEM IP Yapılandırması\n')
    for r in ortak.cikti('ip -o -4 addr show').splitlines():
        p = r.split()
        if p[1] == 'lo': continue
        n = int(p[3].split('/')[1]); m = '.'.join(str((0xffffffff << (32 - n) >> x) & 255) for x in (24, 16, 8, 0))
        g = re.search(r'default via (\S+)', ortak.cikti('ip route')); mac = open(f'/sys/class/net/{p[1]}/address').read().strip().upper().replace(':', '-')
        print(f'Ethernet bağdaştırıcısı {p[1]}:\n')
        if '/all' in s.lower(): print(f'   Fiziksel Adres. . . . . . . . . . : {mac}')
        print(f'   IPv4 Adresi . . . . . . . . . . . : {p[3].split("/")[0]}\n   Alt Ağ Maskesi. . . . . . . . . . : {m}\n   Varsayılan Ağ Geçidi. . . . . . . : {g[1] if g else ""}\n')
def c_ping(s):
    a = arg(s); n = '4'
    if '-t' in a: a.remove('-t'); n = None
    if '-n' in a: i = a.index('-n'); n = a[i + 1]; del a[i:i + 2]
    if not a: return hata('Kullanım:  ping [-t] [-n sayı] <adres>')
    kos(['ping', *(['-c', n] if n else []), a[0]])
def c_tasklist(s):
    print(f'{"Görüntü Adı":<28}{"PID":>8} {"Bellek":>14}\n' + '=' * 27 + ' ' + '=' * 8 + ' ' + '=' * 14)
    for r in ortak.cikti('ps -eo comm:40,pid,rss --sort=-rss').splitlines()[1:]:
        p = r.rsplit(None, 2)
        if p[2] != '0': print(f'{p[0].strip()[:27]:<28}{p[1]:>8} {bin_(int(p[2])):>12} K')
def c_taskkill(s):
    m = re.search(r'/pid\s+(\d+)', s, re.I); i = re.search(r'/im\s+(\S+)', s, re.I)
    if m: r = subprocess.run(['kill', *(['-9'] if '/f' in s.lower() else []), m[1]], capture_output=True)
    elif i: r = subprocess.run(['pkill', *(['-9'] if '/f' in s.lower() else []), '-x', re.sub(r'\.exe$', '', i[1], flags=re.I)[:15]], capture_output=True)
    else: return hata('Kullanım:  taskkill /pid <no>   veya   taskkill /im <ad>')
    print('BAŞARILI: İşlem sonlandırıldı.' if r.returncode == 0 else 'HATA: İşlem bulunamadı.')
def c_systeminfo(s):
    cpu = re.search(r'model name\s*: (.*)', open('/proc/cpuinfo').read()); m = dict(re.findall(r'(\w+):\s+(\d+)', open('/proc/meminfo').read())); d = shutil.disk_usage('/')
    for a, b in (('Bilgisayar Adı', socket.gethostname()), ('İşletim Sistemi', 'FATEM OS ' + ortak.SURUM), ('Çekirdek', 'Linux ' + os.uname().release), ('BIOS', 'FATEM BIOS 1.0'),
                 ('Sistem Modeli', ortak.cikti('cat /sys/class/dmi/id/product_name')), ('İşlemci', f'{cpu[1] if cpu else "?"} ({os.cpu_count()} çekirdek)'),
                 ('Toplam Bellek', f'{int(m["MemTotal"]) >> 10} MB'), ('Kullanılabilir Bellek', f'{int(m["MemAvailable"]) >> 10} MB'), ('Disk (C:)', f'{d.free / 1e9:.1f} GB boş / {d.total / 1e9:.1f} GB'),
                 ('IP Adresi', (ortak.ip()[1] or 'yok').split('/')[0])): print(f'{a + ":":<26}{b}')
def c_shutdown(s):
    t = re.search(r'/t\s+(\d+)', s); k = 'reboot' if '/r' in s else 'poweroff' if '/s' in s else None
    if not k: return print('Kullanım:  shutdown /s (kapat)   /r (yeniden başlat)   /t <saniye>')
    n = int(t[1]) if t else 0; print(f'{n} saniye sonra. İptal için Ctrl+C.' if n else 'Kapatılıyor...')
    try: time.sleep(n)
    except KeyboardInterrupt: return print('İptal edildi.')
    kos(YET + ['guc', k])
R = [(0, 0, 0), (0, 0, 128), (0, 128, 0), (0, 128, 128), (160, 0, 0), (128, 0, 128), (150, 130, 0), (204, 204, 204), (128, 128, 128), (60, 100, 255), (0, 230, 0), (0, 230, 230), (255, 70, 70), (255, 80, 255), (255, 255, 80), (255, 255, 255)]
def c_color(s):
    s = s.strip() or '07'
    if not re.match(r'^[0-9a-fA-F]{1,2}$', s): return print('Kullanım:  color <arka><yazı>   Örnek: color 0A\n 0 Siyah 1 Lacivert 2 Yeşil 3 Turkuaz 4 Kırmızı 5 Mor 6 Sarı 7 Beyaz\n 8 Gri 9 Mavi A Açık Yeşil B Açık Turkuaz C Açık Kırmızı D Pembe E Açık Sarı F Parlak Beyaz')
    s = s.zfill(2); a, y = R[int(s[0], 16)], R[int(s[1], 16)]
    print('\033]10;#%02x%02x%02x\007\033]11;#%02x%02x%02x\007' % (*y, *a), end='')
def c_title(s): print(f'\033]0;{s}\007', end='')
def c_set(s):
    if '=' in s: k, v = s.split('=', 1); cev[k.strip()] = v; return
    for k in sorted(cev):
        if k.lower().startswith(s.lower()): print(f'{k}={cev[k]}')
def c_prompt(s):
    global istem; istem = s or '$P$G'
def c_start(s):
    a = arg(s)
    if not a: return ortak.calistir(['fatem-cmd'])
    if re.match(r'^(https?://|www\.)', a[0]): return ortak.calistir(['fatem-internet', a[0]])
    p = yol(a[0]); u = UYG.get(re.sub(r'\.exe$', '', a[0].lower()), a[0])
    if os.path.exists(p): subprocess.Popen(['xdg-open', p], start_new_session=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    elif shutil.which(u.split()[0]): ortak.calistir(u.split() + a[1:])
    else: hata(f"'{a[0]}' bulunamadı.")
def c_explorer(s): ortak.calistir(['thunar', yol(s) if s else EV])
def c_notepad(s): ortak.calistir(['mousepad', *([yol(s)] if s else [])])
def c_find(s):
    m = re.match(r'(/i\s+)?"?([^"]+?)"?\s+(\S+)$', s, re.I)
    if not m: return hata('Kullanım:  find "metin" dosya')
    kos(['grep', *(['-i'] if m[1] else []), '--', m[2], yol(m[3])])
def c_pause(s):
    print('Devam etmek için Enter tuşuna basın . . .', end='', flush=True)
    try: input()
    except (EOFError, KeyboardInterrupt): print()
def c_matrix(s):
    try:
        w, h = shutil.get_terminal_size(); y = [random.randint(-h, h) for _ in range(w)]; print('\033[2J\033[?25l', end='')
        while True:
            o = ''
            for x in range(0, w, 2):
                for d, r in ((0, '97'), (1, '92'), (6, '32')):
                    if 0 < y[x] - d <= h: o += f'\033[{y[x]-d};{x+1}H\033[{r}m{chr(random.randint(33, 126))}'
                if 0 < y[x] - 16 <= h: o += f'\033[{y[x]-16};{x+1}H '
                y[x] = y[x] + 1 if y[x] < h + 17 else random.randint(-10, 0)
            sys.stdout.write(o); sys.stdout.flush(); time.sleep(.05)
    except KeyboardInterrupt: print('\033[0m\033[?25h\033[2J\033[H', end='')
YRD = [('indir <ad>', 'Program indirir ve kurar. Örnek: indir chrome'), ('programlar', 'İndirilebilecek hazır programları listeler'), ('ara <kelime>', 'Depoda program arar'), ('kaldir <ad>', 'Programı kaldırır'), ('guncelle', 'Kurulu programları günceller'), ('surum', 'FATEM Update penceresini açar'), None,
 ('dir', 'Klasördeki dosyaları listeler'), ('cd <klasör>', 'Klasör değiştirir'), ('md / rd', 'Klasör oluşturur / siler'), ('copy / move / ren', 'Dosya kopyalar / taşır / yeniden adlandırır'), ('del', 'Dosya siler'), ('type', 'Dosyanın içeriğini gösterir'), ('find / tree', 'Metin arar / klasör ağacını gösterir'), None,
 ('ipconfig / ping', 'Ağ bilgisi / bağlantı testi'), ('systeminfo / ver', 'Sistem bilgisi'), ('tasklist / taskkill', 'Çalışan programlar / sonlandır'), ('shutdown /s /r', 'Kapatır / yeniden başlatır'), ('kilitle', 'Ekranı kilitler'), ('asistan / oyun', 'FATEM Asistan / Oyun Merkezi'), None,
 ('start <ad>', 'Program, dosya veya site açar'), ('notepad, calc, mspaint, explorer, taskmgr, control', ''), ('color, title, cls, echo, set, date, time, matrix, exit', ''), None, ('bash', 'Linux kabuğu (tüm Linux komutları burada da çalışır)')]
def c_help(s): print('\n' + '\n'.join('' if not y else f'  {y[0]:<22} {y[1]}' for y in YRD) + '\n')
def c_kilitle(s): ortak.calistir(['fatem-kilit'])
def c_surum(s): ortak.calistir(['fatem-guncelle'])
def c_yilan(s): ortak.calistir(['fatem-yilan'])
def c_asistan(s): ortak.calistir(['fatem-asistan'])
def c_oyun(s): ortak.calistir(['fatem-oyun'])
def c_exit(s): sys.exit(0)
def c_rem(s): pass
def bat(p):
    global yanki; e = yanki
    for r in open(p, errors='replace').read().splitlines():
        r = r.strip()
        if r and not r.startswith((':', '::')): isle(r.lstrip('@'))
    yanki = e
KOM = {k[2:]: v for k, v in globals().items() if k.startswith('c_')}
KOM.update({'install': c_indir, 'uninstall': c_kaldir, 'remove': c_kaldir, 'search': c_ara, 'lock': c_kilitle, 'programs': c_programlar, 'assistant': c_asistan, 'winget': c_indir, 'kur': c_indir, 'kaldır': c_kaldir, 'güncelle': c_guncelle, 'chdir': c_cd, 'mkdir': c_md, 'rmdir': c_rd, 'erase': c_del, 'rename': c_ren, 'clear': c_cls, 'yardim': c_help, 'yardım': c_help, '?': c_help, 'hostname': lambda s: print(socket.gethostname()), 'whoami': lambda s: print(f'fatem\\{KUL}'), 'findstr': c_find, 'tracert': lambda s: kos(['traceroute', *arg(s)]), 'nslookup': lambda s: kos(['host', *arg(s)]), 'vol': lambda s: print(' C sürücüsündeki birimin adı FATEM\n Birim Seri Numarası: FA7E-2026'), 'path': lambda s: print('PATH=' + cev['PATH'])})
def isle(l):
    global son
    l = l.strip(); son = 0
    if not l: return
    if re.search(r'\s&&?\s', l) and '"' not in l and l.split()[0].lower() in KOM:
        for x in re.split(r'\s&&?\s', l):
            isle(x)
            if son and '&&' in l: break
        return
    ham = l; l = re.sub(r'%(\w+)%', lambda m: cev.get(m[1], cev.get(m[1].upper(), {'CD': win('.'), 'USERNAME': 'FATEM', 'USERPROFILE': win(EV), 'DATE': time.strftime('%d.%m.%Y'), 'TIME': time.strftime('%H:%M:%S'), 'RANDOM': str(random.randint(0, 32767))}.get(m[1].upper(), m[0]))), l)
    if re.match(r'^[a-zA-Z]:$', l): return None if l[0] in 'cC' else hata('Sistem belirtilen sürücüyü bulamıyor.')
    m = re.match(r'^(cd|echo|md|rd|dir|type)([.\\/].*)$', l, re.I); l = f'{m[1]} {m[2][1:] if m[1].lower() == "echo" else m[2]}' if m else l
    k, _, a = l.partition(' '); n = re.sub(r'\.exe$', '', k.lower().replace('i̇', 'i')); a = a.strip()
    if n in KOM:
        y = re.match(r'^((?:"[^"]*"|[^">|])*?)\s*(>>?|\|)\s*(.+)$', a)
        if y and n not in ('indir', 'set'):
            b = io.StringIO()
            with contextlib.redirect_stdout(b): KOM[n](y[1])
            if y[2] == '|': return kos(re.sub(r'^\s*(find|findstr)\s+(/i\s+)?', 'grep -i ', y[3]), input=b.getvalue(), text=True)
            open(yol(y[3]), 'a' if y[2] == '>>' else 'w').write(b.getvalue()); return
        if a == '/?': return c_help('')
        return KOM[n](a)
    u = UYG.get(n)
    if u:
        if shutil.which(u.split()[0]): return ortak.calistir(u.split() + arg(a)) and None
        return hata(f"{k} kurulu değil. Kurmak için:  indir {n}")
    p = yol(k)
    if os.path.isfile(p) and p.lower().endswith(('.bat', '.cmd')): return bat(p)
    if os.path.isfile(p) and p.lower().endswith('.exe'):
        return kos(['wine', p, *arg(a)]) if shutil.which('wine') else hata('.exe çalıştırmak için önce:  indir wine')
    if os.path.isfile(p) and os.access(p, os.X_OK) and ('/' in k or '\\' in k): return kos([p, *arg(a)])
    if shutil.which(k) or k in ('bash', 'export', 'for', 'if', 'while'): return kos(ham)
    if os.path.isfile(os.path.join(os.getcwd(), k)) or os.path.isfile(p): return c_start(l)
    hata(f"'{k}' iç ya da dış komut, çalıştırılabilir\nprogram ya da toplu iş dosyası olarak tanınmıyor. (Komut listesi için: help)", 9009)
def tamam(t, i):
    b = readline.get_line_buffer()
    if ' ' not in b: l = [k + ' ' for k in sorted(KOM) if k.startswith(t.lower())]
    elif b.split()[0].lower() in ('indir', 'kaldir'): l = [k for k in katalog.K if k.startswith(t)]
    else:
        d, s = os.path.split(t.replace('\\', '/')); q = yol(d) if d else os.getcwd()
        try: l = [os.path.join(d, x).replace('/', '\\') for x in sorted(os.listdir(q)) if x.casefold().startswith(s.casefold()) and not x.startswith('.')]
        except OSError: l = []
    return l[i] if i < len(l) else None
def main():
    if len(sys.argv) > 1 and sys.argv[1] == '-c': isle(' '.join(sys.argv[2:])); return son
    readline.set_completer(tamam); readline.set_completer_delims(' '); readline.parse_and_bind('tab: menu-complete')
    try: readline.read_history_file(EV + '/.fatem_gecmis')
    except OSError: pass
    print('FATEM OS [Sürüm ' + ortak.SURUM + ']\nHoş geldiniz. Komutlar için "help", program kurmak için örneğin "indir chrome" yazın.')
    bas = sys.argv[2:] if len(sys.argv) > 2 and sys.argv[1] == '-k' else None
    while True:
        try:
            i = istem.replace('$P', win('.')).replace('$G', '>').replace('$T', time.strftime('%H:%M:%S')).replace('$_', '\n').replace('$p', win('.')).replace('$g', '>')
            if bas: l = ' '.join(bas); bas = None; print('\n' + i + l)
            else: print(); l = input(i if yanki else '')
            isle(l)
        except KeyboardInterrupt: print('^C')
        except EOFError: break
        except SystemExit: break
        except PermissionError: hata('Erişim engellendi.')
        except Exception as e: hata(f'Hata: {e}')
        try: readline.write_history_file(EV + '/.fatem_gecmis')
        except OSError: pass
    return 0
if __name__ == '__main__': sys.exit(main())
