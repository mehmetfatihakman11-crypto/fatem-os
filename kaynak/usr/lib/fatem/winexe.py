# FATEM OS: Windows programlarını tanıma, kurma ve çalıştırma (Wine)
import os, re, struct, subprocess, glob, time, shutil, mmap, hashlib, json
import ortak
from dil import tr_
EV = os.path.expanduser('~'); ON = os.environ.get('WINEPREFIX') or EV + '/.wine'; C = ON + '/drive_c'
UYG = EV + '/.local/share/applications'; SIM = EV + '/.local/share/icons/fatem-win'; KAY = EV + '/.cache/fatem/win'
UZ = ('.exe', '.msi'); LINUX = ('.deb', '.appimage')
# Linux sürümü olanlar: Windows kurulumu yerine bu kurulur
ESLER = ((r'steam_?setup|^steam( client)?( bootstrapper)?$', 'steam'), (r'^discord(setup)?\b', 'discord'), (r'chrome_?setup|googlechrome|^google (chrome|update|installer)', 'chrome'), (r'^firefox[ _-]?(setup|installer)?|^mozilla firefox', 'firefox'),
         (r'vscode(user)?_?setup|^(microsoft )?visual studio code', 'vscode'), (r'^vlc([-_ ]|$)', 'vlc'), (r'^gimp[-_ ]', 'gimp'), (r'^blender[-_ ]', 'blender'), (r'^obs[-_ ]studio', 'obs'), (r'^libreoffice', 'libreoffice'), (r'^audacity', 'audacity'), (r'^inkscape', 'inkscape'), (r'^krita', 'krita'), (r'^supertuxkart', 'kart'))
OLMAZ = ((r'valorant|vanguard|riot ?client', 'Valorant'), (r'roblox', 'Roblox'), (r'fortnite', 'Fortnite'), (r'faceit', 'FACEIT'), (r'easyanticheat|battleye', 'EasyAntiCheat / BattlEye'))
def olmaz_mi(*ad):
    for d, a in OLMAZ:
        if any(re.search(d, (x or '').lower()) for x in ad): return a
def es(*ad):
    for d, k in ESLER:
        if any(re.search(d, (x or '').strip().lower()) for x in ad): return k
def surucu_mu(*ad): return any(re.search(r'\bdrivers?\b|geforce (game ready|experience)|adrenalin|chipset|directx end-user', (x or '').lower()) for x in ad)
def hazir(): return shutil.which('wine') is not None and any(os.path.exists(x) for x in ('/usr/lib/i386-linux-gnu/wine/i386-unix/ntdll.so', '/usr/lib/wine/i386-unix/ntdll.so'))
def kap_hazir(): return os.path.exists(ON + '/.fatem')
def _bilgi(m, ad):        # sürüm kaynağındaki metin (ProductName, FileDescription)
    k = ad.encode('utf-16-le') + b'\0\0'; i = m.rfind(k)
    if i < 0: return ''
    i += len(k); i += (-i) % 2 and 1; s = m[i:i+200]
    while s[:2] == b'\0\0': s = s[2:]
    j = next((n for n in range(0, len(s)-1, 2) if s[n:n+2] == b'\0\0'), len(s)); t = s[:j].decode('utf-16-le', 'ignore').strip()
    return t if t.isprintable() else ''
def tani(p):
    'dict(ad, tur, bit, net, kurulum, oyun) ya da None. tur: inno nsis msi burn squirrel elle program'
    b = os.path.basename(p); sade = re.sub(r'[-_. ]*(setup|install(er)?|kurulum|x64|x86|win(dows)?(32|64)?|v?\d+(\.\d+)+)(?=[-_. ]|$)', '', os.path.splitext(b)[0], flags=re.I).strip(' -_.') or os.path.splitext(b)[0]
    if sade.lower() in ('setup', 'install', 'installer', 'autorun', 'kur', 'kurulum'): sade = os.path.basename(os.path.dirname(os.path.abspath(p))) or sade
    r = dict(ad=sade, tur='program', bit=32, net=False, kurulum=False, oyun=False, dosya=p, urun='')
    with open(p, 'rb') as f:
        bas = f.read(8)
        if bas[:4] == b'\xd0\xcf\x11\xe0' and p.lower().endswith('.msi'): r.update(tur='msi', kurulum=True); return r
        if bas[:2] != b'MZ' or os.path.getsize(p) < 256: return None
        with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as tum:
            n = len(tum); m = tum[:min(n, 24 << 20)]; o = struct.unpack_from('<I', m, 0x3c)[0]
            if o+0x100 > len(m) or m[o:o+4] != b'PE\0\0': r.update(bit=16 if m[o:o+2] == b'NE' else 0); return r if r['bit'] else None
            mak, sek = struct.unpack_from('<HH', m, o+4); ops = o+24; art = struct.unpack_from('<H', m, ops)[0] == 0x20b; r['bit'] = 64 if art else 32
            if mak not in (0x14c, 0x8664): r['bit'] = -1; return r                 # ARM
            d = ops+(112 if art else 96); r['net'] = d+15*8 <= len(m) and struct.unpack_from('<II', m, d+14*8)[0] != 0
            isl = m[ops+struct.unpack_from('<H', m, o+20)[0]:][:sek*40]; bolum = [isl[i*40:i*40+8].rstrip(b'\0') for i in range(sek)]; u = _bilgi(m, 'ProductName') or _bilgi(m, 'FileDescription'); r['urun'] = u
            if any(max(struct.unpack_from('<II', isl, i*40+16)[:1]) and sum(struct.unpack_from('<II', isl, i*40+16)) > n for i in range(sek)): return None       # eksik inmiş
            if b'.wixburn' in bolum: r['tur'] = 'burn'
            elif b'JR.Inno.Setup' in m or b'Inno Setup Setup Data' in m or b'Inno Setup' in m[:4 << 20]: r['tur'] = 'inno'
            elif b'Nullsoft.NSIS' in m or b'NullsoftInst' in m: r['tur'] = 'nsis'
            elif b'SquirrelTemp' in m or 'SquirrelTemp'.encode('utf-16-le') in m: r['tur'] = 'squirrel'
            elif b'InstallShield' in m[:8 << 20] or 'InstallShield'.encode('utf-16-le') in m or b'7-Zip SFX' in m or b'WinRAR SFX' in m or b'WiseMain' in m or re.search(r'(^|[^a-z])(setup|install(er)?|kurulum|autorun)([^a-z]|$)', re.sub(r'([a-z0-9])([A-Z])', r'\1 \2', os.path.splitext(b)[0]).lower()): r['tur'] = 'elle'
            if r['tur'] == 'inno' and b'unins' in b.lower().encode(): r['tur'] = 'program'
            r['kurulum'] = r['tur'] != 'program'
            if u and not re.search(r'install|setup|sfx|bootstrap|nullsoft', u, re.I) and 2 < len(u) < 60: r['ad'] = u
            kucuk = m.lower(); r['oyun'] = not r['kurulum'] and any(x in kucuk for x in (b'd3d8.dll', b'd3d9.dll', b'd3d10', b'd3d11.dll', b'd3d12.dll', b'ddraw.dll', b'vulkan-1.dll', b'unityplayer.dll')) and any(x in kucuk for x in (b'dinput', b'xinput', b'dsound.dll', b'unityplayer.dll', b'steam_api'))
    return r
def ortam(**k): return {**os.environ, 'WINEPREFIX': ON, 'WINEDLLOVERRIDES': 'winemenubuilder.exe=d', 'WINEDEBUG': 'fixme-all', **k}
def kos(*a, sure=None, env=None, cwd=None, cikti=None):
    try: return subprocess.run(['wine', *a], env=env or ortam(), cwd=cwd or EV, stdin=subprocess.DEVNULL, stdout=cikti or subprocess.DEVNULL, stderr=subprocess.STDOUT if cikti else subprocess.DEVNULL, timeout=sure).returncode
    except subprocess.TimeoutExpired: return -9
def kap_kur():            # Windows klasörünü (C:) hazırla
    if kap_hazir(): return True
    e = ortam(WINEDLLOVERRIDES='mscoree=;mshtml=;winemenubuilder.exe=d', WINEDEBUG='-all'); kos('wineboot', '-i', sure=900, env=e); subprocess.run(['wineserver', '-w'], env=e, timeout=300)
    if not os.path.exists(C + '/windows/system32'): return False
    for d in glob.glob(C + '/users/*/Desktop'):       # masaüstü kısayollarını FATEM kendisi koyar
        if os.path.islink(d): os.remove(d); os.mkdir(d)
    kos('reg', 'add', r'HKCU\Software\Wine\WineDbg', '/v', 'ShowCrashDialog', '/t', 'REG_DWORD', '/d', '0', '/f', env=e); open(ON + '/.fatem', 'w').close(); return True
SESSIZ = {'inno': ['/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/SP-'], 'nsis': ['/S'], 'burn': ['/quiet', '/norestart'], 'squirrel': ['--silent']}
def kur_komutu(t, sessiz):
    if t['tur'] == 'msi': return ['msiexec', '/i', win(t['dosya']), *(['/qn', '/norestart', 'ALLUSERS=1'] if sessiz else [])]
    return [t['dosya'], *(SESSIZ.get(t['tur'], []) if sessiz else [])]
def win(p):
    p = os.path.realpath(p); c = os.path.realpath(C); return 'C:' + p[len(c):].replace('/', '\\') if p.startswith(c + '/') else 'Z:' + p.replace('/', '\\')
def unix(w):              # C:\Program Files\x.exe -> gerçek yol (büyük küçük harf ayırmadan)
    m = re.match(r'^([A-Za-z]):[\\/]*(.*)$', w or '')
    if not m: return None
    y = os.path.join(ON, 'dosdevices', m[1].lower() + ':')
    for x in re.split(r'[\\/]+', m[2]):
        if not x: continue
        if not os.path.exists(y + '/' + x):
            try: x = next(q for q in os.listdir(y) if q.lower() == x.lower())
            except (StopIteration, OSError): return None
        y += '/' + x
    return y if os.path.exists(y) else None
def lnk(p):
    'Kısayolun hedefi (gerçek yol) ya da None'
    try: b = open(p, 'rb').read()
    except OSError: return None
    if len(b) < 78 or b[:4] != b'L\0\0\0': return None
    f = struct.unpack_from('<I', b, 20)[0]; i = 76
    if f & 1: i += 2+struct.unpack_from('<H', b, i)[0]
    try:
        if f & 2:
            boy, bas, bay, vo, lo, no, so = struct.unpack_from('<7I', b, i)
            if bas >= 0x24:
                lu = struct.unpack_from('<I', b, i+28)[0]
                if lu: j = i+lu; k = j; 
                while lu and b[k:k+2] not in (b'\0\0', b''): k += 2
                if lu: return unix(b[j:k].decode('utf-16-le', 'ignore'))
            if bay & 1: return unix(b[i+lo:b.index(b'\0', i+lo)].decode('cp1254', 'ignore'))
    except (struct.error, ValueError, IndexError): pass
def lnk_ek(p):
    'Kısayoldaki (çalışma klasörü, seçenekler)'
    try:
        b = open(p, 'rb').read(); f = struct.unpack_from('<I', b, 20)[0]; i = 76; r = {}
        if f & 1: i += 2+struct.unpack_from('<H', b, i)[0]
        if f & 2: i += struct.unpack_from('<I', b, i)[0]
        for k, bit in (('ad', 4), ('rel', 8), ('dir', 16), ('arg', 32)):
            if f & bit: n = struct.unpack_from('<H', b, i)[0]; i += 2; n *= 2 if f & 128 else 1; r[k] = b[i:i+n].decode('utf-16-le' if f & 128 else 'cp1254', 'ignore').replace('\0', ''); i += n
        a = [x.strip('"') for x in re.findall(r'(?:[^\s"]|"[^"]*")+', r.get('arg', ''))]; return unix(r.get('dir', '')), a
    except (OSError, struct.error): return None, []
def kisayollar():
    r = {}
    for k in (C + '/users/*/Desktop', C + '/ProgramData/Microsoft/Windows/Start Menu', C + '/users/*/AppData/Roaming/Microsoft/Windows/Start Menu'):
        for d in glob.glob(k):
            for y, _, l in os.walk(d):
                for x in l:
                    if x.lower().endswith('.lnk'): p = os.path.join(y, x); r[p] = os.path.getmtime(p)
    return r
def exeler():
    r = set()
    for k in ('Program Files', 'Program Files (x86)', 'users'):
        for y, d, l in os.walk(os.path.join(C, k)): d[:] = [q for q in d if not os.path.islink(y + '/' + q)]; r |= {os.path.join(y, x) for x in l if x.lower().endswith('.exe')}
    for y in glob.glob(C + '/*'):
        if os.path.basename(y).lower() not in ('windows', 'program files', 'program files (x86)', 'users', 'programdata'): r |= set(glob.glob(glob.escape(y) + '/**/*.[eE][xX][eE]', recursive=True))
    return r
def kaldiricilar():       # çıktı dosyaya: boru kullanılırsa Wine hizmetleri kapanana kadar beklenir
    import tempfile
    with tempfile.TemporaryFile() as f:
        try: subprocess.run(['wine', 'uninstaller', '--list'], env=ortam(WINEDEBUG='-all'), stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, timeout=90)
        except subprocess.TimeoutExpired: return {}
        f.seek(0); o = f.read().decode('utf8', 'replace')
    return dict(x.strip().split('|||', 1) for x in o.splitlines() if '|||' in x)
COP = re.compile(r'uninst|unins\d|kald[ıi]r|remove|readme|read me|lisans|licen[sc]e|website|web site|web sitesi|yard[ıi]m|\bhelp\b|manual|crash|vcredist|vc_redist|dxsetup|dotnet|redist|report', re.I)
def durum(): return dict(k=kisayollar(), e=exeler(), u=kaldiricilar())
def yeniler(once, ad=''):
    'Kurulumdan sonra çıkan programlar: [(ad, açılacak dosya, exe)]'
    s = kisayollar(); r = {}
    for p in sorted(s, key=lambda p: ('/Desktop/' not in p, len(p))):
        if s[p] == once['k'].get(p): continue
        a = os.path.splitext(os.path.basename(p))[0]; h = lnk(p)
        if COP.search(a) or h and (COP.search(os.path.basename(h)) or not h.lower().endswith(('.exe', '.bat'))): continue
        if a.lower() not in {x.lower() for x in r} and (not h or h not in {x[1] for x in r.values()}): r[a] = (p, h)
    if not r:
        l = [x for x in exeler()-once['e'] if not COP.search(os.path.basename(x))]
        if l: x = max(l, key=lambda x: (ad.lower().split(' ')[0] in os.path.basename(x).lower(), os.path.getsize(x))); r[ad or os.path.splitext(os.path.basename(x))[0]] = (x, x)
    return [(a, p, h) for a, (p, h) in list(r.items())[:6]]
def slug(a): return re.sub(r'[^a-z0-9]+', '-', a.lower().translate(str.maketrans('çğıöşü', 'cgiosu'))).strip('-')[:40] or hashlib.md5(a.encode()).hexdigest()[:8]
def simge(exe, s):
    h = f'{SIM}/{s}.png'
    if not exe or not shutil.which('wrestool'): return 'fatem-exe'
    import tempfile; os.makedirs(SIM, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['wrestool', '-x', '-t', '14', '-o', t, exe], capture_output=True)
        for i in sorted(glob.glob(t + '/*.ico'), key=os.path.getsize, reverse=True)[:3]:
            subprocess.run(['icotool', '-x', '-o', t, i], capture_output=True)
            l = [(int(m[1]), int(m[2]), x) for x in glob.glob(t + '/*.png') if (m := re.search(r'_(\d+)x\d+x(\d+)\.png$', x))]
            if l: shutil.copy(max(l)[2], h); return h
    return 'fatem-exe'
def _s(t): return re.sub(r'[\r\n]+', ' ', t)
def _exec(p): return '"' + re.sub(r'(["`$\\])', r'\\\1', p).replace('\\', '\\\\').replace('%', '%%') + '"'
def ekle(ad, yol, exe, kaldir='', masaustu=True, oyun=None):
    'Başlat menüsüne ve masaüstüne koy; döner: kimlik'
    s = 'fatem-win-' + slug(ad)
    if oyun is None:
        try: oyun = bool(exe) and (tani(exe) or {}).get('oyun', False)
        except OSError: oyun = False
    os.makedirs(UYG, exist_ok=True); y = f'{UYG}/{s}.desktop'
    open(y, 'w').write(f"[Desktop Entry]\nType=Application\nName={_s(ad)}\nExec=fatem-exe --calistir {_exec(yol)}\nIcon={simge(exe, s)}\nCategories={'Game;' if oyun else 'Utility;'}\nStartupWMClass={os.path.basename(exe or '').lower()}\nX-FATEM-Windows=true\nX-FATEM-Oyun={'true' if oyun else 'false'}\nX-FATEM-Exe={_s(exe or '')}\nX-FATEM-Kaldir={_s(kaldir)}\n"); os.chmod(y, 0o755)
    if masaustu:
        d = ortak.masaustu(); os.makedirs(d, exist_ok=True); shutil.copy(y, d)
    return s
def liste():
    r = []
    for p in sorted(glob.glob(UYG + '/fatem-win-*.desktop')):
        g = dict(x.split('=', 1) for x in open(p).read().splitlines() if '=' in x); r.append(dict(kimlik=os.path.basename(p)[:-8], ad=g.get('Name', ''), simge=g.get('Icon', ''), oyun=g.get('X-FATEM-Oyun') == 'true', exe=g.get('X-FATEM-Exe', ''), kaldir=g.get('X-FATEM-Kaldir', ''), dosya=p))
    return r
def unut(k):
    for p in (f'{UYG}/{k}.desktop', f'{ortak.masaustu()}/{k}.desktop', f'{SIM}/{k}.png'):
        if os.path.exists(p): os.remove(p)
def kaldir_komutu(k):
    'Kayıt defterinden sessiz kaldırma komutu; yoksa None'
    if re.fullmatch(r'\{[0-9A-Fa-f-]{36}\}', k): return ['msiexec', '/x', k, '/qn', '/norestart']
    try: subprocess.run(['wineserver', '-w'], env=ortam(), timeout=8)      # kayıt defteri diske yazılsın
    except subprocess.TimeoutExpired: pass
    for f in ('system.reg', 'user.reg'):
        try: b = open(f'{ON}/{f}', errors='replace').read()
        except OSError: continue
        m = re.search(r'^\[[^\n]*\\\\Uninstall\\\\' + re.escape(k) + r'\][^\n]*\n(.*?)(?=^\[|\Z)', b, re.M | re.S)
        if m:
            q = re.search(r'^"QuietUninstallString"="(.*)"$', m[1], re.M)
            if q: x = re.sub(r'\\(.)', r'\1', q[1]); y = re.match(r'"([^"]+)"\s*(.*)$', x) or re.match(r'(.+?\.exe)\s*(.*)$', x, re.I); return [unix(y[1]) or y[1], *y[2].split()] if y else None
def kaldir(u):
    if u['kaldir']:
        try: k = kaldir_komutu(u['kaldir'])
        except subprocess.TimeoutExpired: k = None
        kos(*(k or ['uninstaller', '--remove', u['kaldir']]), sure=900)
        for _ in range(20):
            if not os.path.exists(u['exe']): break
            time.sleep(1)
    if not u['kaldir'] or not os.path.exists(u['exe']): unut(u['kimlik']); return True
    return False
# ---- açılmayan programlar
PARCA = ((r'^(vcruntime140(_1)?|msvcp140(_\d)?|concrt140|vcomp140|mfc140u?)$', 'vcrun2022', 'Visual C++ 2022'), (r'^(msvcr120|msvcp120|mfc120u?|vcomp120)$', 'vcrun2013', 'Visual C++ 2013'), (r'^(msvcr110|msvcp110|mfc110u?)$', 'vcrun2012', 'Visual C++ 2012'), (r'^(msvcr100|msvcp100|mfc100u?)$', 'vcrun2010', 'Visual C++ 2010'), (r'^(msvcr90|msvcp90|mfc90u?)$', 'vcrun2008', 'Visual C++ 2008'), (r'^(msvcr80|msvcp80|mfc80u?)$', 'vcrun2005', 'Visual C++ 2005'), (r'^mfc42u?$', 'mfc42', 'Visual C++ 6'), (r'^msvbvm60$', 'vb6run', 'Visual Basic 6'), (r'^d3dx9_\d+$', 'd3dx9', 'DirectX 9'), (r'^d3dx1[01]_\d+$', 'd3dx11_43', 'DirectX 11'), (r'^d3dcompiler_\d+$', 'd3dcompiler_47', 'DirectX'), (r'^xinput.*$', 'xinput', 'XInput'), (r'^(xaudio|x3daudio|xact|xapofx).*$', 'xact', 'XAudio'), (r'^physx.*$', 'physx', 'PhysX'), (r'^(openal32)$', 'openal', 'OpenAL'))
def eksik(log):
    'Günlükten eksik dosyalar: ([(winetricks adı, görünen ad)], [bilinmeyen dll])'
    t = []; b = []
    for d in dict.fromkeys(x.lower() for x in re.findall(r'(?:Library|module:import_dll Library) (\S+?)\.dll \(which is needed', log)):
        for k, w, a in PARCA:
            if re.match(k, d): (w, a) in t or t.append((w, a)); break
        else: b.append(d + '.dll')
    return t, b
def mono_var(): return bool(glob.glob(C + '/windows/mono/mono-2.0/bin/*')) or os.path.isdir('/usr/share/wine/mono')
def mono_kur():           # .NET desteği: sürüm ve özet, kurulu Wine'ın kendi içinden okunur
    y = next((p for p in ('/usr/lib/x86_64-linux-gnu/wine/x86_64-windows/appwiz.cpl', '/usr/lib/wine/x86_64-windows/appwiz.cpl') if os.path.exists(p)), None)
    if not y: return False
    b = open(y, 'rb').read(); v = re.search('w\0i\0n\0e\0-\0m\0o\0n\0o\0-\0((?:[0-9.]\0)+)-\0x\x0086\0'.encode('latin1'), b); surum = v[1].decode('utf-16-le') if v else '8.1.0'
    ozet = {x.decode() for x in re.findall(rb'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])', b)} | {x.decode('utf-16-le') for x in re.findall(rb'(?:[0-9a-f]\0){64}', b)}; os.makedirs(KAY, exist_ok=True); h = f'{KAY}/wine-mono.msi'
    if subprocess.run(['curl', '-fsSL', '--proto', '=https', '--proto-redir', '=https', '--connect-timeout', '20', '--retry', '2', '-o', h, f'https://dl.winehq.org/wine/wine-mono/{surum}/wine-mono-{surum}-x86.msi']).returncode: return False
    try:
        if hashlib.sha256(open(h, 'rb').read()).hexdigest() not in ozet: return False
        return kos('msiexec', '/i', win(h), '/qn', sure=900, env=ortam(WINEDLLOVERRIDES='mscoree=;winemenubuilder.exe=d')) == 0 and mono_var()
    finally: os.path.exists(h) and os.remove(h)
def parca_kur(w): return subprocess.run(['winetricks', '-q', w], env=ortam(WINEDEBUG='-all', WINETRICKS_LATEST_VERSION_CHECK='disabled'), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1500).returncode == 0
SURUM = (('winxp64', 'Windows XP'), ('win7', 'Windows 7'), ('win81', 'Windows 8.1'))
def surum_ayarla(exe, v):        # yalnızca bu program için "şu Windows gibi davran"
    k = r'HKCU\Software\Wine\AppDefaults' + '\\' + os.path.basename(exe)
    kos('reg', 'add', k, '/v', 'Version', '/d', v, '/f') if v else kos('reg', 'delete', k, '/v', 'Version', '/f')
def kurulum_bul(d):
    try: l = {x.lower(): os.path.join(d, x) for x in os.listdir(d)}
    except OSError: return None
    if 'autorun.inf' in l:
        m = re.search(r'^\s*open\s*=\s*"?([^"\r\n]+?\.exe)', open(l['autorun.inf'], errors='replace').read(20000), re.M | re.I)
        if m:
            y = d
            for x in re.split(r'[\\/]+', m[1].strip()): y = next((os.path.join(y, q) for q in (os.listdir(y) if os.path.isdir(y) else []) if q.lower() == x.lower()), '')
            if y and os.path.isfile(y): return y
    for a in ('setup.exe', 'install.exe', 'installer.exe', 'autorun.exe', 'kur.exe', 'setup.msi'):
        if a in l: return l[a]
    m = [p for a, p in l.items() if a.endswith('.msi') or re.search(r'setup.*\.exe$', a)]; return m[0] if len(m) == 1 else None
def surum_oku(exe):
    try: m = re.search(r'^\[Software\\\\Wine\\\\AppDefaults\\\\' + re.escape(os.path.basename(exe)) + r'\][^\[]*?"Version"="(\w+)"', open(ON + '/user.reg', errors='replace').read(), re.M | re.I)
    except OSError: m = None
    return m[1] if m and m[1] in {x[0] for x in SURUM} else ''
def tara(p):
    "FATEM Kalkan taraması: 'temiz', 'yok' (kurulu değil), 'hata' ya da virüsün adı"
    if not shutil.which('clamscan') or not (glob.glob('/var/lib/clamav/*.c[vl]d') or glob.glob('/var/lib/clamav/*.?db')): return 'yok'
    q = subprocess.run(['nice', '-n', '10', 'clamscan', '--stdout', '--no-summary', '--max-filesize=2000M', '--max-scansize=2000M', '--', p], capture_output=True, text=True, errors='replace', env={**os.environ, 'LC_ALL': 'C.UTF-8'}); m = re.search(r': (.+) FOUND$', q.stdout, re.M)
    return m[1] if m else 'hata' if q.returncode else 'temiz'
