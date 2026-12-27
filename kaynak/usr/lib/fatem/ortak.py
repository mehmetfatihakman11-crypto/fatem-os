# FATEM OS - ortak yardımcılar
import json, os, subprocess, glob, re
AYAR = os.path.expanduser('~/.config/fatem/ayar.json')
try: SURUM = open('/usr/lib/fatem/surum').read().strip()
except OSError: SURUM = '1.0'
VARS = {'duvar': '/usr/share/backgrounds/fatem/1-FATEM.jpg', 'renk': 'mavi', 'araclar': ['saat'], 'yer': {}, 'ad': 'FATEM', 'resim': '/usr/share/fatem/kullanici.png', 'acilis_kilit': False, 'kilit_dk': 0, 'bildirim': True, 'parola_degisti': False, 'oyun_modu': False,
        'sabit': ['fatem-internet', 'thunar', 'fatem-cmd', 'fatem-magaza', 'fatem-asistan']}
RENK = {'mavi': (0.10, 0.27, 0.48), 'gece': (0.07, 0.08, 0.12), 'turkuaz': (0.03, 0.38, 0.42),
        'yesil': (0.10, 0.36, 0.14), 'mor': (0.31, 0.15, 0.45), 'kirmizi': (0.48, 0.08, 0.12)}
def oku():
    a = dict(VARS)
    try:
        k = json.load(open(AYAR)); a.update(k)
        if 'araclar' not in k and k.get('saat') is False: a['araclar'] = []
    except Exception: pass
    if not os.path.exists(a['resim']): a['resim'] = VARS['resim']
    return a
def parola_dogru(p):
    import pwd
    r = subprocess.run(['/usr/sbin/unix_chkpwd', pwd.getpwuid(os.getuid()).pw_name, 'nullok'], input=p.encode() + b'\0', capture_output=True)
    return r.returncode == 0
def sanalbox(): return os.path.exists('/dev/vboxguest')
def yaz(**k):
    a = oku(); a.update(k); os.makedirs(os.path.dirname(AYAR), exist_ok=True)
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
def ip():
    for r in cikti('ip -4 -o addr show scope global').splitlines():
        p = r.split(); return p[1], p[3]
    return None, None
