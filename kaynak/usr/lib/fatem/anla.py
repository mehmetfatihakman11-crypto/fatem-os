# FATEM Asistan: yazıyı anlayan kurallar. İnternetsiz çalışır. Türkçe ve İngilizce.
import re, ast, operator, os, time, shutil, datetime
import katalog, ortak
from dil import tr_, GUNLER, AYLAR
H = str.maketrans('çğıöşüâîû', 'cgiosuaiu')
def sade(s): return re.sub(r'\s+', ' ', re.sub(r"[?!,;]|(?<=\w)['’]\w+", ' ', s.replace('İ', 'i').replace('I', 'ı').lower() if re.search('[ıİğşçöü]', s) else s.lower()).translate(H)).strip(' .')
U = {'chrome': 'google-chrome-stable', 'not defteri': 'mousepad', 'notepad': 'mousepad', 'hesap makinesi': 'galculator', 'calculator': 'galculator', 'paint': 'mtpaint', 'cmd': 'fatem-cmd', 'komut istemi': 'fatem-cmd', 'command prompt': 'fatem-cmd', 'terminal': 'fatem-cmd',
     'denetim masasi': 'fatem-control', 'ayarlar': 'fatem-control', 'settings': 'fatem-control', 'control panel': 'fatem-control', 'gorev yoneticisi': 'xfce4-taskmanager', 'task manager': 'xfce4-taskmanager', 'dosyalar': 'thunar', 'dosya gezgini': 'thunar', 'files': 'thunar', 'file explorer': 'thunar',
     'magaza': 'fatem-magaza', 'store': 'fatem-magaza', 'yilan': 'fatem-yilan', 'snake': 'fatem-yilan', 'oyun merkezi': 'fatem-oyun', 'game center': 'fatem-oyun', 'internet': 'fatem-internet', 'tarayici': 'fatem-internet', 'browser': 'fatem-internet', 'firefox': 'firefox', 'steam': 'steam', 'discord': 'discord', 'vlc': 'vlc', 'mayin tarlasi': 'gnome-mines', 'mines': 'gnome-mines', 'solitaire': 'sol'}
SITE = {'youtube': 'https://www.youtube.com', 'google': 'https://www.google.com', 'gmail': 'https://mail.google.com', 'claude': 'https://claude.ai', 'whatsapp': 'https://web.whatsapp.com', 'instagram': 'https://www.instagram.com', 'wikipedia': 'https://www.wikipedia.org', 'vikipedi': 'https://tr.wikipedia.org', 'github': 'https://github.com', 'netflix': 'https://www.netflix.com', 'spotify': 'https://open.spotify.com', 'roblox': 'https://www.roblox.com', 'twitch': 'https://www.twitch.tv'}
OP = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Mod: operator.mod, ast.USub: operator.neg, ast.UAdd: operator.pos}
def hesap(s):
    def d(n):
        if isinstance(n, ast.Expression): return d(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return n.value
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow):
            a, b = d(n.left), d(n.right)
            if abs(b) > 64 or abs(a) > 1e6: raise ValueError
            return a ** b
        if isinstance(n, ast.BinOp): return OP[type(n.op)](d(n.left), d(n.right))
        if isinstance(n, ast.UnaryOp): return OP[type(n.op)](d(n.operand))
        raise ValueError
    r = d(ast.parse(s, mode='eval')); r = round(r, 10); return int(r) if r == int(r) else r
def ses(k): ortak.calistir(f'pactl set-sink-mute @DEFAULT_SINK@ {k}' if k in '01' else f'pactl set-sink-mute @DEFAULT_SINK@ 0; pactl set-sink-volume @DEFAULT_SINK@ {k}')
D_ = lambda x: x.casefold().replace('i\u0307', 'i').translate(H)
def ara_dosya(q, en=12):
    e = os.path.expanduser('~'); r = []; t0 = time.time(); q = D_(q)
    for d, a, f in os.walk(e):
        a[:] = [x for x in a if not x.startswith('.') and x != 'Ortak Klasör']
        for x in a + f:
            if not x.startswith('.') and q in D_(x): r.append(os.path.join(d, x))
            if len(r) >= en: return r
        if time.time() - t0 > 3: break
    return r
def anla(m):
    """(cevap, [(düğme, işlev)], işlev) döndürür. İşlev varsa hemen çalışır."""
    s = sade(m); C = ortak.calistir; g = lambda *p: re.search('|'.join(p), s)
    if not s: return tr_('Bir şey yaz, yardım edeyim.'), [], None
    if g(r'^(merhaba|selam|slm|hey|hi|hello|naber|gunaydin|iyi aksamlar)\b'): return tr_('Merhaba {}! Program açabilir, indirebilir, sesi ayarlayabilir, dosya bulabilirim.').format(ortak.oku()['ad']), [], None
    if g(r'^(yardim|help|ne yapabilir|neler yap|what can you)'): return tr_('Şunları deneyebilirsin:') + '\n' + '\n'.join('•  ' + tr_(x) for x in ('chrome indir', 'hesap makinesini aç', 'sesi 40 yap', 'ödev dosyasını bul', '10 dakika sonra ara ver diye hatırlat', '125 * 8 kaç', 'ekranı kilitle', 'geri yükleme noktası oluştur', "youtube'u aç")), [], None
    if g(r'^(tesekkur|sag ?ol|eyvallah|thank)'): return tr_('Rica ederim!'), [], None
    if g(r'sen kimsin|adin ne|who are you'): return tr_('Ben FATEM Asistan. İnternetsiz çalışırım, yazdıkların bilgisayarından çıkmaz.'), [], None
    x = re.search(r'(\d+)\s*(saniye|sn|second|dakika|dk|minute|min|saat|hour)s?\b.*?(?:sonra|later)?', s)
    if x and g(r'hatirlat', r'remind', r'alarm', r'uyar'):
        n = int(x[1]); k = 1 if x[2][:2] in ('sn', 'se') or x[2] == 'saniye' else 3600 if x[2] in ('saat', 'hour') else 60; mt = re.sub(r"(?i)\b(bana|bunu|remind me( to)?|in|sonra|later|diye|hatırlat\w*|hatirlat\w*|alarm( kur)?|uyar\w*)\b|\d+\s*(saniye|sn|seconds?|dakika|dk|minutes?|min|saat|hours?)", ' ', m).strip(' .,') or tr_('Zamanı geldi!'); mt = re.sub(r'^(to|that) ', '', re.sub(r'\s+', ' ', mt))
        if n * k > 86400: return tr_('En fazla 24 saat sonrasına hatırlatabilirim.'), [], None
        return tr_('Tamam, {} sonra hatırlatacağım: {}').format(x[0].split(' sonra')[0].strip(), mt), [], lambda: C(['sh', '-c', 'sleep "$1"; exec fatem-bildir "$2" "$3"', 'sh', str(n * k), tr_('Hatırlatma'), mt])
    x = re.sub(r'(kac( eder| yapar)?|hesapla|nedir|what is|calculate|=)', ' ', m.lower().translate(H)).replace('x', '*').replace('×', '*').replace('÷', '/').replace('^', '**').replace(',', '.').strip()
    if re.fullmatch(r'[\d\s.+\-*/()%]+', x) and re.search(r'\d\s*[+\-*/%]+\s*\(?[\d\-]', x):
        try: return f'{x} = {hesap(x)}', [], None
        except ZeroDivisionError: return tr_('Sıfıra bölünemez.'), [], None
        except Exception: pass
    if g(r'\bses', r'volume', r'\bmute', r'sustur'):
        if g(r'sustur', r'kapat', r'\bmute'): return tr_('Ses kapatıldı.'), [], lambda: ses('1')
        x = re.search(r'(\d{1,3})', s)
        if x and not g(r'art|yukselt|azalt|kis|up|down'): n = min(100, int(x[1])); return tr_('Ses %{} yapıldı.').format(n), [], lambda: ses(f'{n}%')
        if g(r'art', r'yukselt', r' ac', r'\bup', r'louder'): return tr_('Ses artırıldı.'), [], lambda: ses('+15%')
        if g(r'azalt', r'kis', r'down', r'quiet'): return tr_('Ses azaltıldı.'), [], lambda: ses('-15%')
    if g(r'kilitle', r'\block\b'): return tr_('Ekran kilitleniyor.'), [], lambda: C(['fatem-kilit'])
    if g(r'yeniden baslat', r'restart', r'reboot'): return tr_('Bilgisayar yeniden başlatılsın mı?'), [(tr_('Yeniden başlat'), lambda: C(ortak.YETKI + ['guc', 'reboot']))], None
    if g(r'(bilgisayar|pc|sistem).*kapat', r'^kapat$', r'shut ?down', r'turn off (the )?(computer|pc)'): return tr_('Bilgisayar kapatılsın mı?'), [(tr_('Kapat'), lambda: C(ortak.YETKI + ['guc', 'poweroff']))], None
    if g(r'saat kac', r'what time', r'^saat$', r'^time$'): return time.strftime('%H:%M'), [], None
    if g(r'bugun', r'tarih', r'hangi gun', r'what (day|date)', r'today'): t = datetime.date.today(); return f'{t.day} {AYLAR[t.month-1]} {t.year}, {GUNLER[t.weekday()]}', [], None
    if g(r'geri yukleme', r'restore point'): return tr_('Geri yükleme noktası oluşturuluyor. Denetim Masası > Geri Yükleme bölümünde görebilirsin.'), [(tr_('Geri Yükleme'), lambda: C(['fatem-control', 'geri']))], lambda: C(ortak.YETKI + ['nokta-olustur', tr_('Asistan ile oluşturuldu')])
    if g(r'guncelle', r'\bupdate'): return tr_('Yeni sürüm denetleniyor.'), [], lambda: C(['fatem-guncelle'])
    if g(r'ekran goruntu', r'screenshot'): return tr_('Ekran görüntüsü alınıyor.'), [], lambda: C(['xfce4-screenshooter'])
    if g(r'oyun modu', r'game mode'): k = not g(r'kapat', r'off'); return tr_('Oyun Modu açıldı.') if k else tr_('Oyun Modu kapatıldı.'), [], lambda: C(['fatem-oyun', '--ac' if k else '--kapat'])
    if g(r'\bram\b', r'bellek', r'memory', r'islemci', r'sistem bilgi', r'system info'):
        a = dict(re.findall(r'(\w+):\s+(\d+)', open('/proc/meminfo').read())); d = shutil.disk_usage('/'); return tr_('Boş bellek: {} MB / {} MB').format(int(a['MemAvailable']) >> 10, int(a['MemTotal']) >> 10) + '\n' + tr_('Boş disk: {} GB').format(round(d.free / 1e9, 1)), [], None
    if g(r'\bip\b'): return 'IP: ' + (ortak.ip()[1] or '-').split('/')[0], [], None
    if g(r'\bdil', r'language'): return tr_('Dil ayarları açılıyor.'), [], lambda: C(['fatem-control', 'dil'])
    if g(r'duvar kag', r'wallpaper', r'\btema', r'theme'): return tr_('Kişiselleştirme açılıyor.'), [], lambda: C(['fatem-control', 'kisisel'])
    x = re.search(r'^(?:google|internet|web)\w* (?:ara|search)\w* (.+)$|^(?:search|google)(?: for)? (.+)$|^(.+?) (?:google|internet)(?:da|de|te|ta)? ara\w*$', s)
    if x: import urllib.parse; q = next(y for y in x.groups() if y); return tr_('İnternette aranıyor: {}').format(q), [], lambda: C(['fatem-internet', 'https://www.google.com/search?q=' + urllib.parse.quote(q)])
    x = re.search(r'^(?:install|download|get) (.+)$|^(.+?)(?:\s+(?:programini|programi|uygulamasini|indirir misin))?\s*\b(?:indir|kur|yukle)\w*$', s); x2 = re.search(r'^(?:uninstall|remove) (.+)$|^(.+?)\s+(?:kaldir|sil)\w*$', s)
    if x:
        q = re.sub(r'(yi|yu|u|i)$', '', (x[1] or x[2]).strip()) if katalog.bul((x[1] or x[2]).strip())[1] is None else (x[1] or x[2]).strip(); n, p = katalog.bul(q)
        if p: return (tr_('{} zaten kurulu.').format(p['ad']), [], None) if katalog.kurulu(p) else (tr_('{} indiriliyor.').format(p['ad']), [], lambda: C(['fatem-cmd', 'indir', n]))
        return tr_('"{}" hazır listede yok.').format(q), [(tr_('Mağazada ara'), lambda: C(['fatem-magaza', q]))], None
    if x2:
        n, p = katalog.bul((x2[1] or x2[2]).strip())
        if p: return tr_('{} kaldırılsın mı?').format(p['ad']), [(tr_('Kaldır'), lambda: C(['fatem-cmd', 'kaldir', n]))], None
    x = re.search(r'^(?:find|locate) (.+)$|^(.+?)(?:\s+(?:dosyasini|dosyalarini|klasorunu|dosyasi|adli dosyayi))?\s+(?:bul\w*|nerede)$', s)
    if x:
        q = (x[1] or x[2]).strip(); ham = next((w for w in m.split() if sade(w).startswith(q[:4])), q) if ' ' not in q else q; l = ara_dosya(ham) or ara_dosya(q)
        return (tr_('{} dosya buldum:').format(len(l)), [(os.path.basename(p), lambda p=p: C(['xdg-open', p])) for p in l[:8]], None) if l else (tr_('"{}" adında dosya bulamadım.').format(q), [], None)
    x = re.search(r'^(?:open|launch|start|run) (.+)$|^(.+?)\s+(?:ac|acar misin|baslat|calistir)$', s); q = (x[1] or x[2]).strip() if x else s; ad = [q, re.sub(r'(yi|yu|ni|nu|i|u)$', '', q), re.sub(r'(yi|yu|ni|nu|i|u)$', '', q) + 'i']
    for a in ad:
        if a in SITE: return tr_('{} açılıyor.').format(a.capitalize()), [], lambda a=a: C(['fatem-internet', SITE[a]])
        if a in U:
            if shutil.which(U[a]): return tr_('{} açılıyor.').format(a.capitalize()), [], lambda a=a: C([U[a]])
            n, p = katalog.bul(a)
            if p: return tr_('{} kurulu değil.').format(p['ad']), [(tr_('İndir'), lambda: C(['fatem-cmd', 'indir', n]))], None
    from gi.repository import Gio
    for i in Gio.AppInfo.get_all():
        if i.should_show() and x and sade(i.get_name()) in ad: return tr_('{} açılıyor.').format(i.get_name()), [], lambda i=i: i.launch([], None)
    import urllib.parse
    return tr_('Bunu anlayamadım. İnternette arayayım mı?'), [(tr_('Google\'da ara'), lambda: C(['fatem-internet', 'https://www.google.com/search?q=' + urllib.parse.quote(m)])), (tr_('Claude\'a sor'), lambda: C(['fatem-internet', '--uygulama=https://claude.ai'])), (tr_('Yardım'), 'yardim')], None
