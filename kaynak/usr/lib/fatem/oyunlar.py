# FATEM OS: kurulu oyunların listesi (Oyun Merkezi ve Koltuk Modu)
import os, re, glob
from dil import tr_
def steam():              # kurulu Steam oyunları: [(ad, numara)]
    r = {}; ev = os.path.expanduser('~')
    for k in (ev + '/.steam/steam', ev + '/.steam/debian-installation', ev + '/.local/share/Steam'):
        try: d = {k} | set(re.findall(r'"path"\s+"([^"]+)"', open(k + '/steamapps/libraryfolders.vdf', errors='replace').read()))
        except OSError: continue
        for y in d:
            for m in glob.glob(glob.escape(y) + '/steamapps/appmanifest_*.acf'):
                try: b = open(m, errors='replace').read()
                except OSError: continue
                n = re.search(r'"name"\s+"([^"]+)"', b); i = re.search(r'"appid"\s+"(\d+)"', b)
                if n and i and not re.search(r'^(Proton|Steam Linux Runtime|Steamworks)', n[1]): r[i[1]] = n[1]
    return sorted(((a, i) for i, a in r.items()), key=lambda x: x[0].casefold())
def hepsi():
    'Kurulu oyunlar: [(ad, tür, simge, komut)]'
    import winexe, katalog
    r = [(o['ad'], tr_('Windows oyunu'), o['simge'], ['fatem-ac', o['kimlik'] + '.desktop']) for o in winexe.liste() if o['oyun']] + [(a, tr_('Steam oyunu'), 'steam', ['steam', 'steam://rungameid/' + i]) for a, i in steam()]
    r += [(p['ad'], tr_('Oyun'), p['simge'], ['fatem-ac', p['masa']]) for p in katalog.K.values() if p.get('oyun') and p.get('masa') and katalog.kurulu(p)]
    return r + [(tr_(a), tr_('FATEM ile gelir'), s, ['fatem-ac', d]) for a, s, d in (('Yılan', 'fatem-yilan', 'fatem-yilan.desktop'), ('Solitaire', 'gnome-aisleriot', 'sol.desktop'), ('Mayın Tarlası', 'org.gnome.Mines', 'org.gnome.Mines.desktop')) if os.path.exists('/usr/share/applications/' + d)]
