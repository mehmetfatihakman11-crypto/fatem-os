# FATEM OS uygulama izinleri: kamera, mikrofon, konum. Ayar /var/lib/fatem/izin.json içinde; değişiklik "yetki izin" ile yapılır.
# Kamera: çekirdek (AppArmor) aygıtı kapatır.  Mikrofon: fatem-kalkan nöbetçisi kaydı sessiz kaynağa çevirir.  Konum: konum hizmeti ve tarayıcı ilkesi.
import json, os, shlex, shutil, re, glob, configparser
TUR = ('kamera', 'mikrofon', 'konum'); DOSYA = '/var/lib/fatem/izin.json'; D = ('/usr/local/share/applications', '/usr/share/applications')
ORTAK = {'python3', 'python3.12', 'bash', 'dash', 'sh', 'env', 'perl', 'xdg-open', 'gtk-launch', 'fatem-ac', 'fatem-exe', 'sudo', 'pkexec', 'java', 'wine', 'exo-open'}
def durum():
    try: j = json.load(open(DOSYA))
    except (OSError, ValueError): j = {}
    return {'hepsi': j.get('hepsi', {}), 'uyg': j.get('uyg', {})}
def acik(j, kim, tur): return (j['hepsi'] if kim == 'hepsi' else j['uyg'].get(kim, {})).get(tur, True)
def yol(ex):
    try: p = shlex.split(ex)
    except ValueError: return None
    while p and (p[0] == 'env' or re.match(r'^\w+=', p[0])): p.pop(0)
    y = shutil.which(p[0], path='/usr/local/bin:/usr/bin:/bin:/usr/games:/usr/local/games:/usr/sbin') if p else None; y = os.path.realpath(y) if y else None
    return y if y and os.path.basename(y) not in ORTAK and re.match(r'^/[\w./+\-@ ]+$', y) else None
def uygulamalar():
    'kimlik -> (ad, simge, program yolu)'
    r = {}; g = set()
    for d in D:
        for f in sorted(glob.glob(d + '/*.desktop')):
            k = os.path.basename(f)[:-8]
            if k in g or not re.match(r'^[\w.+\-]+$', k): continue
            g.add(k); c = configparser.RawConfigParser(strict=False, interpolation=None); c.optionxform = str
            try: c.read(f, encoding='utf8'); e = c['Desktop Entry']
            except (configparser.Error, KeyError, UnicodeDecodeError): continue
            if e.get('NoDisplay') == 'true' or e.get('Hidden') == 'true' or e.get('Type') != 'Application' or (k.startswith('fatem') and k != 'fatem-kamera'): continue
            if {'Settings', 'System', 'PackageManager'} & set(e.get('Categories', '').split(';')): continue
            y = yol(e.get('Exec', ''))
            if y and y not in [x[2] for x in r.values()]: r[k] = (e.get('Name', k), e.get('Icon', ''), y)
    return r
def surec(pid):
    'Süreç kısıtlı bir uygulamaysa kimliği (alt süreçler de aynı kimliği taşır)'
    try: m = re.match(r'^fatem-izin-([\w.+\-]+)', open(f'/proc/{pid}/attr/current').read())
    except OSError: return None
    return m[1] if m else None
