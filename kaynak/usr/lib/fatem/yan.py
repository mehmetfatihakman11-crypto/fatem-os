#!/usr/bin/python3
# FATEM OS: Windows'un yanına kurma ve kaldırma motoru (kurulum ortamında, yönetici olarak çalışır)
#   yan.py incele                         diskleri ve güvenli seçenekleri JSON olarak yaz
#   yan.py kur DISK kucult BOLUM GB       BOLUM'ü küçült, açılan GB'lık yere kur
#   yan.py kur DISK bos BASLANGIC GB      hazır boş alana kur
#   yan.py kaldir BOLUM                   FATEM'i sil, yeri ve açılışı Windows'a geri ver
# İlke: emin olunmayan her durumda hiçbir şeye dokunmadan dur. Bölüm tablosu değiştikten sonra
# öteki bölümlerin birebir aynı kaldığı denetlenir, değilse yedek tablo geri yazılır.
import sys, os, re, json, subprocess, time, shutil, glob
ENAZ = int(os.environ.get('FATEM_ENAZ', 15)); PAY = int(os.environ.get('FATEM_PAY', 10)); GB = 10**9; MI = 1 << 20; H = '/mnt/fatem'; YED = '/run/fatem-yan'; ESP = 'C12A7328-F81F-11D2-BA4B-00A0C93EC93B'
ORT = {'PATH': '/usr/sbin:/usr/bin:/sbin:/bin', 'LC_ALL': 'C', 'HOME': '/root'}
def kos(*k, girdi=None, sure=None): return subprocess.run(k, env=ORT, input=girdi, capture_output=True, text=True, timeout=sure, errors='replace')
def cik(m): print('HATA ' + m, flush=True); sys.exit(1)
def adim(y, m): print(f'YUZDE {y} {m}', flush=True)
def oku(p):
    try: return open(p).read().strip()
    except OSError: return ''
def tablo(d): r = kos('sfdisk', '-J', d); return json.loads(r.stdout)['partitiontable'] if r.returncode == 0 and r.stdout else None
def uefi(): return os.path.isdir('/sys/firmware/efi')
def ust(p): return '/dev/' + os.path.basename(os.path.dirname(os.path.realpath('/sys/class/block/' + os.path.basename(p))))
def no(p): return int(oku('/sys/class/block/' + os.path.basename(p) + '/partition') or 0)
def bolum(d, n): return f"{d}{'p' if d[-1].isdigit() else ''}{n}"
def tazele(d): kos('udevadm', 'settle'); kos('blockdev', '--rereadpt', d).returncode and kos('partx', '-u', d); kos('partprobe', d); kos('udevadm', 'settle'); time.sleep(1)
def prizde():              # küçültme sırasında elektrik giderse veri bozulabilir
    g = glob.glob('/sys/class/power_supply/*'); pil = any(oku(x + '/type') == 'Battery' and oku(x + '/scope') != 'Device' for x in g); ac = [oku(x + '/online') for x in g if oku(x + '/type') in ('Mains', 'USB')]; return not pil or '1' in ac or not ac
class Bak:                 # salt okunur bağla, bak, bırak
    def __init__(s, p, tur=None): s.p = p; s.tur = tur
    def __enter__(s):
        s.d = YED + '/bak'; os.makedirs(s.d, exist_ok=True)
        for t in ([s.tur] if s.tur else ['ntfs3', 'ntfs-3g']):
            if kos('mount', '-t', t, '-o', 'ro' + (',noload' if t == 'ext4' else ''), s.p, s.d).returncode == 0: s.ok = True; return s.d
        s.ok = False; return None
    def __exit__(s, *a): s.ok and kos('umount', s.d)
def altbul(d, *ad):
    for a in ad:
        try: d = next(os.path.join(d, x) for x in os.listdir(d) if x.lower() == a)
        except (StopIteration, OSError): return None
    return d
def ntfs(p):
    'NTFS: (küçültülebilecek en az bayt ya da None, engel kodu)'
    r = kos('ntfsresize', '--info', '--no-progress-bar', p, sure=900); o = r.stdout + r.stderr
    if r.returncode:
        if re.search(r'hibernat', o, re.I): return None, 'uyku'
        if re.search(r'scheduled for check|inconsisten|chkdsk|unclean|dirty|not cleanly', o, re.I): return None, 'chkdsk'
        if re.search(r'bad sector', o, re.I): return None, 'bozuk'
        return None, 'chkdsk'
    if kos('ntfs-3g.probe', '--readwrite', p).returncode in (14, 15): return None, 'uyku'
    m = re.search(r'resize at (\d+) bytes', o); return (int(m[1]), None) if m else (None, 'dolu')
def cekirdek():            # açılış yükleyicinin ilk bölümden önceki boşluğa sığması gerekir
    f = YED + '/core.img'; r = kos('grub-mkimage', '-O', 'i386-pc', '-o', f, '-p', '(,msdos4)/boot/grub', 'biosdisk', 'part_msdos', 'ext2', 'search_fs_uuid'); return os.path.getsize(f)+1024 if r.returncode == 0 else 64*1024
def guvenli_acilis():
    try: return open(glob.glob('/sys/firmware/efi/efivars/SecureBoot-*')[0], 'rb').read()[-1] == 1
    except (OSError, IndexError): return False
def esp_uygun(p):          # Windows'un açılış dosyası yerinde mi, FATEM'inkine yer var mı
    with Bak(p, 'vfat') as m: return bool(m and altbul(m, 'efi', 'microsoft', 'boot', 'bootmgfw.efi')) and shutil.disk_usage(m).free > 12*MI
def incele():
    os.makedirs(YED, exist_ok=True); r = []; kendi = kos('findmnt', '-no', 'SOURCE', '/run/live/medium').stdout.strip(); bag = {x.split()[0] for x in open('/proc/mounts')}
    for b in json.loads(kos('lsblk', '-Jb', '-o', 'NAME,SIZE,TYPE,FSTYPE,LABEL,MODEL,RO,UUID').stdout or '{"blockdevices":[]}')['blockdevices']:
        d = '/dev/' + b['name']
        if b['type'] != 'disk' or b['name'].startswith(('loop', 'zram', 'sr', 'fd')) or b.get('ro') or kendi and kendi.startswith(d) or int(b['size']) < 8*GB: continue
        q = dict(disk=d, ad=(b['model'] or 'Disk').strip(), boyut=int(b['size']), dolu=bool(b.get('children') or b.get('fstype')), windows=False, engel=None, secenek=[], fatem=None); r.append(q); t = tablo(d); fs = {'/dev/' + c['name']: c for c in b.get('children', [])}
        if not t: continue
        S = t.get('sectorsize', 512); P = t.get('partitions', []); gpt = t['label'] == 'gpt'; uz = next((p for p in P if not gpt and p['type'].lower() in ('5', 'f', '85')), None); q['tablo'] = t['label']
        nt = [p for p in P if fs.get(p['node'], {}).get('fstype') == 'ntfs']; kilit = any(fs.get(p['node'], {}).get('fstype') == 'BitLocker' for p in P)
        for p in nt:
            with Bak(p['node']) as m:
                if m: p['win'] = bool(altbul(m, 'windows', 'system32')); p['bag'] = True; p['acan'] = bool(altbul(m, 'bootmgr') or altbul(m, 'ntldr')); q['windows'] |= p['win']
        q['windows'] |= kilit
        for p in P:
            f = fs.get(p['node'], {})
            if f.get('fstype') == 'ext4' and f.get('label') == 'FATEM':
                with Bak(p['node'], 'ext4') as m:
                    if m and os.path.exists(m + '/var/lib/fatem/yan/bilgi.json'): q['fatem'] = p['node']
        if not q['windows'] and not q['fatem']: continue
        if any(x in bag for x in fs): q['engel'] = 'bagli'
        elif kilit: q['engel'] = 'bitlocker'
        elif gpt != uefi(): q['engel'] = 'uefi' if gpt else 'eski'       # USB, Windows ile aynı kipte açılmalı
        elif gpt and not any(p['type'].upper() == ESP for p in P): q['engel'] = 'esp'
        elif not gpt and (min(p['start'] for p in P)-1)*S < cekirdek(): q['engel'] = 'bosluk'
        elif gpt and guvenli_acilis(): q['engel'] = 'secure'
        elif q['windows'] and not (any(esp_uygun(p['node']) for p in P if p['type'].upper() == ESP) if gpt else any(p.get('acan') for p in nt)): q['engel'] = 'acilis'
        elif not prizde(): q['engel'] = 'pil'
        if q['engel'] or q['fatem']: continue
        birincil = sum(1 for p in P if gpt or no(p['node']) <= 4); ic = lambda bas: uz and uz['start'] <= bas < uz['start']+uz['size']; yerv = lambda bas: gpt or bool(ic(bas)) or birincil < 4
        for l in kos('parted', '-ms', d, 'unit', 's', 'print', 'free').stdout.splitlines():
            m = re.match(r'^\d+:(\d+)s:(\d+)s:(\d+)s:free;', l)
            if m and int(m[3])*S >= (ENAZ+1)*GB and yerv(int(m[1])): q['secenek'].append(dict(tur='bos', yer=int(m[1]), encok=int(int(m[3])*S/GB), onerilen=int(int(m[3])*S/GB)))
        eng = None
        for p in sorted(nt, key=lambda p: -p['size']):
            if not p.get('bag') or p['size']*S < (ENAZ+PAY)*GB: continue
            if not yerv(p['start']): eng = eng or 'dortbolum'; continue
            n, e = ntfs(p['node'])
            if e: eng = e if p.get('win') or not eng else eng; continue
            c = int((p['size']*S - n*1.1 - PAY*GB)/GB)
            if c >= ENAZ: q['secenek'].append(dict(tur='kucult', yer=p['node'], etiket=fs[p['node']].get('label') or '', win=p.get('win', False), boyut=int(p['size']*S/GB), encok=c, onerilen=min(c, max(ENAZ, min(60, c//2)))))
            else: eng = eng or 'dolu'
        if not q['secenek']: q['engel'] = eng or 'dolu'
    return r
# ---- bölüm tablosu
def satirlar(d): return {m[1]: re.sub(r'\s+', '', m[2]) for m in re.finditer(r'^(/dev/\S+)\s*:\s*(.+)$', kos('sfdisk', '-d', d).stdout, re.M)}
def geri_yaz(d, y): kos('sfdisk', '--no-reread', '--force', d, girdi=y); tazele(d)
def ayni_mi(once, sonra, *haric):       # numaralar kayabilir (mantıksal bölüm silinince), içerikler kayamaz
    a = sorted(v for k, v in once.items() if k not in haric); b = list(sonra.values()); return all(v in b for v in a)
def buyukluk(d, p, sek):
    r = kos('sfdisk', '--no-reread', '--force', '-N', str(no(p)), d, girdi=f',{sek}\n'); return r.returncode == 0
def hazirla_yedek(d):
    os.makedirs(YED, exist_ok=True); y = kos('sfdisk', '-d', d).stdout
    if 'label:' not in y: cik('Bölüm tablosu okunamadı')
    open(YED + '/bolumler.txt', 'w').write(y); t = tablo(d); ilk = min([p['start'] for p in t['partitions']] + [2048])
    with open(d, 'rb') as f, open(YED + '/mbr.bin', 'wb') as g: g.write(f.read(min(ilk, 2048)*t.get('sectorsize', 512)))
    return y
def kur(d, tur, yer, gb):
    adim(1, 'Disk denetleniyor'); q = next((x for x in incele() if x['disk'] == d), None)
    if not q or q['engel'] or q['fatem']: cik('Bu diske yan yana kurulamaz')
    s = next((x for x in q['secenek'] if x['tur'] == tur and str(x['yer']) == yer), None)
    if not s or not ENAZ <= gb <= s['encok']: cik('Seçilen alan uygun değil')
    t = tablo(d); S = t.get('sectorsize', 512); gpt = t['label'] == 'gpt'; A = MI//S; once = satirlar(d); yedek = hazirla_yedek(d); bilgi = dict(tur=tur, disk=q['ad'], uefi=uefi())
    if tur == 'kucult':
        p = next(x for x in t['partitions'] if x['node'] == yer); son = p['start']+p['size']; bas = ((son - gb*GB//S)//A)*A; yeni = bas-p['start']; bayt = str(yeni*S - MI)
        adim(3, 'Windows bölümü denetleniyor')
        if kos('ntfsresize', '--no-action', '--no-progress-bar', '--force', '--size', bayt, yer, sure=3600).returncode: cik('Windows bölümü küçültmeye uygun değil. Hiçbir şey değiştirilmedi')
        adim(5, 'Windows bölümü küçültülüyor. Bilgisayarı kapatma!'); z = subprocess.Popen(['stdbuf', '-o0', 'ntfsresize', '--force', '--size', bayt, yer], env=ORT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); b = b''; eski = 0; kayit = open(YED + '/ntfsresize.log', 'wb')
        while True:
            c = z.stdout.read(64)
            if not c: break
            kayit.write(c); b = (b + c)[-200:]; m = re.findall(rb'(\d+)\.\d+ percent', b)
            if m and int(m[-1]) != eski: eski = int(m[-1]); adim(5+eski*15//100, 'Windows bölümü küçültülüyor. Bilgisayarı kapatma!')
        if z.wait(): cik('Windows bölümü küçültülemedi. Windows\'u açıp diski denetlet, sonra yeniden dene')
        adim(21, 'Yer açılıyor')
        if not buyukluk(d, yer, yeni) or not ayni_mi(once, satirlar(d), yer) or len(satirlar(d)) != len(once): geri_yaz(d, yedek); cik('Bölüm tablosu değiştirilemedi. Eski hâline getirildi')
        tazele(d); k = next(x for x in tablo(d)['partitions'] if x['node'] == yer)
        with Bak(yer) as m:
            ic = m is not None
        if k['size'] != yeni or k['start'] != p['start'] or k['type'] != p['type'] or not ic: geri_yaz(d, yedek); cik('Bölüm tablosu değiştirilemedi. Eski hâline getirildi')
        if kos('ntfsresize', '--force', '--force', '--no-progress-bar', yer, sure=3600).returncode: cik('Windows bölümü küçüldü ama denetlenmesi gerekiyor. Windows\'u aç, diski denetlemesini bekle')      # dosya sistemi bölümü tam doldursun
        bilgi.update(kucultulen=p['start'], eski_boyut=p['size'])        # bölümün başı hiç değişmez, en sağlam kimlik
    else: bas = -(-int(yer)//A)*A; son = min(int(yer)+s['encok']*GB//S, bas+gb*GB//S)
    once2 = satirlar(d); uz = next((x for x in t['partitions'] if not gpt and x['type'].lower() in ('5', 'f', '85')), None); ic = uz and uz['start'] <= bas < uz['start']+uz['size']
    if ic: bas += A
    boy = ((son-bas)//A)*A - (A if ic else 0); adim(23, 'FATEM bölümü oluşturuluyor')
    if gpt: kos('sfdisk', '--no-reread', '--force', '--append', d, girdi=f'start={bas}, size={boy}, type=0FC63DAF-8483-4772-8E79-3D69D8477DE4, name="FATEM"\n')
    else: kos('parted', '-s', '-a', 'none', d, 'unit', 's', 'mkpart', 'logical' if ic else 'primary', 'ext4', str(bas), str(bas+boy-1))
    tazele(d); sonra = satirlar(d); yb = [x['node'] for x in tablo(d)['partitions'] if x['start'] == bas]
    if len(yb) != 1 or not ayni_mi(once2, sonra, *([uz['node']] if ic else [])) or len(sonra) != len(once2)+1: geri_yaz(d, '\n'.join(x for x in yedek.splitlines()) if tur != 'kucult' else once2_metin(yedek, yer, yeni)); cik('FATEM bölümü oluşturulamadı. Windows etkilenmedi')
    open(YED + '/bilgi.json', 'w').write(json.dumps(bilgi)); esp = next((x['node'] for x in tablo(d)['partitions'] if gpt and x['type'].upper() == ESP), '-'); sys.stdout.flush(); os.execve('/usr/lib/fatem/kur-motor', ['kur-motor', d, yb[0], esp], dict(ORT))
def once2_metin(y, p, n): return '\n'.join(re.sub(r'size=\s*\d+', f'size={n}', x) if x.startswith(p + ' ') or x.startswith(p + ':') else x for x in y.splitlines())
def kaldir(p):
    d = ust(p); adim(5, 'FATEM denetleniyor'); q = next((x for x in incele() if x['disk'] == d), None)
    if not q or q['fatem'] != p or q['engel']: cik('Bu FATEM buradan kaldırılamaz')
    os.makedirs(YED, exist_ok=True)
    with Bak(p, 'ext4') as m:
        b = json.load(open(m + '/var/lib/fatem/yan/bilgi.json')); mbr = open(m + '/var/lib/fatem/yan/mbr.bin', 'rb').read() if os.path.exists(m + '/var/lib/fatem/yan/mbr.bin') else b''
    t = tablo(d); S = t.get('sectorsize', 512); once = satirlar(d); hazirla_yedek(d); f = next(x for x in t['partitions'] if x['node'] == p); adim(25, 'Windows açılışı geri getiriliyor')
    if b['uefi']:
        for x in t['partitions']:
            if x['type'].upper() == ESP:
                os.makedirs(YED + '/esp', exist_ok=True)
                if kos('mount', x['node'], YED + '/esp').returncode == 0: shutil.rmtree(YED + '/esp/EFI/FATEM', ignore_errors=True); kos('umount', YED + '/esp')
        for n in re.findall(r'^Boot([0-9A-F]{4})\*?\s.*\\EFI\\FATEM\\', kos('efibootmgr', '-v').stdout, re.M | re.I): kos('efibootmgr', '-q', '-b', n, '-B')
    elif len(mbr) >= 512:           # önyükleme kodu geri; bölüm tablosunun olduğu 440-512 arası korunur
        with open(d, 'r+b') as g: g.write(mbr[:440]); g.seek(512); g.write(mbr[512:min(len(mbr), min(x['start'] for x in t['partitions'])*S)]); g.flush(); os.fsync(g.fileno())
    else: cik('Windows açılış yedeği bulunamadı. Hiçbir şey silinmedi')
    adim(45, 'FATEM siliniyor'); kos('wipefs', '-qa', p); kos('sfdisk', '--no-reread', '--force', '--delete', d, str(no(p))); tazele(d); uz = next((x['node'] for x in t['partitions'] if t['label'] != 'gpt' and x['type'].lower() in ('5', 'f', '85')), None)
    if not ayni_mi(once, satirlar(d), p, *([uz] if uz else [])): cik('Bölüm tablosu beklenenden farklı. Windows\'u açıp diski denetle')
    if b.get('kucultulen'):
        adim(65, 'Yer Windows\'a geri veriliyor'); w = next((x for x in tablo(d)['partitions'] if x['start'] == b['kucultulen']), None)
        if w and w['start']+w['size'] <= f['start'] and w['size'] < b['eski_boyut'] and not any(w['start']+w['size'] <= x['start'] < w['start']+b['eski_boyut'] for x in tablo(d)['partitions']):
            if not buyukluk(d, w['node'], b['eski_boyut']): cik('FATEM kaldırıldı, Windows çalışır ama boş yer geri verilemedi')
            tazele(d)
            if kos('ntfsresize', '--force', '--force', '--no-progress-bar', w['node'], sure=3600).returncode: cik('FATEM kaldırıldı, Windows çalışır ama boş yer geri verilemedi')
        else: cik('FATEM kaldırıldı, Windows çalışır ama boş yer geri verilemedi')
    adim(100, 'FATEM kaldırıldı')
if __name__ == '__main__':
    a = sys.argv[1:]
    if os.geteuid() or 'boot=live' not in oku('/proc/cmdline'): cik('Bu işlem yalnızca kurulum USB\'sinden yapılır')
    if a[:1] == ['incele']: print(json.dumps(incele()))
    elif a[:1] == ['kur'] and len(a) == 5 and a[4].isdigit(): kur(a[1], a[2], a[3], int(a[4]))
    elif a[:1] == ['kaldir'] and len(a) == 2: kaldir(a[1])
    else: cik('Bilinmeyen işlem')
