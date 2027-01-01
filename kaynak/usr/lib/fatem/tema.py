# FATEM OS temaları. Görev çubuğu, başlat menüsü, pencere çerçevesi, uygulama renkleri ve duvar kâğıdı buradan seçilir.
import subprocess
B = '/usr/share/backgrounds/fatem/'
# yer: tam | yuzen | orta     bh: çubuk alanı     ic: (sol/sağ, üst, alt) boşluk     zemin: None ise renkli cam
T = {
 'yeni':      dict(ad='FATEM 2', gtk='FATEM-Yeni', duvar=B + '10-FATEM-2.jpg', yer='yuzen', bh=62, ic=(14, 5, 10), zemin=(.055, .085, .165, .93), r=15, liste=(.085, .125, .225), yazi=(.93, .96, 1), vurgu=(.31, .58, 1), vurgu2=(1, .73, .38), koyu=True, font='Open Sans'),
 'yeni-acik': dict(ad='FATEM 2 Açık', gtk='FATEM-Yeni-Acik', duvar=B + '11-FATEM-2-Acik.jpg', yer='yuzen', bh=62, ic=(14, 5, 10), zemin=(.975, .983, 1, .93), r=15, liste=(1, 1, 1), yazi=(.09, .14, .25), vurgu=(.16, .45, .93), vurgu2=(1, .66, .25), koyu=False, font='Open Sans'),
 'klasik':  dict(ad='FATEM Klasik', gtk='FATEM', duvar=None, yer='tam', bh=40, ic=(0, 0, 0), zemin=None, r=7, liste=(1, 1, 1), yazi=(1, 1, 1), vurgu=(.2, .6, 1), koyu=False, font='Open Sans'),
 'gaming':  dict(ad='Gaming', gtk='FATEM-Gaming', duvar=B + '7-Gaming.jpg', yer='yuzen', bh=60, ic=(14, 4, 10), zemin=(.035, .04, .075, .90), r=12, liste=(.06, .07, .12), yazi=(.9, .97, 1), vurgu=(.10, .89, 1), vurgu2=(1, .18, .53), koyu=True, font='Open Sans'),
 'kristal': dict(ad='Kristal', gtk='FATEM-Kristal', duvar=B + '8-Kristal.jpg', yer='orta', bh=50, ic=(0, 0, 0), zemin=(.95, .965, 1, .86), r=14, liste=(1, 1, 1), yazi=(.10, .14, .25), vurgu=(.36, .42, 1), koyu=False, font='Open Sans'),
 'gece':    dict(ad='Gece', gtk='FATEM-Gece', duvar=B + '2-Gece.jpg', yer='tam', bh=40, ic=(0, 0, 0), zemin=(.055, .06, .085, .93), r=7, liste=(.11, .12, .16), yazi=(.92, .94, .98), vurgu=(.29, .64, 1), koyu=True, font='Open Sans'),
 'kod':     dict(ad='Kod', gtk='FATEM-Kod', duvar=B + '9-Kod.jpg', yer='tam', bh=34, ic=(0, 0, 0), zemin=(.05, .07, .09, 1), r=2, liste=(.07, .095, .12), yazi=(.80, .90, .84), vurgu=(.24, .86, .52), koyu=True, font='DejaVu Sans Mono'),
}
SIRA = ('yeni', 'yeni-acik', 'klasik', 'gaming', 'kristal', 'gece', 'kod')
def kimlik(a): return 'gaming' if a.get('oyun_modu') else a.get('tema') if a.get('tema') in T else 'klasik'
ES = {'yeni': 'yeni-acik', 'yeni-acik': 'yeni', 'klasik': 'gece', 'gece': 'klasik', 'kristal': 'gece', 'kod': 'yeni-acik'}      # koyu/açık geçişinin karşılığı
def duvar(a):
    t = kimlik(a); return a.get('duvarlar', {}).get(t) or T[t]['duvar'] or a['duvar']
def uygula(a):
    'Pencere çerçevesi ve uygulama renklerini açık programlarda da anında değiştirir'
    g = T[kimlik(a)]['gtk']
    for k, p in (('xsettings', '/Net/ThemeName'), ('xfwm4', '/general/theme')): subprocess.run(['xfconf-query', '-c', k, '-p', p, '-n', '-t', 'string', '-s', g], capture_output=True)
def efekt(a):
    'Hafif Mod: pencere gölgeleri ve uygulama animasyonları'
    h = bool(a.get('hafif'))
    for k, p, t, v in (('xfwm4', '/general/show_frame_shadow', 'bool', not h), ('xfwm4', '/general/show_popup_shadow', 'bool', not h), ('xsettings', '/Gtk/EnableAnimations', 'bool', not h)): subprocess.run(['xfconf-query', '-c', k, '-p', p, '-n', '-t', t, '-s', 'true' if v else 'false'], capture_output=True)
def css(t):
    q = T[t]; k = lambda c, a=1: 'rgba(%d,%d,%d,%s)' % (*(round(x*255) for x in c[:3]), a); v, y, l = q['vurgu'], q['yazi'], q['liste']; r = min(10, q['r'])
    if t == 'klasik': return '.hizli label { color: white; font: 9.5pt "Open Sans"; } .hizli button { background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.25); box-shadow: none; border-radius: 4px; padding: 9px 11px; text-shadow: none; } .hizli button:hover { background: rgba(255,255,255,.28); } .hizli button.ac { background: rgba(90,180,255,.75); } .hizli button.duz { background: none; border: none; padding: 5px 9px; }'
    s = f'''
.cubuk button {{ color: {k(y)}; text-shadow: none; font: 9pt "{q['font']}"; }}
.cubuk button.gorev {{ border: none; border-radius: {r}px; margin: 3px 1px; background: none; box-shadow: none; }}
.cubuk button.gorev:hover, .cubuk button.tepsi:hover {{ background: {k(y, .14)}; border-radius: {r}px; }}
.cubuk button.acik {{ background: {k(y, .07)}; box-shadow: inset 0 -2px 0 0 {k(y, .35)}; border: none; }}
.cubuk button.etkin {{ background: {k(v, .20)}; box-shadow: inset 0 -3px 0 0 {k(v)}; }}
.cubuk button.coklu {{ box-shadow: inset 0 -3px 0 0 {k(v, .75)}, inset 0 0 0 1px {k(y, .16)}; }}
.cubuk button.goster {{ border-left: 1px solid {k(y, .18)}; box-shadow: none; }}
.basla button.oge, .basla button.sag {{ border: none; border-radius: {r}px; font: 9.5pt "{q['font']}"; }}
.basla button.oge label, .basla button.sag label {{ color: {k(y)}; text-shadow: none; }}
.basla button.oge:hover, .basla button.oge:focus, .basla button.sag:hover {{ background: {k(v, .22)}; border-color: transparent; }}
.basla button.guc {{ background: {k(v, .22)}; color: {k(y)}; border: 1px solid {k(v, .7)}; box-shadow: none; text-shadow: none; border-radius: {r}px; }}
.basla button.guc:hover {{ background: #c8324a; color: white; }}
.basla .grup {{ color: {k(v)}; font: bold 9pt "{q['font']}"; }}
.basla entry {{ background: {k(y, .08)}; color: {k(y)}; border: 1px solid {k(v, .45)}; border-radius: {r}px; font: 9.5pt "{q['font']}"; }}
.basla separator {{ background: {k(y, .16)}; }}
.balon {{ background: {k(l)}; border: 1px solid {k(v, .7)}; }} .balon label {{ color: {k(y)}; }} .balon button {{ color: {k(y)}; }}
.oniz label {{ color: {k(y)}; text-shadow: none; }} .oniz button {{ background: {k(y, .08)}; border: 1px solid {k(y, .18)}; border-radius: {r}px; }} .oniz button:hover {{ background: {k(v, .30)}; }}
.acilir {{ background: {k(l)}; color: {k(y)}; border: 1px solid {k(v, .6)}; font: 9.5pt "{q['font']}"; }}
'''
    if t.startswith('yeni'): s += f'''
.cubuk button.gorev {{ border-radius: 11px; margin: 2px 2px; }} .cubuk button.acik {{ background: {k(y, .08)}; box-shadow: inset 0 -2px 0 -0px {k(y, .30)}; }} .cubuk button.etkin {{ background: {k(v, .24)}; box-shadow: inset 0 -3px 0 0 {k(v)}; }} .cubuk button.tepsi {{ border-radius: 11px; }}
.basla entry {{ font: 11pt "Open Sans"; min-height: 36px; border-radius: 18px; padding: 0 14px; border-color: {k(y, .16)}; }} .basla entry:focus {{ border-color: {k(v)}; }}
.basla button.kare {{ background: none; border: none; box-shadow: none; border-radius: 12px; padding: 10px 4px; outline: none; }} .basla button.kare label {{ color: {k(y)}; font: 9pt "Open Sans"; }} .basla button.kare:hover, .basla button.kare:focus {{ background: {k(v, .20)}; }}
.basla .bolum {{ color: {k(y)}; font: bold 10.5pt "Open Sans"; }} .basla button.hap {{ background: {k(y, .09)}; border: none; box-shadow: none; border-radius: 14px; color: {k(y)}; padding: 3px 14px; text-shadow: none; }} .basla button.hap:hover {{ background: {k(v, .28)}; }}
.basla button.guc {{ background: {k(y, .09)}; border: none; border-radius: 19px; min-width: 38px; min-height: 30px; }}'''
    s += f'''
.hizli {{ background: transparent; }} .hizli label {{ color: {k(y)}; font: 9.5pt "{q['font']}"; text-shadow: none; }} .hizli button {{ background: {k(y, .08)}; border: none; box-shadow: none; border-radius: {max(4, q['r']-2)}px; padding: 9px 11px; text-shadow: none; outline: none; }} .hizli button:hover {{ background: {k(y, .16)}; }}
.hizli button.ac {{ background: {k(v)}; }} .hizli button.ac label {{ color: {'#04121a' if t in ('gaming', 'kod') else '#ffffff'}; }} .hizli button.ac:hover {{ background: {k(v, .85)}; }} .hizli button.duz {{ background: none; padding: 5px 9px; }} .hizli button.duz:hover {{ background: {k(y, .12)}; }}'''
    s += f'.hizli scale trough {{ min-height: 6px; border: none; border-radius: 4px; background: {k(y, .22)}; }} .hizli scale highlight {{ border: none; border-radius: 4px; background: {k(v)}; }} .hizli scale slider {{ min-width: 18px; min-height: 18px; margin: -7px; border: none; border-radius: 10px; background: {k(y)}; box-shadow: none; }}'
    if t == 'gaming': s += '.cubuk button { font-weight: bold; } .cubuk button.etkin { box-shadow: inset 0 -3px 0 0 #19e3ff, inset 0 -5px 8px -3px rgba(25,227,255,.8); } .basla button.oge:hover label, .basla button.sag:hover label { color: #19e3ff; } .basla button.guc { border-color: #ff2e88; background: rgba(255,46,136,.18); }'
    if t == 'kristal': s += '.cubuk button.gorev { margin: 5px 2px; } .cubuk button.acik { background: none; box-shadow: inset 0 -2px 0 0 rgba(26,36,64,.30); } .cubuk button.etkin { background: rgba(255,255,255,.75); box-shadow: inset 0 -3px 0 0 #5c6bff; }'
    return s
