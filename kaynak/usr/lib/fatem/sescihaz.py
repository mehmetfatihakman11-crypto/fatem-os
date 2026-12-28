# Ses giriş ve çıkış cihazları. Kartların bütün uçları (hoparlör, kulaklık, HDMI, mikrofon) ayrı ayrı listelenir.
import json, os, subprocess
from dil import tr_
O = {**os.environ, 'LC_ALL': 'C.UTF-8'}
def pa(*k): return subprocess.run(['pactl', *k], capture_output=True, text=True, env=O, errors='replace')
def js(t):
    try: return json.loads(pa('-f', 'json', 'list', t).stdout or '[]')
    except ValueError: return []
def ad_(u, d):           # ucun okunur adı
    u = u.lower()
    for k, m in (('hdmi', None), ('displayport', None), ('headphone', tr_('Kulaklık')), ('headset-mic', tr_('Kulaklık mikrofonu')), ('headset', tr_('Kulaklık')), ('speaker', tr_('Hoparlör')), ('internal-mic', tr_('Dahili mikrofon')), ('input-mic', tr_('Mikrofon')), ('[in] mic', tr_('Mikrofon')), ('lineout', tr_('Hat çıkışı')), ('linein', tr_('Hat girişi'))):
        if k in u: return m or d or u
    return d or u
def giris_mi(p): return '-input' in p or p.startswith('[In]')
def cihazlar(giris):
    '[(kimlik, ad, seçili)]   kimlik: (kart, uç) ya da (None, aygıt adı)'
    A = js('sources' if giris else 'sinks'); v = pa('get-default-source' if giris else 'get-default-sink').stdout.strip(); r = []; kartli = set(); K = js('cards')
    kart = {k['name']: k for k in K}; no = {k['index']: k['name'] for k in K}
    def sahip(a): n = a.get('card'); return no.get(n) if n is not None and n in no else next((x for x in kart if x.replace('alsa_card.', '').replace('bluez_card.', '') in a['name']), None)
    var = next((a for a in A if a['name'] == v), None)
    for ad, k in kart.items():
        q = k['properties'].get('device.description') or k['properties'].get('alsa.card_name') or ad; q = {'HDA Intel PCH': tr_('Dahili'), 'HDA Intel': tr_('Dahili'), 'Built-in Audio': tr_('Dahili'), 'Dahili Ses': tr_('Dahili')}.get(q, q)
        for u, p in (k.get('ports') or {}).items():
            if giris_mi(u) != giris or p.get('availability') == 'not available': continue
            r.append(((ad, u), f"{ad_(u, p.get('description'))}  –  {q}", bool(var and sahip(var) == ad and var.get('active_port') == u))); kartli.add(ad)
    for a in A:
        if a['name'].startswith('fatem_sessiz') or a['name'].endswith('.monitor') or sahip(a) in kartli: continue
        r.append(((None, a['name']), a.get('description') or a['name'], a['name'] == v))
    n = [x[1] for x in r]
    return [(k, f'{m} ({n[:i+1].count(m)})' if n.count(m) > 1 else m, s) for i, (k, m, s) in enumerate(r)]
def sec(giris, kim):
    kart, uc = kim; t, kisa = ('sources', 'source') if giris else ('sinks', 'sink')
    def bul(): return next((a for a in js(t) if any((q.get('name') if isinstance(q, dict) else q) == uc for q in (a.get('ports') or [])) and kart.split('.', 1)[-1] in a['name'] and not a['name'].endswith('.monitor')), None)
    if kart is None: ad = uc
    else:
        a = bul()
        if not a:                       # uç başka bir kart profilinde (ör. HDMI): diğer yönü bozmayan en iyi profile geç
            k = next((x for x in js('cards') if x['name'] == kart), None)
            if not k: return False
            P = k['profiles']; diger = [y for y in k.get('active_profile', '').split('+') if y.startswith('output:' if giris else 'input:')]
            l = [p for p in k['ports'][uc].get('profiles', []) if p in P and P[p].get('available', True)]
            if not l: return False
            pa('set-card-profile', kart, max(l, key=lambda p: (all(y in p for y in diger), P[p].get('priority', 0)))); a = bul()
            if not a: return False
        ad = a['name']; pa(f'set-{kisa}-port', ad, uc)
    pa(f'set-default-{kisa}', ad); pa(f'set-{kisa}-mute', ad, '0')
    for a in js('source-outputs' if giris else 'sink-inputs'):       # çalan sesler de yeni cihaza geçsin
        if giris and 'fatem_sessiz' in str(a.get('source')): continue
        pa('move-source-output' if giris else 'move-sink-input', str(a['index']), ad)
    return True
