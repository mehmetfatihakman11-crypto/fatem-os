# FATEM OS çeviri altyapısı. Kaynak dil Türkçe; dil/en.json tam, diğerleri eksik yazılarda İngilizceye döner.
import os, json, locale
sys_yol = '/usr/share/fatem/dil/'
def _oku(k):
    try: return json.load(open(sys_yol + k + '.json', encoding='utf8'))
    except (OSError, ValueError): return {}
def kod():
    k = os.environ.get('FATEM_DIL')
    if not k:
        try: k = open('/var/lib/fatem/dil').read().strip()
        except OSError: k = 'tr'
    return k or 'tr'
KOD = kod(); _S = {}
def yukle(k):
    global KOD, _S
    KOD = k
    if k == 'tr': _S = {}; return
    _S = _oku('en'); b = k.replace('@', '_').split('_')[0]
    if b != 'en': _S.update(_oku(b))
    if k not in ('en', b): _S.update(_oku(k))
yukle(KOD)
def tr_(s): return _S.get(s, s)
try: locale.setlocale(locale.LC_TIME, '')
except locale.Error: pass
_TA = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık']; _TG = ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar']; _TK = ['Pt', 'Sa', 'Ça', 'Pe', 'Cu', 'Ct', 'Pz']
def _yerel(ad, sira, n):
    try: return [locale.nl_langinfo(getattr(locale, f'{ad}_{i}')) for i in sira]
    except Exception: return n
if KOD == 'tr': AYLAR, GUNLER, KISA = _TA, _TG, _TK
else: AYLAR = _yerel('MON', range(1, 13), _TA); GUNLER = _yerel('DAY', (2, 3, 4, 5, 6, 7, 1), _TG); KISA = [g[:3] for g in _yerel('ABDAY', (2, 3, 4, 5, 6, 7, 1), _TK)]
