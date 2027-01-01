# FATEM OS - ortak yardımcılar
import json, os, subprocess, glob, re, tema
AYAR = os.path.expanduser('~/.config/fatem/ayar.json')
try: SURUM = open('/usr/lib/fatem/surum').read().strip()
except OSError: SURUM = '1.0'
VARS = {'duvar': '/usr/share/backgrounds/fatem/1-FATEM.jpg', 'renk': 'mavi', 'araclar': ['saat'], 'yer': {}, 'ad': 'FATEM', 'resim': '/usr/share/fatem/kullanici.png', 'acilis_kilit': False, 'kilit_dk': 0, 'bildirim': True, 'parola_degisti': False, 'oyun_modu': False, 'tema': 'klasik', 'duvarlar': {},
        'sabit': ['fatem-internet', 'thunar', 'fatem-cmd', 'fatem-magaza', 'fatem-asistan']}
try: VARS.update({'tema': 'yeni'} if 'boot=live' in open('/proc/cmdline').read() else {})       # kurulum USB'si yeni görünümle açılır
except OSError: pass
RENK = {'mavi': (0.10, 0.27, 0.48), 'gece': (0.07, 0.08, 0.12), 'turkuaz': (0.03, 0.38, 0.42),
        'yesil': (0.10, 0.36, 0.14), 'mor': (0.31, 0.15, 0.45), 'kirmizi': (0.48, 0.08, 0.12)}
def oku(ham=False):
    a = dict(VARS)
    try:
        k = json.load(open(AYAR)); a.update(k)
        if 'araclar' not in k and k.get('saat') is False: a['araclar'] = []
    except Exception: pass
    if not os.path.exists(a['resim']): a['resim'] = VARS['resim']
    if not ham: a['duvar'] = tema.duvar(a)
    return a
def parola_dogru(p):
    import pwd
    r = subprocess.run(['/usr/sbin/unix_chkpwd', pwd.getpwuid(os.getuid()).pw_name, 'nullok'], input=p.encode() + b'\0', capture_output=True)
    return r.returncode == 0
def sanalbox(): return os.path.exists('/dev/vboxguest')
def yaz(**k):
    a = oku(True); d = k.pop('duvar', None); a.update(k); t = tema.kimlik(a)
    if d and t == 'klasik': a['duvar'] = d
    elif d: a['duvarlar'] = {**a['duvarlar'], t: d}
    os.makedirs(os.path.dirname(AYAR), exist_ok=True)
    json.dump(a, open(AYAR + '.t', 'w'), ensure_ascii=False, indent=1); os.replace(AYAR + '.t', AYAR)
YETKI = ['sudo', '-n', '/usr/lib/fatem/yetki']
def yetki(*a, girdi=None):
    r = subprocess.run([*YETKI, *a], input=girdi, capture_output=True, text=True); return r.returncode, r.stdout.strip()
def yonetici(*k): return subprocess.Popen(['sudo', '-A', *k], env={**os.environ, 'SUDO_ASKPASS': '/usr/lib/fatem/parola-sor'}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
def masaustu():
    try: m = re.search(r'^XDG_DESKTOP_DIR="\$HOME/(.*)"', open(os.path.expanduser('~/.config/user-dirs.dirs')).read(), re.M)
    except OSError: m = None
    return os.path.expanduser('~/' + (m[1] if m and m[1] else 'Masaüstü'))
def canli(): return 'boot=live' in open('/proc/cmdline').read()
def calistir(k):
    return subprocess.Popen(k, shell=isinstance(k, str), start_new_session=True, cwd=os.path.expanduser('~'),
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def cikti(k):
    try: return subprocess.run(k, shell=isinstance(k, str), capture_output=True, text=True, timeout=8).stdout.strip()
    except Exception: return ''
def sanal():
    'Sanal makine mi (VirtualBox, VMware, QEMU...)'
    return cikti('systemd-detect-virt --vm') not in ('none', '')
def _s(f):
    try: return open(f).read().strip()
    except OSError: return ''
def kablosuz(): return any(os.path.exists(p + '/phy80211') for p in glob.glob('/sys/class/net/*'))
def sinyal():
    'Bağlı Wi-Fi gücü (0-100), bağlı değilse None'
    for r in _s('/proc/net/wireless').splitlines()[2:]:
        p = r.split()
        try: q = float(p[2])
        except (IndexError, ValueError): continue
        if q > 0: return min(100, int(q*100/70))
def pil():
    '(yüzde, durum, kalan dakika) ya da None'
    for d in sorted(glob.glob('/sys/class/power_supply/*')):
        if _s(d + '/type') != 'Battery' or _s(d + '/scope') == 'Device' or _s(d + '/present') == '0': continue
        g = lambda *k: next((int(x) for x in (_s(f'{d}/{a}') for a in k) if x.lstrip('-').isdigit()), 0)
        n, t, h = g('energy_now', 'charge_now'), g('energy_full', 'charge_full'), abs(g('power_now', 'current_now')); du = _s(d + '/status'); y = g('capacity') or (100*n//t if t else 0)
        dk = int(60*(t-n if du == 'Charging' else n)/h) if h and t and du in ('Charging', 'Discharging') else 0
        return min(100, y), du, dk if 0 < dk < 1500 else 0
def sicaklik():
    'İşlemci sıcaklığı (°C) ya da None'
    for d in glob.glob('/sys/class/hwmon/hwmon*'):
        if _s(d + '/name') in ('coretemp', 'k10temp', 'zenpower', 'cpu_thermal'):
            v = [int(x) for x in map(_s, glob.glob(d + '/temp*_input')) if x.isdigit()]
            if v: return max(v)//1000
    for d in glob.glob('/sys/class/thermal/thermal_zone*'):
        if _s(d + '/type') in ('x86_pkg_temp', 'acpitz', 'cpu-thermal') and _s(d + '/temp').isdigit(): return int(_s(d + '/temp'))//1000
def gizlilik():
    try: return json.load(open('/var/lib/fatem/gizlilik.json'))
    except (OSError, ValueError): return {}
def ekran_isigi():
    'Parlaklık yüzdesi ya da None'
    for d in sorted(glob.glob('/sys/class/backlight/*'), key=lambda d: {'firmware': 0, 'platform': 1}.get(_s(d + '/type'), 2)):
        m = _s(d + '/max_brightness')
        if m.isdigit() and int(m): return round(100*int(_s(d + '/brightness') or 0)/int(m))
def ip():
    for r in cikti('ip -4 -o addr show scope global').splitlines():
        p = r.split(); return p[1], p[3]
    return None, None
