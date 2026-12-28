#!/usr/bin/python3
# FATEM SETTINGS: masaüstünden önce açılan ayar, donanım testi ve kurtarma ekranı. Kendi X ortamında, yönetici olarak çalışır.
# Bilgisayarın anakartındaki BIOS'a dokunmaz. Açılamazsa bios.py klasik metin ekranına döner.
import gi, sys, os, re, time, math, json, threading, subprocess, datetime, glob, shutil, wave, struct
for n, v in (('Gtk', '3.0'), ('Gdk', '3.0'), ('PangoCairo', '1.0')): gi.require_version(n, v)
from gi.repository import Gtk, Gdk, GLib, Pango, PangoCairo
import cairo
sys.path.insert(0, '/usr/lib/fatem'); sys.dont_write_bytecode = True
from dil import tr_
import bios, donanim as dn
SUR = open('/usr/lib/fatem/surum').read().strip(); YETKI = '/usr/lib/fatem/yetki'; CANLI = 'boot=live' in bios.dosya('/proc/cmdline'); EV = '/home/fatem'
A, P, M, Y, S, K = (.10, .89, 1), (1, .18, .53), (.48, .42, 1), (.25, .92, .55), (1, .74, .2), (1, .27, .32); BEYAZ = (.93, .97, 1); GRI = (.58, .66, .78)
def ANA(f, *a): GLib.idle_add(f, *a, priority=GLib.PRIORITY_HIGH)      # sonuçlar çizimin arkasında beklemesin
def yuv(c, x, y, w, h, r): c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2); c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
def kes(c, x, y, w, h, k): c.new_path(); c.move_to(x+k, y); c.line_to(x+w, y); c.line_to(x+w, y+h-k); c.line_to(x+w-k, y+h); c.line_to(x, y+h); c.line_to(x, y+k); c.close_path()       # köşesi kesik kart
SAYFA = [('ana', tr_('Ana Sayfa')), ('ayar', tr_('Ayarlar')), ('acilis', tr_('Açılış')), ('test', tr_('Donanım Testi')), ('disk', tr_('Disk Sağlığı')), ('kurtar', tr_('Kurtarma')), ('guven', tr_('Güvenlik')), ('cik', tr_('Çıkış'))]
class UI(Gtk.Window):
    def __init__(s):
        super().__init__(title='FATEM SETTINGS'); g = Gdk.Screen.get_default(); s.W, s.H = g.get_width(), g.get_height(); s.set_decorated(False); s.set_default_size(s.W, s.H); s.move(0, 0); s.z = max(.72, min(1.7, min(s.W/1280, s.H/720)))
        s.a = bios.oku(); s.ilk = json.dumps(s.a, sort_keys=True); s.p = 0; s.i = 0; s.kay = 0; s.nav = True; s.alan = []; s.ust = None; s.modal = None; s.sahne = None; s.cpu = 0; s.o = None; s.t0 = time.time(); s.fark = 0; s.sag = {}; s.uyari = []; s.dl = dn.diskler(); s.isi = s.fan = None; s.not_ = ''
        s.d = Gtk.DrawingArea(); s.add(s.d); s.d.connect('draw', s.ciz); s.d.add_events(Gdk.EventMask.POINTER_MOTION_MASK | Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.SCROLL_MASK); s.d.connect('motion-notify-event', s.fare); s.d.connect('button-press-event', s.tik); s.d.connect('scroll-event', s.teker); s.connect('key-press-event', s.tus); s.connect('key-release-event', s.birak); s.connect('destroy', Gtk.main_quit)
        s.arka = s.arkaplan(); s.olc(); GLib.timeout_add(1000, s.olc); GLib.timeout_add(70, s.tik_)
        def f():
            r = {x['ad']: dn.saglik(x['ad']) for x in s.dl}
            ANA(lambda: (s.sag.update(r), s.yenile()) and False)
        threading.Thread(target=f, daemon=True).start()
        try: s.kurtarma = open('/run/fatem/kurtarma').read().strip()
        except OSError: s.kurtarma = None
        if s.kurtarma is not None: s.p = 5; s.nav = False
    def yenile(s): s.d.queue_draw()
    def tik_(s):
        if s.modal and s.modal.get('is') or time.time()-s.t0 < .8: s.yenile()
        return True
    def olc(s):
        l = [int(x) for x in bios.dosya('/proc/stat').splitlines()[0].split()[1:9]]; b, t = l[3]+l[4], sum(l)
        if s.o and t > s.o[1]: s.cpu = max(0, min(100, 100*(1-(b-s.o[0])/(t-s.o[1]))))
        s.o = (b, t); s.isi, s.fan = dn.isi(), dn.fan(); s.yenile(); return True
    # ---------------------------------------------------------------- çizim araçları
    def arkaplan(s):
        f = cairo.ImageSurface(cairo.FORMAT_RGB24, s.W, s.H); c = cairo.Context(f); g = cairo.LinearGradient(0, 0, s.W, s.H); [g.add_color_stop_rgb(p, *r) for p, r in ((0, (.03, .04, .09)), (.55, (.045, .055, .12)), (1, (.08, .03, .10)))]; c.set_source(g); c.paint()
        for x, y, r, q in ((s.W*.1, 0, s.W*.5, A), (s.W, s.H, s.W*.5, P)): g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *q, .16); g.add_color_stop_rgba(1, *q, 0); c.set_source(g); c.paint()
        c.set_line_width(1)                            # eğik devre çizgileri
        for i in range(-20, 60): x = i*46*s.z; c.move_to(x, 0); c.line_to(x+s.H*.5, s.H); c.set_source_rgba(.6, .8, 1, .022 if i % 4 else .05); c.stroke()
        return f
    def yazi(s, c, m, x, y, b, r=BEYAZ, a=1, kal=False, ort=0, gen=0, satir=1):
        l = s.create_pango_layout(m); l.set_font_description(Pango.FontDescription(f'Open Sans {"Bold " if kal else ""}{max(6, b*s.z*.75):.1f}'))
        if gen: l.set_width(int(gen*1024)); l.set_ellipsize(Pango.EllipsizeMode.END if satir == 1 else 0); l.set_wrap(Pango.WrapMode.WORD_CHAR)
        w, h = l.get_pixel_size(); c.move_to(x-(w if ort == 2 else w/2 if ort == 1 else 0) if not (gen and ort == 1) else x-w/2, y); c.set_source_rgba(*r, a)
        if gen and ort == 1: l.set_alignment(1); c.move_to(x-gen/2, y)
        PangoCairo.show_layout(c, l); return w, h
    def simge(s, c, ad, x, y, b, r):
        c.save(); c.translate(x, y); c.scale(b/24, b/24); c.set_source_rgba(*r, 1); c.set_line_width(2); c.set_line_cap(1); c.set_line_join(1); c.new_path(); N = lambda *p: [(c.move_to if i == 0 else c.line_to)(*q) for i, q in enumerate(p)]
        if ad == 'ana': N((3, 12), (12, 4), (21, 12)); N((6, 10), (6, 20), (18, 20), (18, 10))
        elif ad == 'ayar':
            for y_, k in ((6, 15), (12, 8), (18, 17)): N((3, y_), (21, y_)); c.new_sub_path(); c.arc(k, y_, 2.4, 0, 7)
        elif ad == 'acilis': c.arc(12, 13, 8, -math.pi/2+.6, 1.5*math.pi-.6); N((12, 3), (12, 12))
        elif ad == 'test': N((2, 12), (7, 12), (10, 5), (14, 19), (17, 12), (22, 12))
        elif ad == 'disk': yuv(c, 3, 5, 18, 14, 2); c.new_sub_path(); c.arc(10, 12, 3.6, 0, 7); N((17, 9), (17, 9.1)); N((17, 15), (17, 15.1))
        elif ad == 'kurtar': c.arc(12, 12, 9, 0, 7); c.new_sub_path(); c.arc(12, 12, 4, 0, 7); [N((12+4*math.cos(q), 12+4*math.sin(q)), (12+9*math.cos(q), 12+9*math.sin(q))) for q in (.785, 2.356, 3.927, 5.498)]
        elif ad == 'guven': yuv(c, 5, 11, 14, 10, 2); c.new_sub_path(); c.arc(12, 11, 4.5, math.pi, 0)
        elif ad == 'cik': N((10, 4), (4, 4), (4, 20), (10, 20)); N((9, 12), (21, 12)); N((17, 8), (21, 12), (17, 16))
        c.stroke(); c.restore()
    def orb(s, c, x, y, r):
        g = cairo.RadialGradient(x, y+r*.5, 0, x, y, r); g.add_color_stop_rgb(0, .25, .75, 1); g.add_color_stop_rgb(1, .03, .2, .5); c.new_path(); c.arc(x, y, r, 0, 7); c.set_source(g); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .55); c.set_line_width(1.5); c.stroke(); s.yazi(c, 'F', x, y-r*.86, r/s.z*1.28, kal=True, ort=1)
    def ibre(s, c, x, y, r, o, m, ad, renk=None):
        o = max(.005, min(1, o)); q = renk or (A if o < .7 else S if o < .87 else K); b = .75*math.pi
        for e, k, w in ((1, (1, 1, 1, .09), 9), (o, (*q, .2), 16), (o, (*q, 1), 7)): c.new_path(); c.arc(x, y, r, b, b+1.5*math.pi*e); c.set_source_rgba(*k); c.set_line_width(w*s.z); c.set_line_cap(1); c.stroke()
        s.yazi(c, m, x, y-17*s.z, 25, kal=True, ort=1); s.yazi(c, ad, x, y+r*1.02, 13, GRI, ort=1)
    def kart(s, c, x, y, w, h, r=(1, 1, 1), a=.05, cizgi=None): kes(c, x, y, w, h, 12*s.z); c.set_source_rgba(*r, a); c.fill_preserve(); c.set_source_rgba(*(cizgi or (.5, .7, 1)), .9 if cizgi else .16); c.set_line_width(1.4 if cizgi else 1); c.stroke()
    # ---------------------------------------------------------------- sayfa içerikleri
    def ogeler(s):
        a = s.a; p = SAYFA[s.p][0]; E = [True, False]; ek = lambda v: tr_('Açık') if v else tr_('Kapalı')
        def O(ad, k, l=E, y=ek, alt=''): return dict(ad=ad, k=k, l=l, y=y, alt=alt)
        def D(ad, f, alt='', r=None): return dict(ad=ad, f=f, alt=alt, r=r)
        B = lambda m: dict(baslik=m); G = lambda ad, d, r=None: dict(ad=ad, d=d, bilgi=True, r=r); n = datetime.datetime.now()+datetime.timedelta(seconds=s.fark); ot = lambda v: {'Otomatik': tr_('Otomatik'), 'Dile göre': tr_('Dile göre')}.get(v, v)
        if p == 'ana':
            l = [dict(uyari=u, r=r) for u, r in s.uyarilar()]
            return l + [O(tr_("Gaming Mode'da başla"), 'oyun', alt=tr_('Masaüstü açılınca Gaming Mode kendiliğinden devreye girer')), O(tr_('Hızlı açılış'), 'hizli', alt=tr_('Bekleme, karşılama ekranı ve açılış sesi atlanır')), B(tr_('Bilgisayar')), G(tr_('Model'), dn.makine()), G(tr_('İşlemci'), f'{dn.cpu()}  ({os.cpu_count()})')] + [G(tr_('USB disk') if d['usb'] else tr_('Disk'), f"{d['model']}   {d['boy']/1e9:.0f} GB") for d in s.dl] + [G('FATEM OS', SUR), G(tr_('Açılış türü'), 'UEFI' if os.path.exists('/sys/firmware/efi') else 'Legacy')]
        if p == 'ayar': return [B(tr_('Saat')), D(tr_('Sistem saati'), lambda: s.zaman('%H:%M', tr_('Yeni saat (SS:DD)')), n.strftime('%H:%M:%S')), D(tr_('Sistem tarihi'), lambda: s.zaman('%d.%m.%Y', tr_('Yeni tarih (GG.AA.YYYY)')), n.strftime('%d.%m.%Y')), B(tr_('Donanım')), O(tr_('Ses kartı'), 'ses'), O(tr_('Kablolu ağ'), 'ag'), O('Num Lock', 'numlock'), O(tr_('Klavye düzeni'), 'klavye', list(bios.KL), ot), O(tr_('Ekran çözünürlüğü'), 'cozunurluk', ['Otomatik', '1024x768', '1280x720', '1366x768', '1600x900', '1920x1080'], ot), B(tr_('Görünüm')), O(tr_('Bu ekranın görünümü'), 'arayuz', ['modern', 'klasik'], lambda v: tr_('Modern') if v == 'modern' else tr_('Klasik'))]
        if p == 'acilis':
            LO = {'mavi': tr_('Mavi'), 'neon': 'Neon', 'altin': tr_('Altın'), 'zumrut': tr_('Zümrüt')}; SE = {'klasik': tr_('Klasik'), 'gaming': 'Gaming', 'retro': 'Retro', 'sakin': tr_('Sakin')}
            return [O(tr_("Gaming Mode'da başla"), 'oyun'), O(tr_('Hızlı açılış'), 'hizli', alt=tr_('Bekleme, karşılama ekranı ve açılış sesi atlanır')), O(tr_('Menüde bekleme'), 'bekleme', [2, 5, 10, 20], lambda v: tr_('{} saniye').format(v)), B(tr_('Karşılama')), O(tr_('Karşılama ekranı'), 'hosgeldin'), O(tr_('Karşılama rengi'), 'logo', list(LO), lambda v: LO.get(v, v)), O(tr_('Açılış sesi'), 'acilis_sesi'), O(tr_('Ses seçimi'), 'ses_adi', list(SE), lambda v: SE.get(v, v)), D(tr_('Sesi dinle'), s.dinle)]
        if p == 'test': return [D(tr_('Bellek (RAM) testi'), s.t_ram, tr_('Boş belleğe desen yazıp geri okur, birkaç dakika sürebilir')), D(tr_('Disk okuma testi'), s.t_disk, tr_('Diskin her yerinden örnek okur, dosyalara dokunmaz')), D(tr_('Ekran testi'), lambda: s.sahneye('ekran'), tr_('Ölü nokta ve renk bozukluğu arar')), D(tr_('Klavye testi'), lambda: s.sahneye('klavye'), tr_('Bastığın tuşlar ekranda yanar')), D(tr_('Hoparlör testi'), s.t_ses, tr_('Önce sol, sonra sağ hoparlör çalar')), B(tr_('Anlık değerler')), G(tr_('İşlemci sıcaklığı'), f'{s.isi} °C' if s.isi else tr_('Algılayıcı yok'), None if not s.isi or s.isi < 75 else S if s.isi < 90 else K), G(tr_('Fan'), f'{s.fan} rpm' if s.fan else tr_('Algılayıcı yok') if s.fan is None else tr_('Duruyor')), G(tr_('Saat pili'), tr_('Bitmiş olabilir') if dn.saat_pili() else tr_('Sorun görünmüyor'), S if dn.saat_pili() else Y)]
        if p == 'disk':
            l = []
            for d in s.dl:
                g, r = s.sag.get(d['ad'], (None, {})); m, q = {None: (tr_('Okunuyor...'), GRI), 'iyi': (tr_('İyi'), Y), 'dikkat': (tr_('Dikkat: bozulma işaretleri var'), S), 'kotu': (tr_('Kötü: hemen yedek al'), K), 'yok': (tr_('Sağlık bilgisi okunamadı'), GRI)}[g]; l += [B(f"{d['model']}   {d['boy']/1e9:.0f} GB"), G(tr_('Durum'), m, q)]
                for k, t in (('bozuk', tr_('Değiştirilmiş bozuk alan')), ('bekleyen', tr_('Şüpheli alan')), ('okunamayan', tr_('Okunamayan alan')), ('hata', tr_('Kayıtlı hata'))):
                    if k in r: l.append(G(t, str(r[k]), S if r[k] else None))
                if r.get('omur') is not None: l.append(G(tr_('Kalan ömür'), f"%{r['omur']}"))
                if r.get('saat'): l.append(G(tr_('Çalışma süresi'), tr_('{} saat').format(r['saat'])))
                if r.get('isi'): l.append(G(tr_('Sıcaklık'), f"{r['isi']} °C"))
            return l + [D(tr_('Disk okuma testi'), s.t_disk, tr_('Diskin her yerinden örnek okur, dosyalara dokunmaz')), D(tr_('Dosyaları USB belleğe kurtar'), s.usb)]
        if p == 'kurtar':
            l = [dict(uyari=tr_('FATEM birkaç kez düzgün açılamadı. Buradan onarabilir ya da Çıkış bölümünden normal açmayı deneyebilirsin.'), r=S)] if s.kurtarma == 'acilmadi' else []
            if CANLI: l.append(dict(uyari=tr_('FATEM şu an USB veya ISO üzerinden çalışıyor. Kurtarma, diske kurulu FATEM içindir.'), r=S))
            return l + [D(tr_('Geri yükleme noktasına dön'), s.nokta, tr_('Programlar ve sistem ayarları o güne döner, belgelerin kalır')), D(tr_('Son güncellemeyi geri al'), lambda: s.sor(tr_('Son güncelleme geri alınsın mı?'), lambda: s.is_yap(tr_('Son güncelleme geri alınıyor'), [YETKI, 'geri-al']))), D(tr_('Dosyaları USB belleğe kurtar'), s.usb, tr_('Belgeler, resimler, indirilenler ve masaüstü kopyalanır; hiçbir şey silinmez')), D(tr_('Unutulan parolayı sıfırla'), s.parola, tr_('FATEM hesabına yeni parola verir')), D(tr_('Masaüstü ayarlarını sıfırla'), s.masaustu, tr_('Tema, duvar kâğıdı ve pencere ayarları ilk hâline döner'))]
        if p == 'guven': return [G(tr_('Açılış parolası'), tr_('Ayarlı') if a['parola'] else tr_('Yok'), Y if a['parola'] else None), D(tr_('Açılış parolası belirle'), s.ac_parola, tr_('Bilgisayar her açıldığında ve bu ekrana girerken sorulur')), *([D(tr_('Açılış parolasını kaldır'), lambda: (a.update(parola=''), s.yenile()))] if a['parola'] else []), dict(uyari=tr_('Açılış parolası yoksa bilgisayarının başına geçen biri bu ekrandan FATEM parolanı sıfırlayabilir.'), r=GRI)]
        return [D(tr_('Kaydet ve çık'), lambda: s.cik(True), 'F10', Y), D(tr_('Kaydetmeden çık'), lambda: s.cik(False), 'Esc'), D(tr_('Varsayılan ayarlara dön'), s.varsay, 'F9'), D(tr_('Yeniden başlat'), lambda: s.guc('reboot')), D(tr_('Bilgisayarı kapat'), lambda: s.guc('poweroff'))]
    def uyarilar(s):
        l = []
        if dn.saat_pili(): l.append((tr_('Anakarttaki saat pili bitmiş olabilir. Saat her açılışta geri kalıyorsa pili (genelde CR2032) bir büyüğüne veya tamirciye değiştirt.'), S))
        for d in s.dl:
            g = s.sag.get(d['ad'], (None,))[0]
            if g in ('dikkat', 'kotu'): l.append((tr_('{} diski bozulmaya başlamış olabilir. Önemli dosyalarını hemen yedekle.').format(d['model']), K if g == 'kotu' else S))
        if s.isi and s.isi > 88: l.append((tr_('İşlemci çok sıcak ({} °C). Havalandırmayı ve tozu kontrol et.').format(s.isi), K))
        return l
    secilir = staticmethod(lambda o: 'f' in o or 'l' in o)
    # ---------------------------------------------------------------- ana çizim
    def ciz(s, _, c):
        z = s.z; W, H = s.W, s.H; s.alan = []
        if s.sahne: getattr(s, 'c_' + s.sahne['ad'])(c); s.modal and s.c_modal(c); return True
        c.set_source_surface(s.arka, 0, 0); c.paint(); n = datetime.datetime.now()+datetime.timedelta(seconds=s.fark); u = 74*z
        c.set_source_rgba(0, 0, 0, .35); c.rectangle(0, 0, W, u); c.fill(); g = cairo.LinearGradient(0, 0, W, 0); [g.add_color_stop_rgba(p, *r, 1) for p, r in ((0, A), (.5, M), (1, P))]; c.set_source(g); c.rectangle(0, u, W, 2*z); c.fill()
        s.orb(c, 46*z, u/2, 22*z); w, _ = s.yazi(c, 'FATEM', 82*z, 17*z, 28, kal=True); s.yazi(c, 'SETTINGS', 82*z+w+9*z, 17*z, 28, A); s.yazi(c, n.strftime('%H:%M'), W-28*z, 8*z, 32, kal=True, ort=2); s.yazi(c, n.strftime('%d.%m.%Y'), W-28*z, 47*z, 12, GRI, ort=2)
        x = W-190*z
        for m, v, q in ((tr_('Fan'), f'{s.fan} rpm' if s.fan else '–', A), (tr_('Sıcaklık'), f'{s.isi}°C' if s.isi else '–', A if not s.isi or s.isi < 75 else S if s.isi < 88 else K), ('CPU', f'%{s.cpu:.0f}', A)):
            if x > 520*z: s.yazi(c, v, x, 17*z, 17, q, kal=True, ort=2); s.yazi(c, m, x, 43*z, 11, GRI, ort=2)
            x -= 96*z
        nw = 236*z; c.set_source_rgba(0, 0, 0, .22); c.rectangle(0, u+2*z, nw, H); c.fill(); y = u+18*z; ah = 46*z       # sol menü
        for i, (k, m) in enumerate(SAYFA):
            se = i == s.p; h = s.ust == ('n', i)
            if se or h: kes(c, 12*z, y, nw-24*z, ah-6*z, 9*z); c.set_source_rgba(*(A if se else (1, 1, 1)), .17 if se else .06); c.fill()
            if se: c.set_source_rgba(*A, 1); c.rectangle(12*z, y+9*z, 3*z, ah-15*z); c.fill()
            if se and s.nav: kes(c, 12*z, y, nw-24*z, ah-6*z, 9*z); c.set_source_rgba(*A, .9); c.set_line_width(1.5); c.stroke()
            s.simge(c, k, 28*z, y+9*z, 22*z, A if se else GRI); s.yazi(c, m, 62*z, y+8*z, 16, BEYAZ if se else (.78, .84, .92), kal=se, gen=nw-80*z); s.alan.append((12*z, y, nw-24*z, ah-6*z, ('n', i), lambda i=i: s.git(i))); y += ah
        X = nw+30*z; G = W-X-30*z; y0 = u+22*z; s.yazi(c, SAYFA[s.p][1], X, y0-4*z, 25, kal=True); y = y0+46*z; alt = H-46*z
        if SAYFA[s.p][0] == 'ana' and H/z > 560:
            t, b = dn.bellek(); kh = 172*z; s.kart(c, X, y, G, kh); r = 54*z; q = G/3
            s.ibre(c, X+q*.5, y+74*z, r, s.cpu/100, f'%{s.cpu:.0f}', tr_('İşlemci')); s.ibre(c, X+q*1.5, y+74*z, r, 1-b/t, f'%{100*(1-b/t):.0f}', f'RAM  {t/1024:.1f} GB'); s.ibre(c, X+q*2.5, y+74*z, r, (s.isi or 0)/100, f'{s.isi}°' if s.isi else '–', tr_('Sıcaklık'), None if s.isi else GRI); y += kh+14*z
        l = s.ogeler(); s.i = min(s.i, len(l)-1); c.save(); c.rectangle(X-8*z, y-3*z, G+16*z, alt-y); c.clip(); top = y; Yk = []; yy = y-s.kay
        for i, o in enumerate(l):
            if 'baslik' in o: h = 38*z
            elif 'uyari' in o: h = 62*z
            else: h = (38 if o.get('bilgi') else 56 if o.get('alt') and 'l' in o or o.get('alt') and len(o['alt']) > 12 else 48)*z
            Yk.append((yy, h)); gor = yy+h > top-4 and yy < alt
            if gor:
                if 'baslik' in o: s.yazi(c, o['baslik'], X+2*z, yy+10*z, 14, A, kal=True, gen=G)
                elif 'uyari' in o: s.kart(c, X, yy, G, h-8*z, o['r'], .10, o['r']); s.yazi(c, o['uyari'], X+18*z, yy+8*z, 13.5, BEYAZ, gen=G-36*z, satir=2)
                elif o.get('bilgi'): s.yazi(c, o['ad'], X+16*z, yy+6*z, 15, GRI, gen=G*.42); s.yazi(c, o['d'], X+G*.45, yy+6*z, 15, o.get('r') or BEYAZ, gen=G*.53); c.set_source_rgba(1, 1, 1, .06); c.rectangle(X, yy+h-3*z, G, 1); c.fill()
                else:
                    se = i == s.i and not s.nav; ho = s.ust == ('o', i); s.kart(c, X, yy, G, h-7*z, A if se or ho else (1, 1, 1), .15 if se else .10 if ho else .05, A if se else None); ik = o.get('alt') and h > 50*z; s.yazi(c, o['ad'], X+18*z, yy+(6 if ik else 9)*z, 16, o.get('r') or BEYAZ, kal=True, gen=G*.6)
                    if ik: s.yazi(c, o['alt'], X+18*z, yy+27*z, 11.5, GRI, gen=G*.66 if 'l' in o else G-70*z)
                    if se or i != s.i or True: s.alan.append((X, max(yy, top), G, min(h-7*z, alt-yy), ('o', i), lambda i=i: s.sec(i, True)))
                    m = yy+(h-7*z)/2
                    if 'l' in o and o['l'] == [True, False]:
                        v = s.a[o['k']]; tx = X+G-66*z; yuv(c, tx, m-12*z, 48*z, 24*z, 12*z); c.set_source_rgba(*(A if v else (.35, .4, .5)), 1 if v else .6); c.fill(); c.arc(tx+(36 if v else 12)*z, m, 9*z, 0, 7); c.set_source_rgb(1, 1, 1); c.fill(); s.yazi(c, o['y'](v), tx-12*z, m-11*z, 13, BEYAZ if v else GRI, ort=2)
                    elif 'l' in o:
                        for sx, d, ch in ((X+G-34*z, 1, 1), (X+G-222*z, -1, -1)): c.move_to(sx-4*z*ch, m-7*z); c.line_to(sx+4*z*ch, m); c.line_to(sx-4*z*ch, m+7*z); c.set_source_rgba(*A, 1); c.set_line_width(2.4*z); c.stroke(); s.alan.append((sx-20*z, m-18*z, 40*z, 36*z, ('o', i), lambda i=i, d=d: (s.sec(i), s.degis(d))))
                        s.yazi(c, o['y'](s.a[o['k']]), X+G-128*z, m-12*z, 15, BEYAZ, kal=True, ort=1, gen=150*z)
                    elif o.get('alt') and not ik: s.yazi(c, o['alt'], X+G-20*z, m-11*z, 15, A, ort=2)
                    else: c.move_to(X+G-28*z, m-6*z); c.line_to(X+G-21*z, m); c.line_to(X+G-28*z, m+6*z); c.set_source_rgba(*GRI, .9); c.set_line_width(2.2*z); c.stroke()
            yy += h
        c.restore(); s.tasma = max(0, yy+s.kay-alt+8*z); s.yk = Yk; s.gor = (top, alt)
        if s.tasma > 1: b = alt-top; o = b/(b+s.tasma); c.set_source_rgba(1, 1, 1, .22); yuv(c, W-14*z, top+(b*(1-o))*min(1, s.kay/s.tasma), 5*z, b*o, 2*z); c.fill()
        c.set_source_rgba(0, 0, 0, .4); c.rectangle(0, H-38*z, W, 38*z); c.fill(); f = json.dumps(s.a, sort_keys=True) != s.ilk or s.fark
        s.yazi(c, s.not_ or tr_('↑ ↓ Seç    ← → Değiştir    Enter Aç    F9 Varsayılan    F10 Kaydet ve çık    Esc Çık'), 20*z, H-29*z, 13, A if s.not_ else GRI, gen=W*.72); s.yazi(c, tr_('Kaydedilmemiş değişiklik var') if f else f'FATEM OS {SUR}', W-20*z, H-29*z, 13, S if f else GRI, ort=2)
        t = time.time()-s.t0
        if t < .7: c.set_source_rgba(.03, .04, .09, 1-t/.7); c.paint()
        if s.modal: s.alan = []; s.c_modal(c)
        return True
    def git(s, i): s.p = i % len(SAYFA); s.i = 0; s.kay = 0; s.nav = True; s.not_ = ''; s.yenile()
    def ilk_oge(s): l = s.ogeler(); s.i = next((j for j, o in enumerate(l) if s.secilir(o)), 0)
    def sec(s, i, ac=False):
        s.nav = False; s.i = i; s.not_ = ''; o = s.ogeler()[i]
        if ac: o['f']() if 'f' in o else s.degis(1)
        s.yenile()
    def degis(s, d):
        o = s.ogeler()[s.i]
        if 'l' in o: l = o['l']; v = s.a[o['k']]; s.a[o['k']] = l[(l.index(v)+d) % len(l)] if v in l else l[0]; s.yenile()
    def adim(s, d):
        l = s.ogeler(); j = s.i
        while 0 <= j+d < len(l):
            j += d
            if s.secilir(l[j]): s.i = j; break
        else: s.kay = max(0, min(s.tasma, s.kay+d*60*s.z)); return
        y, h = s.yk[s.i] if s.i < len(s.yk) else (0, 0); t, a = s.gor
        if y < t: s.kay = max(0, s.kay-(t-y)-(60*s.z if s.i else 0))
        if y+h > a: s.kay += y+h-a+8*s.z
    # ---------------------------------------------------------------- girdi
    def fare(s, _, e):
        u = next((q[4] for q in reversed(s.alan) if q[0] <= e.x <= q[0]+q[2] and q[1] <= e.y <= q[1]+q[3]), None)
        if u != s.ust: s.ust = u; s.yenile()
    def tik(s, _, e):
        if e.type != Gdk.EventType.BUTTON_PRESS: return
        if s.sahne and not s.modal: s.sahne_tik(); return
        q = next((q for q in reversed(s.alan) if q[0] <= e.x <= q[0]+q[2] and q[1] <= e.y <= q[1]+q[3]), None)
        if q: q[5]()
    def teker(s, _, e): s.kay = max(0, min(getattr(s, 'tasma', 0), s.kay+(-60 if e.direction == Gdk.ScrollDirection.UP else 60)*s.z)); s.yenile()
    def birak(s, _, e):
        if s.sahne and s.sahne['ad'] == 'klavye': s.sahne['bas'].discard(e.hardware_keycode); s.yenile()
    def tus(s, _, e):
        k = Gdk.keyval_name(e.keyval) or ''; k = {'KP_Enter': 'Return', 'KP_Up': 'Up', 'KP_Down': 'Down', 'KP_Left': 'Left', 'KP_Right': 'Right', 'ISO_Left_Tab': 'Tab'}.get(k, k)
        if s.modal: s.m_tus(k, e); s.yenile(); return True
        if s.sahne: s.sahne_tus(k, e); s.yenile(); return True
        if k == 'F10': s.cik(True)
        elif k == 'F9': s.varsay()
        elif k == 'Escape': s.cik(False) if s.nav else setattr(s, 'nav', True)
        elif k == 'Tab': s.git(s.p+(-1 if e.state & Gdk.ModifierType.SHIFT_MASK else 1))
        elif s.nav:
            if k in ('Up', 'Down'): s.git(s.p+(1 if k == 'Down' else -1))
            elif k in ('Right', 'Return'): s.nav = False; s.ilk_oge()
        else:
            o = s.ogeler()[s.i]
            if k in ('Up', 'Down'): s.adim(1 if k == 'Down' else -1)
            elif k == 'Left' and 'l' not in o: s.nav = True
            elif k in ('Left', 'Right'): s.degis(1 if k == 'Right' else -1)
            elif k in ('Return', 'space') and s.secilir(o): s.sec(s.i, True)
        s.yenile(); return True
    # ---------------------------------------------------------------- pencereler
    def mesaj(s, m, r=A, f=None): s.modal = dict(m=m, d=[(tr_('Tamam'), f or (lambda: None))], i=0, r=r); s.yenile()
    def sor(s, m, f, r=S, evet=None): s.modal = dict(m=m, d=[(evet or tr_('Evet'), f), (tr_('Hayır'), lambda: None)], i=1, r=r); s.yenile()
    def yaz(s, m, f, gizli=False): s.modal = dict(m=m, t='', g=gizli, d=[(tr_('Tamam'), lambda: f(s.sonyazi)), (tr_('Vazgeç'), lambda: None)], i=0, r=A); s.yenile()
    def liste(s, m, l, f): s.modal = dict(m=m, l=l, i=0, f=f, d=[], r=A); s.yenile()
    def kapa(s, f): m = s.modal; s.sonyazi = m.get('t', ''); s.modal = None; f(); s.yenile()
    def m_tus(s, k, e):
        m = s.modal
        if m.get('is'):
            if k == 'Escape' and m.get('dur') is not None: m['dur'][0] = True
            return
        if 'l' in m:
            if k in ('Up', 'Down'): m['i'] = (m['i']+(1 if k == 'Down' else -1)) % len(m['l'])
            elif k == 'Return': i = m['i']; s.kapa(lambda: m['f'](i))
            elif k == 'Escape': s.modal = None
            return
        if k == 'Escape': s.modal = None; m.get('kapaninca') and m['kapaninca']()
        elif k == 'Return': s.kapa(m['d'][m['i']][1])
        elif k in ('Tab',) or k in ('Left', 'Right') and 't' not in m: m['i'] = (m['i']+1) % len(m['d'])
        elif 't' in m:
            if k == 'BackSpace': m['t'] = m['t'][:-1]
            else:
                q = Gdk.keyval_to_unicode(e.keyval)
                if q >= 32 and len(m['t']) < 40 and not e.state & Gdk.ModifierType.CONTROL_MASK: m['t'] += chr(q)
    def c_modal(s, c):
        m = s.modal; z = s.z; c.set_source_rgba(.01, .015, .04, .74); c.paint(); w = min(s.W-40, 620*z); n = m.get('l'); g = max(0, min(m['i']-6, len(n)-8)) if n else 0; h = (150+42*min(8, len(n)))*z if n else (262 if 't' in m or m.get('is') else 228)*z; x, y = (s.W-w)/2, (s.H-h)/2; kes(c, x, y, w, h, 16*z); c.set_source_rgb(.06, .075, .14); c.fill_preserve(); c.set_source_rgba(*m['r'], 1); c.set_line_width(2); c.stroke(); s.yazi(c, m['m'], x+w/2, y+30*z, 16.5, ort=1, gen=w-60*z, satir=5)
        if n:
            for j, t in list(enumerate(n))[g:g+8]:
                yy = y+(92+42*(j-g))*z; se = j == m['i']; kes(c, x+24*z, yy, w-48*z, 37*z, 8*z); c.set_source_rgba(*(A if se else (1, 1, 1)), .22 if se else .05); c.fill(); s.yazi(c, t, x+42*z, yy+7*z, 14.5, gen=w-84*z); s.alan.append((x+24*z, yy, w-48*z, 37*z, ('m', j), lambda j=j: s.kapa(lambda: m['f'](j))))
            s.yazi(c, tr_('Vazgeç') + '  (Esc)', x+w/2, y+h-38*z, 13, GRI, ort=1); s.alan.append((x+w/2-80*z, y+h-46*z, 160*z, 36*z, ('m', 'v'), lambda: (setattr(s, 'modal', None), s.yenile()))); return
        if m.get('is'):
            o = m['o']; yy = y+h-108*z; yuv(c, x+40*z, yy, w-80*z, 14*z, 7*z); c.set_source_rgba(1, 1, 1, .1); c.fill(); q = (w-80*z)
            if o is None: e = (time.time()*.7) % 1; c.save(); yuv(c, x+40*z, yy, q, 14*z, 7*z); c.clip(); c.rectangle(x+40*z+q*(e*1.3-.3), yy, q*.3, 14*z)
            else: c.save(); yuv(c, x+40*z, yy, max(14*z, q*min(1, o)), 14*z, 7*z)
            g_ = cairo.LinearGradient(x+40*z, 0, x+40*z+q, 0); g_.add_color_stop_rgb(0, *A); g_.add_color_stop_rgb(1, *P); c.set_source(g_); c.fill(); c.restore(); s.yazi(c, m.get('alt', ''), x+w/2, yy+24*z, 13, GRI, ort=1, gen=w-80*z)
            if m.get('dur') is not None: s.yazi(c, tr_('Durdur') + '  (Esc)', x+w/2, y+h-36*z, 13, A, ort=1); s.alan.append((x+w/2-80*z, y+h-46*z, 160*z, 36*z, ('m', 'd'), lambda: m['dur'].__setitem__(0, True)))
            return
        if 't' in m: yuv(c, x+50*z, y+h-136*z, w-100*z, 42*z, 5*z); c.set_source_rgba(1, 1, 1, .09); c.fill_preserve(); c.set_source_rgba(*A, .8); c.set_line_width(1.4); c.stroke(); s.yazi(c, ('•'*len(m['t']) if m['g'] else m['t'])+'|', x+66*z, y+h-128*z, 17)
        bw = 170*z; bx = x+(w-bw*len(m['d'])-16*z*(len(m['d'])-1))/2
        for j, (t, f) in enumerate(m['d']): se = j == m['i']; kes(c, bx, y+h-70*z, bw, 42*z, 9*z); c.set_source_rgba(*(m['r'] if se else (1, 1, 1)), .9 if se else .09); c.fill(); s.yazi(c, t, bx+bw/2, y+h-61*z, 15, (.02, .04, .08) if se else BEYAZ, kal=True, ort=1, gen=bw-10*z); s.alan.append((bx, y+h-70*z, bw, 42*z, ('m', j), lambda f=f: s.kapa(f))); bx += bw+16*z
    # ---------------------------------------------------------------- işler
    def is_yap(s, m, komut, bitince=None, ortam=None):
        s.modal = dict(m=m, **{'is': True}, o=None, alt='', i=0, r=A); q = s.modal
        def f():
            hata = ''; son = ''
            try:
                p = subprocess.Popen(komut, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, errors='replace', env={**os.environ, 'FATEM_DIL': tr_.__globals__.get('KOD', 'tr')})
                for x in p.stdout:
                    x = x.strip()
                    if r := re.match(r'YUZDE (\d+) (.*)', x): q['o'] = int(r[1])/100; q['alt'] = son = tr_(r[2])
                    elif r := re.search(r'\s(\d{1,3})%\s', ' '+x+' '): q['o'] = int(r[1])/100
                    elif x.startswith('HATA '): hata = tr_(x[5:])
                k = p.wait()
                if k and not hata: hata = tr_('İşlem tamamlanamadı.')
            except OSError as e: hata = str(e)
            ANA(g, hata, son)
        def g(h, son): s.mesaj(h or son or tr_('Tamamlandı.'), K if h else Y, None if h else bitince)
        threading.Thread(target=f, daemon=True).start(); s.yenile()
    def olc_is(s, m, f, son):         # durdurulabilen test
        dur = [False]; s.modal = q = dict(m=m, **{'is': True}, o=0, alt='', i=0, r=A, dur=dur)
        def ilerle(o): q['o'] = o
        def g():
            try: r = f(ilerle, lambda: dur[0])
            except Exception as e: r = e
            ANA(lambda: (s.mesaj(tr_('Test durduruldu.')) if dur[0] else s.mesaj(tr_('İşlem tamamlanamadı.')+f' ({r})', K) if isinstance(r, Exception) else son(r)) and False)
        threading.Thread(target=g, daemon=True).start(); s.yenile()
    def t_ram(s): s.olc_is(tr_('Bellek sınanıyor'), dn.ayri, lambda r: s.mesaj(tr_('{} MB bellek sınandı, hata bulunmadı.').format(r[0]) + '\n' + tr_('Bu hızlı bir testtir; kullanımdaki bellek sınanamaz.'), Y) if not r[1] else s.mesaj(tr_('Bellekte {} hata bulundu! RAM gevşemiş veya bozuk olabilir, tamirciye göster.').format(r[1]), K))
    def t_disk(s):
        def f(i):
            d = s.dl[i]
            def son(r):
                h, b, y = r
                if b < 0: s.mesaj(tr_('Disk açılamadı.'), K)
                elif b: s.mesaj(tr_('{} yer okunamadı! Disk bozuluyor olabilir, dosyalarını hemen yedekle.').format(b), K)
                else: s.mesaj(tr_('Okuma hatası yok.') + '\n' + tr_('Hız: {} MB/sn').format(h) + (('\n' + tr_('Bazı yerler yavaş okundu ({} ms). Disk yaşlanıyor olabilir.').format(y)) if y > 800 else ''), S if y > 800 else Y)
            s.olc_is(tr_('Disk okunuyor') + f"\n{d['model']}", lambda il, du: dn.disk_testi(d['ad'], il, du), son)
        if not s.dl: s.mesaj(tr_('Disk bulunamadı.'), S)
        elif len(s.dl) == 1: f(0)
        else: s.liste(tr_('Hangi disk?'), [f"{d['model']}   {d['boy']/1e9:.0f} GB" for d in s.dl], f)
    def cal(s, dosyalar):
        kl = [x for x in range(8) if os.path.exists(f'/proc/asound/card{x}')]; kl = [x for x in kl if glob.glob(f'/proc/asound/card{x}/pcm*p')]
        def bekle(p, sn):
            t = time.time()
            while any(q.poll() is None for q in p) and time.time()-t < sn: time.sleep(.05)
            [q.kill() for q in p if q.poll() is None]; time.sleep(.05); return any(q.poll() == 0 for q in p)
        bekle([subprocess.Popen(['amixer', '-q', '-c', str(x), 'sset', m, '70%', 'unmute'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for x in kl for m in ('Master', 'Speaker', 'Headphone', 'PCM', 'Front')], 3)
        ok = False
        for d in dosyalar:
            p = [subprocess.Popen(['aplay', '-q', '-D', f'plughw:{x},{re.search(r"pcm(\d+)p", g)[1]}', d], stderr=subprocess.DEVNULL) for x in kl for g in glob.glob(f'/proc/asound/card{x}/pcm*p')[:3]]; ok = bekle(p, 6) or ok
        return ok
    def t_ses(s):
        def wav(ad, sol, sag):
            f = f'/run/fatem/{ad}.wav'; w = wave.open(f, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(b''.join(struct.pack('<hh', *(int(9000*q*math.sin(2*math.pi*(523 if sol else 784)*i/48000)*min(1, i/800, (57600-i)/800)) for q in (sol, sag))) for i in range(57600))); w.close(); return f
        s.modal = dict(m=tr_('Önce SOL, sonra SAĞ hoparlör çalıyor...'), **{'is': True}, o=None, alt='', i=0, r=A)
        def f():
            try: ok = s.cal([wav('sol', 1, 0), wav('sag', 0, 1)])
            except Exception: ok = False
            ANA(lambda: (s.mesaj(tr_('İki sesi de duyduysan hoparlörler sağlam.') if ok else tr_('Ses kartı bulunamadı ya da çalamadı.'), Y if ok else S)) and False)
        threading.Thread(target=f, daemon=True).start()
    def dinle(s): threading.Thread(target=lambda: s.cal([bios.ses_dosya(s.a)]), daemon=True).start()
    def zaman(s, f, bas):
        def g(t):
            n = datetime.datetime.now()+datetime.timedelta(seconds=s.fark)
            try: v = datetime.datetime.strptime(t.strip(), f)
            except ValueError: s.mesaj(tr_('Geçersiz değer'), K); return
            y = n.replace(hour=v.hour, minute=v.minute, second=0) if '%H' in f else n.replace(year=v.year, month=v.month, day=v.day); s.fark = (y-datetime.datetime.now()).total_seconds()
        s.yaz(bas, g)
    def iki(s, m, f, en):
        def b(p):
            if len(p) < en: s.mesaj(tr_('Parola en az {} karakter olmalı.').format(en), K); return
            s.yaz(tr_('Parolayı tekrar yaz'), lambda q: f(p) if q == p else s.mesaj(tr_('Parolalar aynı değil'), K), True)
        s.yaz(m, b, True)
    def ac_parola(s): s.iki(tr_('Yeni açılış parolası'), lambda p: (s.a.update(parola=bios.karma(p)), s.mesaj(tr_('Parola belirlendi. Kaydetmek için F10.'), Y)), 4)
    def parola(s):
        def f(p):
            r = subprocess.run(['chpasswd'], input=f'fatem:{p}', text=True, capture_output=True); s.mesaj(tr_('Yeni parola hazır. Kilit ekranında bunu kullan.') if not r.returncode else tr_('Parola değiştirilemedi.'), K if r.returncode else Y)
        s.iki(tr_('FATEM hesabı için yeni parola'), f, 4)
    def nokta(s):
        try: l = json.loads(subprocess.run([YETKI, 'nokta-liste'], capture_output=True, text=True).stdout or '[]')
        except ValueError: l = []
        if not l: s.mesaj(tr_('Kayıtlı geri yükleme noktası yok.'), S); return
        ad = lambda n: f"{n['id'][6:8]}.{n['id'][4:6]}.{n['id'][:4]} {n['id'][9:11]}:{n['id'][11:13]}   {n.get('ad', '')}"
        s.liste(tr_('Hangi güne dönülsün?'), [ad(n) for n in l], lambda i: s.sor(ad(l[i]) + '\n\n' + tr_('Bu noktadan sonra kurduğun programlar kaldırılır. Belgelerin kalır. Devam edilsin mi?'), lambda: s.is_yap(tr_('Geri yükleniyor, bilgisayarı kapatma'), [YETKI, 'nokta-don', l[i]['id']])))
    def masaustu(s):
        def f():
            y = EV + '/.config/eski-ayarlar-' + time.strftime('%Y%m%d-%H%M%S'); n = 0
            for k in ('fatem', 'xfce4'):
                if os.path.isdir(f'{EV}/.config/{k}'): os.makedirs(y, exist_ok=True); shutil.move(f'{EV}/.config/{k}', y); n += 1
            if n: shutil.chown(y, 'fatem', 'fatem')
            s.mesaj(tr_('Masaüstü ayarları sıfırlandı. Eskileri yedeklendi.'), Y)
        s.sor(tr_('Tema, duvar kâğıdı ve pencere ayarların ilk hâline dönsün mü? Dosyaların kalır.'), f)
    def usb(s):
        kok = os.path.realpath(dn.sh('findmnt', '-no', 'SOURCE', '/').strip() or '/yok'); canli = dn.sh('findmnt', '-no', 'SOURCE', '/run/live/medium').strip(); l = []
        try: B = json.loads(dn.sh('lsblk', '-Jbo', 'NAME,SIZE,MODEL,TYPE,FSTYPE,LABEL,RM,TRAN'))['blockdevices']
        except (ValueError, KeyError): B = []
        for d in B:
            if not (d.get('rm') or d.get('tran') == 'usb'): continue
            for p in d.get('children') or [d]:
                y = '/dev/' + p['name']
                if p.get('fstype') in ('vfat', 'exfat', 'ntfs', 'ext4', 'ext3', 'btrfs') and y not in (kok, canli) and not canli.startswith('/dev/' + d['name']): l.append((y, p['fstype'], f"{(d.get('model') or 'USB').strip()}   {p.get('label') or p['name']}   {int(p['size'])/1e9:.0f} GB"))
        if not l: s.mesaj(tr_('USB bellek bulunamadı. Belleği tak, birkaç saniye bekle ve yeniden dene.'), S); return
        def f(i):
            y, t, ad = l[i]; h = '/run/fatem/usb'; os.makedirs(h, exist_ok=True)
            def g():
                k = '''set -e; mount -t "$2" "$1" "$3" 2>/dev/null || mount "$1" "$3"; trap 'sync; umount "$3"' EXIT; cd /home/fatem
G=$(du -sbx --exclude=./.cache --exclude='./.*' . | cut -f1); B=$(df -B1 --output=avail "$3" | tail -1); [ "$B" -gt $((G + G/50 + 10000000)) ] || { echo "HATA USB bellekte yeterli yer yok"; exit 1; }
D="$3/FATEM-Kurtarma-$(date +%Y%m%d-%H%M%S)"; mkdir "$D"; rsync -rt --no-links --modify-window=2 --info=progress2 --exclude='/.*' ./ "$D/" | tr '\\r' '\\n'; [ "${PIPESTATUS[0]}" = 0 ] || { echo "HATA Bazı dosyalar kopyalanamadı"; exit 1; }
echo "YUZDE 100 Dosyalar USB belleğe kopyalandı"'''
                s.is_yap(tr_('Dosyalar kopyalanıyor, belleği çıkarma'), ['bash', '-c', k, 'kurtar', y, {'ntfs': 'ntfs3'}.get(t, t), h])
            s.sor(ad + '\n\n' + tr_('Dosyaların bu belleğe kopyalansın mı? Bellekteki dosyalar silinmez.'), g, A)
        s.liste(tr_('Hangi bellek?'), [x[2] for x in l], f)
    def varsay(s):
        def f(): p = s.a['parola']; s.a = {**bios.V, 'parola': p}
        s.sor(tr_('Bütün ayarlar varsayılana dönsün mü?'), f)
    def guc(s, k): s.sor(tr_('Yeniden başlatılsın mı?') if k == 'reboot' else tr_('Bilgisayar kapatılsın mı?'), lambda: subprocess.Popen(['systemctl', k]))
    def cik(s, kay):
        f = json.dumps(s.a, sort_keys=True) != s.ilk or s.fark
        def g():
            if kay: bios.kaydet(s.a); s.fark and bios.saat_yaz(s.fark)
            open('/run/fatem/ayar-bitti', 'w').close(); Gtk.main_quit()
        if not f: g()
        else: s.sor(tr_('Değişiklikler kaydedilip çıkılsın mı?') if kay else tr_('Değişiklikler kaydedilmeden çıkılsın mı?'), g, A if kay else S)
    # ---------------------------------------------------------------- tam ekran testler
    def sahneye(s, ad): s.sahne = dict(ad=ad, n=0, bas=set(), gor=set(), esc=0); s.yenile()
    def sahne_tik(s):
        if s.sahne['ad'] == 'ekran': s.sahne['n'] += 1; s.sahne = s.sahne if s.sahne['n'] < 8 else None
        else: s.sahne = None
        s.yenile()
    def sahne_tus(s, k, e):
        if s.sahne['ad'] == 'ekran':
            if k == 'Escape': s.sahne = None
            else: s.sahne_tik()
            return
        s.sahne['bas'].add(e.hardware_keycode); s.sahne['gor'].add(e.hardware_keycode); s.sahne['esc'] = s.sahne['esc']+1 if k == 'Escape' else 0
        if s.sahne['esc'] >= 3: s.sahne = None
    def c_ekran(s, c):
        n = s.sahne['n']; R = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 1), (0, 0, 0)]
        if n == 0: c.set_source_rgb(.04, .05, .1); c.paint(); s.yazi(c, tr_('Ekran testi'), s.W/2, s.H*.36, 30, kal=True, ort=1); s.yazi(c, tr_('Renkler sırayla gelecek. Farklı renkte kalan nokta, leke ya da çizgi var mı bak.\nİlerlemek için tıkla veya Enter\'a bas, çıkmak için Esc.'), s.W/2, s.H*.48, 16, GRI, ort=1, gen=s.W*.7, satir=4)
        elif n <= 5: c.set_source_rgb(*R[n-1]); c.paint()
        elif n == 6:
            for i in range(32): c.set_source_rgb(i/31, i/31, i/31); c.rectangle(s.W*i/32, 0, s.W/32+1, s.H/2); c.fill()
            for i, r in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))): g = cairo.LinearGradient(0, 0, s.W, 0); g.add_color_stop_rgb(0, 0, 0, 0); g.add_color_stop_rgb(1, *r); c.set_source(g); c.rectangle(0, s.H/2+s.H/6*i, s.W, s.H/6+1); c.fill()
        else:
            c.set_source_rgb(0, 0, 0); c.paint(); c.set_source_rgb(1, 1, 1); c.set_line_width(1)
            for x in range(0, s.W, 40): c.move_to(x+.5, 0); c.line_to(x+.5, s.H)
            for y in range(0, s.H, 40): c.move_to(0, y+.5); c.line_to(s.W, y+.5)
            c.stroke()
    TUS = [[(9, 1), (0, 1), (67, 1), (68, 1), (69, 1), (70, 1), (0, .5), (71, 1), (72, 1), (73, 1), (74, 1), (0, .5), (75, 1), (76, 1), (95, 1), (96, 1)], [(49, 1), *((k, 1) for k in range(10, 22)), (22, 2)], [(23, 1.5), *((k, 1) for k in range(24, 36)), (51, 1.5)], [(66, 1.75), *((k, 1) for k in range(38, 49)), (36, 2.25)], [(50, 1.25), (94, 1), *((k, 1) for k in range(52, 62)), (62, 2.75)], [(37, 1.25), (133, 1.25), (64, 1.25), (65, 6.25), (108, 1.25), (134, 1.25), (135, 1.25), (105, 1.25)]]
    TUS2 = [[(107, 1), (78, 1), (127, 1)], [(118, 1), (110, 1), (112, 1)], [(119, 1), (115, 1), (117, 1)], [], [(0, 1), (111, 1)], [(113, 1), (116, 1), (114, 1)]]
    AD = {9: 'Esc', 22: '⌫', 23: 'Tab', 36: 'Enter', 66: 'Caps', 50: 'Shift', 62: 'Shift', 37: 'Ctrl', 105: 'Ctrl', 64: 'Alt', 108: 'AltGr', 133: 'Win', 134: 'Win', 135: '☰', 65: '', 107: 'PrtSc', 78: 'ScrLk', 127: 'Pause', 118: 'Ins', 110: 'Home', 112: 'PgUp', 119: 'Del', 115: 'End', 117: 'PgDn', 111: '↑', 113: '←', 116: '↓', 114: '→', **{66+i: f'F{i}' for i in range(1, 11)}, 95: 'F11', 96: 'F12'}
    def c_klavye(s, c):
        c.set_source_surface(s.arka, 0, 0); c.paint(); z = s.z; km = Gdk.Keymap.get_default(); q = min(56*z, s.W*.93/19); Xb = (s.W-q*18.7)/2; y = s.H*.30; s.yazi(c, tr_('Klavye testi'), s.W/2, s.H*.09, 28, kal=True, ort=1); s.yazi(c, tr_('Bütün tuşlara bas. Basılan tuş yanar, denenenler yeşil kalır. Çıkmak için üç kez Esc\'e bas ya da tıkla.'), s.W/2, s.H*.17, 15, GRI, ort=1, gen=s.W*.8, satir=3)
        for r, (a, b) in enumerate(zip(s.TUS, s.TUS2)):
            for x, l in ((Xb, a), (Xb+q*15.7, b)):
                for k, w in l:
                    if k:
                        bas = k in s.sahne['bas']; g = k in s.sahne['gor']; yuv(c, x+2, y+2, q*w-4, q-4, 5*z); c.set_source_rgba(*(A if bas else Y if g else (1, 1, 1)), 1 if bas else .38 if g else .08); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .2); c.set_line_width(1); c.stroke(); m = s.AD.get(k)
                        if m is None: v = km.translate_keyboard_state(k, 0, 0); u = Gdk.keyval_to_unicode(v[1]) if v[0] else 0; m = ('İ' if u == 105 and tr_.__globals__.get('KOD') in ('tr', 'az') else chr(u).upper()) if u > 32 else ''
                        s.yazi(c, m, x+q*w/2, y+q*.24, 13, (.02, .05, .1) if bas else BEYAZ, ort=1)
                    x += q*w
            y += q*(1.25 if r == 0 else 1)
def main():
    subprocess.run(['setxkbmap', *(bios.KL.get(bios.oku()['klavye'], ('tr', ''))[0] or 'tr',)]); subprocess.run(['xset', 's', 'off', '-dpms']); subprocess.run(['xsetroot', '-cursor_name', 'left_ptr'])
    u = UI(); u.show_all(); u.present(); open('/run/fatem/ayar-acildi', 'w').close(); Gtk.main()
if __name__ == '__main__': main()
