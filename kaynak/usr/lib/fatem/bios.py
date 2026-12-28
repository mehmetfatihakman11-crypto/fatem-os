#!/usr/bin/python3
# FATEM SETTINGS açılış denetimi ve klasik (metin) ekranı. Her açılışta masaüstünden önce çalışır; yeni ekran ayarlar.py içindedir.
import curses, json, os, re, subprocess, sys, time, hashlib, hmac, datetime, shutil, locale, glob
D = '/var/lib/fatem/bios.json'
V = dict(ses=True, ag=True, numlock=True, klavye='Dile göre', cozunurluk='Otomatik', acilis_sesi=True, hosgeldin=True, bekleme=5, parola='', oyun=False, hizli=False, logo='mavi', ses_adi='klasik', arayuz='modern')
SES = {'klasik': 'acilis', 'gaming': 'gaming-ac', 'retro': 'acilis-retro', 'sakin': 'acilis-sakin'}
def ses_dosya(a): return f"/usr/share/fatem/{SES.get(a['ses_adi'], 'acilis')}.wav"
KL = {'Dile göre': ('', ''), 'Türkçe Q': ('tr', ''), 'Türkçe F': ('tr', 'f'), 'English US': ('us', '')}
CEV = lambda v: {'Otomatik': 'Automatic', 'Dile göre': 'By language'}.get(v, v) if dil.KOD != 'tr' else v
def oku():
    a = dict(V)
    try: a.update(json.load(open(D)))
    except Exception: pass
    return a
def sh(*k):
    try: return subprocess.run(k, capture_output=True, text=True, timeout=15).stdout.strip()
    except Exception: return ''
def dosya(p):
    try: return open(p).read().strip()
    except OSError: return ''
def karma(p, t=None):
    t = t or os.urandom(12).hex(); return t + '$' + hashlib.pbkdf2_hmac('sha256', p.encode(), t.encode(), 200000).hex()
def dogru(p, k): return hmac.compare_digest(karma(p, k.split('$')[0]), k)
def uygula(a):
    os.makedirs('/run/fatem', exist_ok=True); k = KL.get(a['klavye'], ('', ''))
    open('/run/fatem/oturum', 'w').write(f"KLAVYE={k[0]}\nVARYANT={k[1]}\nNUMLOCK={int(a['numlock'])}\nCOZ={'' if a['cozunurluk'] == 'Otomatik' else a['cozunurluk']}\nACILIS_SESI={int(a['acilis_sesi'] and not a['hizli'])}\nHOSGELDIN={int(a['hosgeldin'] and not a['hizli'])}\nSES={int(a['ses'])}\nLOGO={a['logo'] if a['logo'] in ('mavi', 'neon', 'altin', 'zumrut') else 'mavi'}\nSES_DOSYA={ses_dosya(a)}\nOYUN={int(bool(a['oyun']))}\n")
    for i in glob.glob('/sys/class/net/e*'): sh('ip', 'link', 'set', os.path.basename(i), 'up' if a['ag'] else 'down')
    if not a['ag']: sh('systemctl', 'stop', 'systemd-networkd.socket', 'systemd-networkd')
def kaydet(a):
    os.makedirs('/var/lib/fatem', exist_ok=True); json.dump(a, open(D, 'w'), ensure_ascii=False); os.chmod(D, 0o600)
    if os.path.exists('/boot/grub/grub.cfg') and 'boot=live' not in dosya('/proc/cmdline'): open('/boot/grub/fatem.cfg', 'w').write(f"set timeout={1 if a['hizli'] else a['bekleme']}\n")
    os.sync()
def saat_yaz(fark):
    t = datetime.datetime.now() + datetime.timedelta(seconds=fark); sh('timedatectl', 'set-ntp', 'false'); sh('date', '-s', t.strftime('%Y-%m-%d %H:%M:%S')); sh('hwclock', '-w'); sh('timedatectl', 'set-ntp', 'true')
def cpu(): m = re.search(r'model name\s*: (.*)', dosya('/proc/cpuinfo')); return m[1] if m else 'Bilinmiyor'
def bellek(): return int(re.search(r'MemTotal:\s+(\d+)', dosya('/proc/meminfo'))[1]) // 1024
def diskler():
    l = []
    for r in sh('lsblk', '-dnbo', 'NAME,SIZE,TYPE,MODEL').splitlines():
        p = r.split(None, 3)
        if len(p) > 2 and p[2] in ('disk', 'rom') and not p[0].startswith(('loop', 'fd', 'zram', 'ram')): l.append((('DVD Sürücüsü' if p[2] == 'rom' else 'Sabit Disk') + f' ({p[0]})', f'{p[3] if len(p) > 3 else ""}  {int(p[1])/1e9:.1f} GB'.strip()))
    return l
class Ayar:
    SEK = ['Ana', 'Gelişmiş', 'Açılış', 'Güvenlik', 'Çıkış']
    def __init__(s, sc): s.sc = sc; s.a = oku(); s.t = 0; s.i = 0; s.d = diskler(); s.fark = 0; s.son = None; s.msg = ''
    def ogeler(s):
        a = s.a; n = datetime.datetime.now() + datetime.timedelta(seconds=s.fark); E = [True, False]; ek = lambda v: '[Açık]' if v else '[Kapalı]'
        O = lambda ad, k, l, y=ek: dict(ad=ad, d=f'{y(a[k])}', k=k, l=l, y='← → veya Enter: değiştir')
        if s.t == 0: return [dict(ad='İşlemci', d=cpu()[:48]), dict(ad='Çekirdek Sayısı', d=str(os.cpu_count())), dict(ad='Toplam Bellek', d=f'{bellek()} MB'), dict(ad='Açılış Türü', d='UEFI' if os.path.exists('/sys/firmware/efi') else 'Legacy')] + [dict(ad=x, d=y) for x, y in s.d] + [None, dict(ad='Sistem Saati', d=n.strftime('[%H:%M:%S]'), f=s.saat, y='Enter: saati değiştir'), dict(ad='Sistem Tarihi', d=n.strftime('[%d.%m.%Y]'), f=s.tarih, y='Enter: tarihi değiştir')]
        if s.t == 1: return [O('Ses Denetleyicisi', 'ses', E), O('Ağ Kartı', 'ag', E), None, O('Num Lock', 'numlock', E), O('Klavye Düzeni', 'klavye', list(KL), lambda v: '[' + CEV(v) + ']'), O('Ekran Çözünürlüğü', 'cozunurluk', ['Otomatik', '1024x768', '1280x720', '1366x768', '1600x900', '1920x1080'], lambda v: '[' + CEV(v) + ']')]
        if s.t == 2: return [O('Bekleme Süresi', 'bekleme', [2, 5, 10, 20], lambda v: f'[{v} saniye]'), O('Hoş Geldiniz Ekranı', 'hosgeldin', E), O('Açılış Sesi', 'acilis_sesi', E), O("Gaming Mode'da başla", 'oyun', E), O('Hızlı açılış', 'hizli', E), O('Bu ekranın görünümü', 'arayuz', ['modern', 'klasik'], lambda v: '[' + v.capitalize() + ']'), None, dict(ad='1. Açılış Aygıtı', d='Sabit Disk'), dict(ad='2. Açılış Aygıtı', d='DVD Sürücüsü')]
        if s.t == 3: return [dict(ad='Açılış Parolası', d='Ayarlı' if a['parola'] else 'Yok'), None, dict(ad='Parola Belirle', d='', f=s.parola, y='Bilgisayar açılırken bu parola sorulur'), dict(ad='Parolayı Kaldır', d='', f=lambda: s.a.update(parola=''), y='Açılış parolasını siler')]
        return [dict(ad='Değişiklikleri Kaydet ve Çık', d='', f=lambda: s.bitir(True), y='F10 ile aynı'), dict(ad='Kaydetmeden Çık', d='', f=lambda: s.bitir(False), y='Esc ile aynı'), None, dict(ad='Varsayılan Ayarları Yükle', d='', f=s.varsay, y='F9 ile aynı'), None, dict(ad='Yeniden Başlat', d='', f=lambda: s.guc('reboot')), dict(ad='Bilgisayarı Kapat', d='', f=lambda: s.guc('poweroff'))]
    def varsay(s): p = s.a['parola']; s.a = dict(V); s.a['parola'] = p
    def guc(s, k): curses.endwin(); subprocess.run(['systemctl', k]); time.sleep(60)
    def bitir(s, k):
        if s.kutu('Kaydedilip çıkılsın mı?' if k else 'Kaydetmeden çıkılsın mı?', None):
            if k:
                kaydet(s.a)
                if s.fark: saat_yaz(s.fark)
            s.son = k
    def zaman(s, f, bas):
        t = s.kutu(bas, ''); n = datetime.datetime.now() + datetime.timedelta(seconds=s.fark)
        if not t: return
        try: v = datetime.datetime.strptime(t, f)
        except ValueError: s.msg = 'Geçersiz değer'; return
        y = n.replace(hour=v.hour, minute=v.minute, second=0) if '%H' in f else n.replace(year=v.year, month=v.month, day=v.day); s.fark = (y - datetime.datetime.now()).total_seconds()
    def saat(s): s.zaman('%H:%M', 'Yeni saat (SS:DD)')
    def tarih(s): s.zaman('%d.%m.%Y', 'Yeni tarih (GG.AA.YYYY)')
    def parola(s):
        p = s.kutu('Yeni parola', '', True)
        if p and s.kutu('Parolayı tekrar yaz', '', True) == p: s.a['parola'] = karma(p); s.msg = 'Parola belirlendi. Kaydetmek için F10.'
        elif p: s.msg = 'Parolalar aynı değil'
    def kutu(s, m, deger, gizli=False):        # deger None ise Evet/Hayır
        H, W = s.sc.getmaxyx(); w = curses.newwin(7, 50, H//2-4, W//2-25); w.bkgd(' ', curses.color_pair(3)); w.keypad(True); t = ''; e = 0
        while True:
            w.erase(); w.box(); w.addstr(2, 3, m[:44])
            if deger is None:
                for q, (x, n) in enumerate(((13, ' Evet '), (27, ' Hayır '))): w.addstr(4, x, n, curses.color_pair(4) if q == e else 0)
            else: w.addstr(4, 3, ('*' * len(t) if gizli else t)[-42:].ljust(43), curses.color_pair(4))
            w.refresh()
            try: k = w.get_wch()
            except curses.error: continue
            if k in ('\n', '\r', curses.KEY_ENTER): return e == 0 if deger is None else t
            if k == '\x1b': return False if deger is None else ''
            if deger is None:
                if k in (curses.KEY_LEFT, curses.KEY_RIGHT, '\t'): e ^= 1
                if k in ('e', 'E'): return True
                if k in ('h', 'H'): return False
            elif k in (curses.KEY_BACKSPACE, '\x7f', '\b'): t = t[:-1]
            elif isinstance(k, str) and k.isprintable() and len(t) < 40: t += k
    def ciz(s):
        sc = s.sc; H, W = sc.getmaxyx(); c = curses.color_pair; w = min(W-2, 118); h = min(H-1, 42); x = (W-w)//2; y = (H-h)//2; sag = 34 if w > 90 else 26; sc.bkgd(' ', c(5)); sc.erase()
        def yaz(r, k, t, p=0, m=None):
            try: sc.addstr(y+r, x+k, t[:max(0, (m or w-k))], p)
            except curses.error: pass
        for r in range(h): yaz(r, 0, ' '*w, c(1) if r > 1 else c(2))
        yaz(0, 0, 'FATEM SETTINGS'.center(w), c(2) | curses.A_BOLD); k = 2
        for j, n in enumerate(s.SEK): yaz(1, k, f'  {n}  ', c(1) | curses.A_BOLD if j == s.t else c(2)); k += len(n)+5
        for r in range(2, h-2): yaz(r, 0, '│', c(1)); yaz(r, w-1, '│', c(1)); yaz(r, w-sag, '│', c(1))
        yaz(2, 0, '┌' + '─'*(w-sag-1) + '┬' + '─'*(sag-2) + '┐', c(1)); yaz(h-2, 0, '└' + '─'*(w-sag-1) + '┴' + '─'*(sag-2) + '┘', c(1)); l = s.ogeler(); r = 4
        for j, o in enumerate(l):
            if o:
                se = 'f' in o or 'l' in o; p = c(4) if j == s.i and se else c(6) if se else c(1); d = o['ad'].ljust(26) + ' ' + o['d']; yaz(r, 3, d.ljust(w-sag-6), p, w-sag-6)
            r += 1
        o = l[s.i]; q = o.get('y', '') if o else ''; z = 4
        for kel in re.findall(r'.{1,%d}(?:\s|$)' % (sag-5), q): yaz(z, w-sag+2, kel, c(6)); z += 1
        for j, n in enumerate(('←→  Sekme / Değer', '↑↓  Öğe seç', 'Tab Sonraki sekme', 'Enter  Değiştir', 'F9  Varsayılanlar', 'F10 Kaydet ve Çık', 'Esc Çıkış')): yaz(h-10+j, w-sag+2, n, c(1))
        yaz(h-1, 0, (s.msg or 'FATEM OS Hoş geldiniz').center(w), c(2)); sc.refresh()
    def ilk(s): l = s.ogeler(); s.i = next((j for j, o in enumerate(l) if o and ('f' in o or 'l' in o)), 0)
    def don(s):
        sc = s.sc; curses.flushinp(); curses.curs_set(0); sc.timeout(1000); sc.keypad(True)
        for n, f, b in ((1, 0, 7), (2, 7, 4), (3, 7, 1), (4, 7, 4), (5, 7, 0), (6, 4, 7)): curses.init_pair(n, f, b)
        s.ilk()
        while s.son is None:
            s.ciz()
            try: k = sc.get_wch()
            except curses.error: continue
            s.msg = ''; l = s.ogeler(); o = l[s.i]
            if k in (curses.KEY_UP, curses.KEY_DOWN):
                y = 1 if k == curses.KEY_DOWN else -1; j = s.i
                for _ in l:
                    j = (j+y) % len(l)
                    if l[j] and ('f' in l[j] or 'l' in l[j]): s.i = j; break
            elif k in (curses.KEY_LEFT, curses.KEY_RIGHT) and not (o and 'l' in o) or k in ('\t', curses.KEY_BTAB): s.t = (s.t + (-1 if k in (curses.KEY_LEFT, curses.KEY_BTAB) else 1)) % 5; s.ilk()
            elif o and 'l' in o and k in (curses.KEY_LEFT, curses.KEY_RIGHT, '\n', '+', '-'): q = o['l']; s.a[o['k']] = q[(q.index(s.a[o['k']]) + (-1 if k in (curses.KEY_LEFT, '-') else 1)) % len(q)] if s.a[o['k']] in q else q[0]
            elif k == '\n' and o and 'f' in o: o['f']()
            elif k == curses.KEY_F10: s.bitir(True)
            elif k == curses.KEY_F9: s.varsay()
            elif k == '\x1b': s.bitir(False)
        return s.son
def parola_sor(sc, k):
    curses.curs_set(0); [curses.init_pair(n, f, b) for n, f, b in ((3, 7, 1), (4, 7, 4), (5, 7, 0))]; sc.bkgd(' ', curses.color_pair(5)); sc.refresh(); s = Ayar(sc)
    for i in range(3):
        if dogru(s.kutu('Parolayı girin' if not i else 'Yanlış. Tekrar deneyin', '', True) or '', k): return True
    return False
def konsol():
    import fcntl
    try:
        with open('/dev/tty1', 'wb') as t: fcntl.ioctl(t, 0x4B3A, 0)      # KDSETMODE, KD_TEXT
    except OSError: pass
    for _ in range(40):         # grafik konsol ilk yazıda devreye girer; hazır olana kadar bekle
        if any('frame buffer' in dosya(p) and dosya(os.path.dirname(p) + '/bind') == '1' for p in glob.glob('/sys/class/vtconsole/*/name')): break
        try:
            with open('/dev/tty1', 'wb') as t: t.write(b'\r.\r')
        except OSError: pass
        time.sleep(.1)
    for _ in range(10):
        if subprocess.run(['setfont', '-C', '/dev/tty1', '/usr/share/consolefonts/Lat15-TerminusBold16.psf.gz'], capture_output=True).returncode == 0: break
        time.sleep(.3)
    sh('loadkeys', 'trq'); time.sleep(.2)
def yeni_ekran():        # kendi X ortamında açılır; açılamaz ya da çökerse False döner ve klasik ekran gelir
    for f in ('ayar-acildi', 'ayar-bitti'):
        if os.path.exists('/run/fatem/' + f): os.remove('/run/fatem/' + f)
    try: subprocess.run(['xinit', '/usr/bin/python3', '/usr/lib/fatem/ayarlar.py', '--', '/usr/bin/Xorg', ':5', 'vt8', '-nolisten', 'tcp', '-background', 'none'], env={**os.environ, 'HOME': '/root', 'LANG': 'C.UTF-8', 'XDG_RUNTIME_DIR': '/run/fatem', 'NO_AT_BRIDGE': '1'}, stdin=subprocess.DEVNULL)
    except OSError: return False
    return os.path.exists('/run/fatem/ayar-bitti')
def sayac(n=None):       # masaüstü arka arkaya açılamazsa kurtarma bölümü kendiliğinden gelir
    f = '/var/lib/fatem/acilis-sayac'
    if n is None: return int(dosya(f)) if dosya(f).isdigit() else 0
    try: open(f, 'w').write(str(n))
    except OSError: pass
    return n
def main():
    locale.setlocale(locale.LC_ALL, 'C.UTF-8'); os.environ.setdefault('ESCDELAY', '60'); os.environ['TERM'] = 'linux'; a = oku(); ko = dosya('/proc/cmdline').split(); ist = 'fatem.bios' in ko or 'fatem.ayar' in ko or '--ayar' in sys.argv; os.makedirs('/run/fatem', exist_ok=True); canli = 'boot=live' in ko
    if os.path.exists('/var/lib/fatem/ayar-iste'): os.remove('/var/lib/fatem/ayar-iste'); ist = True
    if not canli and not ist and sayac(sayac()+1) >= 4: open('/run/fatem/kurtarma', 'w').write('acilmadi'); ist = True
    if ist: sayac(0)
    if ist or a['parola']:
        sh('plymouth', 'quit'); sh('chvt', '1'); sh('dmesg', '-n', '1'); konsol(); sys.stdout.write('\033%G\033[2J\033[H'); sys.stdout.flush()
        if a['parola'] and not curses.wrapper(parola_sor, a['parola']): subprocess.run(['systemctl', 'poweroff']); time.sleep(60)
        if ist:
            if a['arayuz'] != 'modern' or not yeni_ekran(): sh('chvt', '1'); konsol(); curses.wrapper(lambda sc: Ayar(sc).don())
            a = oku()
        sys.stdout.write('\033[2J\033[H'); sys.stdout.flush()
    uygula(a)
if __name__ == '__main__': main()
