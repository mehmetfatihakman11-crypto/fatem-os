# Donanım bilgisi ve testleri. FATEM SETTINGS ve masaüstü uyarıları kullanır. Diske hiçbir test yazmaz.
import glob, json, os, re, shutil, subprocess, time
def oku(p):
    try: return open(p).read().strip()
    except OSError: return ''
def sh(*k, t=20):
    try: return subprocess.run(k, capture_output=True, text=True, timeout=t, env={**os.environ, 'LC_ALL': 'C.UTF-8'}).stdout
    except (OSError, subprocess.TimeoutExpired): return ''
def cpu(): m = re.search(r'model name\s*: (.*)', oku('/proc/cpuinfo')); return re.sub(r'\((R|TM)\)|CPU |\s+@.*', '', m[1]).strip() if m else '?'
def bellek(): m = dict(re.findall(r'(\w+):\s+(\d+)', oku('/proc/meminfo'))); return int(m['MemTotal'])//1024, int(m['MemAvailable'])//1024
def makine():
    a = ' '.join(x for x in (oku('/sys/class/dmi/id/sys_vendor'), oku('/sys/class/dmi/id/product_name')) if x and 'filled' not in x.lower()); return a.replace(' Inc.', '') or '?'
def isi():
    v = []
    for d in glob.glob('/sys/class/hwmon/hwmon*'):
        if oku(d + '/name') in ('coretemp', 'k10temp', 'zenpower', 'cpu_thermal', 'dell_smm'): v += [int(x)//1000 for x in map(oku, glob.glob(d + '/temp*_input')) if x.isdigit()]
    if not v: v = [int(oku(d + '/temp'))//1000 for d in glob.glob('/sys/class/thermal/thermal_zone*') if oku(d + '/type') in ('x86_pkg_temp', 'acpitz') and oku(d + '/temp').isdigit()]
    v = [x for x in v if 0 < x < 130]; return max(v) if v else None
def fan(): v = [int(x) for x in map(oku, glob.glob('/sys/class/hwmon/hwmon*/fan*_input')) if x.isdigit()]; return max(v) if v else None
def saat_pili():         # /run/fatem/saat-pili açılışta "yetki acilis" tarafından bırakılır
    return os.path.exists('/run/fatem/saat-pili')
def diskler():
    try: l = json.loads(sh('lsblk', '-Jbdo', 'NAME,SIZE,MODEL,TYPE,RM,ROTA'))['blockdevices']
    except (ValueError, KeyError): return []
    return [dict(ad=d['name'], boy=int(d['size'] or 0), model=(d['model'] or 'Disk').strip(), usb=bool(d['rm']), doner=bool(d['rota'])) for d in l if d['type'] == 'disk' and not d['name'].startswith(('loop', 'zram', 'ram', 'fd', 'sr')) and int(d['size'] or 0) > 1e8]
def saglik(ad):
    "('iyi' | 'dikkat' | 'kotu' | 'yok', {sayılar})"
    if not shutil.which('smartctl'): return 'yok', {}
    try: j = json.loads(sh('smartctl', '-j', '-H', '-A', '-i', '/dev/' + ad, t=30))
    except ValueError: return 'yok', {}
    g = j.get('smart_status', {}).get('passed'); r = {}
    if g is None: return 'yok', {}
    if 'nvme_smart_health_information_log' in j:
        n = j['nvme_smart_health_information_log']; r = dict(hata=n.get('media_errors', 0), omur=max(0, 100-n.get('percentage_used', 0))); k = n.get('critical_warning', 0) or r['hata'] or r['omur'] < 5
    else:
        a = {x['id']: x['raw']['value'] for x in j.get('ata_smart_attributes', {}).get('table', [])}; r = dict(bozuk=a.get(5, 0), bekleyen=a.get(197, 0), okunamayan=a.get(198, 0)); k = any(r.values())
    r['saat'] = j.get('power_on_time', {}).get('hours', 0); r['isi'] = j.get('temperature', {}).get('current')
    return ('kotu' if g is False else 'dikkat' if k else 'iyi'), r
def bellek_testi(ilerle, dur):
    'Boş belleğin bir bölümünü desenlerle doldurup geri okur. Döner: (denenen MB, hata sayısı)'
    P = 32 << 20; n = max(2, min(96, int(bellek()[1]*.6)//32)); h = 0; top = 5*n*2; y = 0; ras = os.urandom(1 << 20)
    for d in (b'\x00', b'\xff', b'\x55', b'\xaa', None):
        l = []; ana = (d * P) if d else ras * 32
        for i in range(n):
            if dur(): return 0, h
            b = bytearray(ana)
            if d is None: b[:8] = i.to_bytes(8, 'little')          # her blok farklı olsun: adres hatası da yakalansın
            l.append(b); y += 1; ilerle(y/top)
        for i, b in enumerate(l):
            if dur(): return 0, h
            if d is None: h += b[:8] != i.to_bytes(8, 'little'); b[:8] = ana[:8]
            h += b != ana
            y += 1; ilerle(y/top)
        del l
    return n*32, h
def disk_testi(ad, ilerle, dur, n=240):
    'Diskin her yerinden örnek okur. Döner: (MB/s, okunamayan, en yavaş ms)'
    import mmap
    B = 1 << 20; boy = int(oku(f'/sys/block/{ad}/size') or 0)*512; m = mmap.mmap(-1, B); h = 0; s = []; yavas = 0
    try: f = os.open('/dev/' + ad, os.O_RDONLY | os.O_DIRECT)
    except OSError: return 0, -1, 0
    try:
        for i in range(n):
            if dur(): break
            t = time.monotonic()
            try: os.preadv(f, [m], (boy-B)*i//n//4096*4096)
            except OSError: h += 1
            yavas = max(yavas, time.monotonic()-t); ilerle(i/n*.7)
        for i in range(96):                    # art arda okuma hızı
            if dur(): break
            t = time.monotonic()
            try: s.append(os.preadv(f, [m], i*B)/max(1e-6, time.monotonic()-t))
            except OSError: h += 1
            ilerle(.7+i/96*.3)
    finally: os.close(f)
    s.sort(); return round(s[len(s)//2]/1e6) if s else 0, h, round(yavas*1000)
def ayri(ilerle, dur):       # bellek testi ayrı süreçte: ekran donmaz, durdurunca bellek hemen boşalır
    import sys
    p = subprocess.Popen(['nice', '-n', '5', sys.executable, os.path.abspath(__file__), 'bellek'], stdout=subprocess.PIPE, text=True, bufsize=1); r = None
    for x in p.stdout:
        if dur(): p.kill(); break
        if x.startswith('SON '): r = tuple(map(int, x.split()[1:]))
        else: ilerle(float(x))
    p.wait()
    if r is None and not dur(): raise RuntimeError('bellek')
    return r or (0, 0)
if __name__ == '__main__': print('SON %d %d' % bellek_testi(lambda o: print(f'{o:.3f}', flush=True), lambda: False), flush=True)
