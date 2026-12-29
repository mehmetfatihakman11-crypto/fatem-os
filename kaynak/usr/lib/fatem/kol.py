# FATEM OS: oyun kollarını tanıma (marka, model, pil, bağlantı)
import os, glob, re, struct, fcntl
SONY = {0x0268: 'PlayStation 3', 0x05c4: 'PlayStation 4', 0x09cc: 'PlayStation 4', 0x0ba0: 'PlayStation 4', 0x0ce6: 'PlayStation 5', 0x0df2: 'PlayStation 5'}
MODEL = {0x05c4: 'DualShock 4', 0x09cc: 'DualShock 4', 0x0ba0: 'DualShock 4', 0x0268: 'DualShock 3', 0x0ce6: 'DualSense', 0x0df2: 'DualSense Edge'}
XBOX = {0x028e: 'Xbox 360', 0x028f: 'Xbox 360', 0x0291: 'Xbox 360', 0x02a1: 'Xbox 360', 0x0719: 'Xbox 360', 0x02d1: 'Xbox One', 0x02dd: 'Xbox One', 0x02e0: 'Xbox One', 0x02ea: 'Xbox One', 0x02fd: 'Xbox One', 0x02e3: 'Xbox Elite', 0x0b00: 'Xbox Elite', 0x0b05: 'Xbox Elite', 0x0b12: 'Xbox Series', 0x0b13: 'Xbox Series', 0x0b20: 'Xbox One'}
MARKA = {0x054c: 'Sony', 0x045e: 'Microsoft', 0x057e: 'Nintendo', 0x28de: 'Valve', 0x2dc8: '8BitDo', 0x046d: 'Logitech', 0x0e6f: 'PDP', 0x20d6: 'PowerA', 0x24c6: 'PowerA', 0x0f0d: 'Hori', 0x1532: 'Razer', 0x0738: 'Mad Catz', 0x044f: 'Thrustmaster', 0x146b: 'Nacon', 0x3285: 'Nacon', 0x1038: 'SteelSeries', 0x0b05: 'ASUS', 0x3537: 'GameSir', 0x3820: 'GuliKit', 0x2e24: 'Hyperkin', 0x10f5: 'Turtle Beach', 0x1bad: 'Harmonix', 0x9886: 'Astro', 0x2f24: 'Mayflash', 0x0079: '', 0x0810: '', 0x2563: '', 0x12bd: '', 0x11c0: ''}
GENEL = re.compile(r'\b(usb|gamepad|game ?pad|joystick|controller|wireless|generic|vibration|twin|dragonrise|inc|co|ltd|shanwan|zeroplus|hid|device|compatible|input|for|ps3|ps4|ps5|playstation|xbox|x-box|360|one|series|pc|android|pad|port|receiver|dual|shock|wired|bluetooth|microntek|personal|communication|systems|the)\b|[^a-z0-9 ]', re.I)
def _s(p):
    try: return open(p, errors='replace').read().strip()
    except OSError: return ''
def _h(p):
    try: return int(_s(p) or '0', 16)
    except ValueError: return 0
def kollar():
    'Bağlı kollar: [dict(js, ad, marka, model, duzen, kablosuz, pil, sarj, kimlik)]'
    r = []
    for j in sorted(glob.glob('/sys/class/input/js*')):
        d = os.path.realpath(j + '/device'); n = _s(d + '/name')
        if not n or re.search(r'motion sensors|touchpad|accelerometer|keyboard|mouse|virtual', n, re.I) and not re.search(r'gamepad|joystick|controller$', n, re.I): continue
        v, p = _h(d + '/id/vendor'), _h(d + '/id/product'); u = _s(d + '/uniq'); o = tani(v, p, n, u)
        o.update(js='/dev/input/' + os.path.basename(j), ham=n, kablosuz=_h(d + '/id/bustype') == 5, kimlik=f'{v:04x}:{p:04x}:{u or n}'); o['pil'], o['sarj'] = pil(d); r.append(o)
    return r
def tani(v, p, n, u=''):
    'Marka adını yazar; bilinmiyorsa söylemez, tahmin etmez.'
    m = MARKA.get(v)
    if v == 0x054c: return dict(marka='Sony' if v == 0x054c and p in SONY and u else '', ad=(SONY.get(p) or 'PlayStation'), model=MODEL.get(p, '') if u else '', duzen='ps', bilinen=bool(p in SONY and u), uyumlu=not u)
    if v == 0x045e and (p in XBOX or 'x-box' in n.lower() or 'xbox' in n.lower()): return dict(marka='Microsoft', ad='Xbox', model=XBOX.get(p, ''), duzen='xbox', bilinen=True, uyumlu=False)
    if v == 0x057e: return dict(marka='Nintendo', ad='Nintendo', model='', duzen='nin', bilinen=True, uyumlu=False)
    l = n.lower(); duzen = 'ps' if re.search(r'playstation|ps[345]|dual ?(shock|sense)', l) else 'xbox' if re.search(r'x-?box|xinput|360', l) or v in (0x0e6f, 0x20d6, 0x24c6, 0x046d) else 'ps' if v in (0x0079, 0x0810, 0x2563) else 'xbox'
    if not m:        # adındaki marka: yalnızca genel olmayan kelimeler
        k = ' '.join(GENEL.sub(' ', n).split()[:2]); m = k if m is None and len(k) > 2 and not k.isdigit() else ''
    return dict(marka=m, ad=m, model='', duzen=duzen, bilinen=bool(m), uyumlu=False)
def pil(d):
    'Kolun pili: (yüzde ya da None, şarj oluyor mu)'
    k = d
    for _ in range(4):
        k = os.path.dirname(k)
        for q in glob.glob(k + '/power_supply/*'):
            s = _s(q + '/status') in ('Charging', 'Full'); c = _s(q + '/capacity')
            if c.isdigit(): return min(100, int(c)), s
            y = {'Critical': 5, 'Low': 15, 'Normal': 55, 'High': 80, 'Full': 100}.get(_s(q + '/capacity_level'))
            if y: return y, s
        if os.path.basename(k).startswith(('usb', 'pci')): break
    return None, False
DUGME = {'ps': dict(zip((0x130, 0x131, 0x133, 0x134), '✕○△□')), 'xbox': dict(zip((0x130, 0x131, 0x133, 0x134), 'ABXY')), 'nin': dict(zip((0x130, 0x131, 0x133, 0x134), 'BAXY'))}
ORTAK = {0x136: ('L1', 'LB', 'L'), 0x137: ('R1', 'RB', 'R'), 0x138: ('L2', 'LT', 'ZL'), 0x139: ('R2', 'RT', 'ZR'), 0x13a: ('Create', 'View', '−'), 0x13b: ('Options', 'Menu', '+'), 0x13c: ('PS', 'Xbox', 'Home'), 0x13d: ('L3', 'LS', 'LS'), 0x13e: ('R3', 'RS', 'RS')}
def dugme_adi(kod, duzen): return DUGME[duzen].get(kod) or (ORTAK[kod][('ps', 'xbox', 'nin').index(duzen)] if kod in ORTAK else None)
class Oku:                # /dev/input/jsN: düğme ve eksen durumları
    def __init__(s, yol):
        s.fd = os.open(yol, os.O_RDONLY | os.O_NONBLOCK); b = bytearray(1); fcntl.ioctl(s.fd, 0x80016a12, b); s.dn = b[0]; b = bytearray(1); fcntl.ioctl(s.fd, 0x80016a11, b); s.en = b[0]
        h = bytearray(1024); fcntl.ioctl(s.fd, 0x84006a34, h); s.dkod = list(struct.unpack('<512H', h))[:s.dn]; h = bytearray(64); fcntl.ioctl(s.fd, 0x80406a32, h); s.ekod = list(h)[:s.en]; s.d = [0]*s.dn; s.e = [0]*s.en
    def al(s):
        'Yeni olayları işle; döner: değişti mi. Kol çıkarsa OSError.'
        v = False
        while True:
            try: b = os.read(s.fd, 8)
            except BlockingIOError: return v
            if len(b) < 8: return v
            _, d, t, n = struct.unpack('<IhBB', b); t &= 0x7f; v = True
            if t == 1 and n < s.dn: s.d[n] = d
            if t == 2 and n < s.en: s.e[n] = d/32767
    def kapat(s): os.close(s.fd)
def titret(js, sn=.6, guc=.8):
    'Titreşim; döner: destekleniyor mu'
    import time
    for y in glob.glob(os.path.realpath('/sys/class/input/' + os.path.basename(js) + '/device') + '/event*'):
        try: f = os.open('/dev/input/' + os.path.basename(y), os.O_RDWR)
        except OSError: continue
        try:
            e = bytearray(struct.pack('<HhHHHHH2xHH', 0x50, -1, 0, 0, 0, int(sn*1000), 0, int(65535*guc), int(65535*guc)).ljust(48, b'\0')); fcntl.ioctl(f, 0x40304580, e); i = struct.unpack_from('<h', e, 2)[0]
            os.write(f, struct.pack('<qqHHi', 0, 0, 0x15, i, 1)); time.sleep(sn); os.write(f, struct.pack('<qqHHi', 0, 0, 0x15, i, 0)); return True
        except OSError: continue
        finally: os.close(f)
    return False
