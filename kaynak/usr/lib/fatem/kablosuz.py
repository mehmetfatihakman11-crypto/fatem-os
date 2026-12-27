# FATEM OS Wi-Fi listesi. NetworkManager üzerinden çalışır; pencere, sihirbaz ve Denetim Masası aynı parçayı kullanır.
import gi, os
gi.require_version('Gtk', '3.0'); gi.require_version('NM', '1.0')
from gi.repository import Gtk, GLib, NM
from dil import tr_
W = getattr(NM, '80211ApSecurityFlags'); F = getattr(NM, '80211ApFlags')
def guvenlik(ap):
    r = ap.get_wpa_flags() | ap.get_rsn_flags()
    if r & W.KEY_MGMT_PSK: return 'wpa-psk'
    if r & W.KEY_MGMT_SAE: return 'sae'
    if r & W.KEY_MGMT_802_1X or ap.get_flags() & F.PRIVACY: return 'desteklenmiyor'
    return ''
class Liste(Gtk.Box):
    def __init__(s, bitti=None):
        super().__init__(orientation=1, spacing=8); s.bitti = bitti; s.dev = None; s.imza = None; s.mesgul = False; s.sayac = 0; s.zaman = 0
        h = Gtk.Box(spacing=8); l = Gtk.Label(xalign=0); l.set_markup('<b>Wi-Fi</b>'); s.an = Gtk.Switch(valign=3); h.pack_start(l, True, True, 0); h.pack_end(s.an, False, False, 0); s.pack_start(h, False, False, 0)
        sw = Gtk.ScrolledWindow(); sw.set_shadow_type(1); sw.set_policy(2, 1); s.l = Gtk.ListBox(); sw.add(s.l); s.pack_start(sw, True, True, 0); s.l.connect('row-selected', lambda *a: s.alt())
        s.pk = Gtk.Box(spacing=6); s.par = Gtk.Entry(visibility=False, hexpand=True, placeholder_text=tr_('Wi-Fi parolası'), max_length=63); s.gos = Gtk.CheckButton(label=tr_('Göster')); s.gos.connect('toggled', lambda b: s.par.set_visibility(b.get_active()))
        s.pk.pack_start(s.par, True, True, 0); s.pk.pack_start(s.gos, False, False, 0); s.pack_start(s.pk, False, False, 0); s.par.connect('activate', lambda _: s.bas())
        s.dur = Gtk.Label(xalign=0, wrap=True, max_width_chars=44); s.pack_start(s.dur, False, False, 0); q = Gtk.Box(spacing=8); s.unut_b = Gtk.Button(label=tr_('Ağı unut')); s.unut_b.connect('clicked', lambda _: s.unut()); s.b = Gtk.Button(label=tr_('Bağlan')); s.b.connect('clicked', lambda _: s.bas())
        q.pack_start(s.unut_b, False, False, 0); q.pack_end(s.b, False, False, 0); s.pack_start(q, False, False, 0); s.show_all(); [x.set_no_show_all(True) for x in (s.pk, s.unut_b, s.b)]; s.alt()
        try: s.c = NM.Client.new(None)
        except GLib.Error: s.c = None
        if not s.c or not s.c.get_nm_running(): s.c = None; s.dur.set_text(tr_('Wi-Fi hizmeti çalışmıyor.')); s.an.set_sensitive(False); return
        s.an.set_active(s.c.wireless_get_enabled()); s.an.connect('notify::active', lambda *_: s.c.wireless_get_enabled() != s.an.get_active() and s.c.wireless_set_enabled(s.an.get_active()))
        s.yenile(); t = GLib.timeout_add(1500, s.yenile); s.connect('destroy', lambda *_: GLib.source_remove(t))
    def kayit(s, ssid): return [k for k in s.c.get_connections() if k.get_setting_wireless() and k.get_setting_wireless().get_ssid() and k.get_setting_wireless().get_ssid().get_data() == ssid]
    def etkin(s):
        a = s.dev and s.dev.get_active_connection()
        if not a or a.get_state() != NM.ActiveConnectionState.ACTIVATED: return None
        p = s.dev.get_active_access_point(); return p.get_ssid().get_data() if p and p.get_ssid() else None
    def yenile(s):
        s.dev = next((d for d in s.c.get_devices() if isinstance(d, NM.DeviceWifi)), None); ac = s.c.wireless_get_enabled(); s.sayac += 1
        if s.an.get_active() != ac: s.an.set_active(ac)
        en = {}
        if s.dev and ac:
            if s.sayac % 8 == 1: s.dev.request_scan_async(None, lambda d, r: None)
            for p in s.dev.get_access_points():
                if p.get_ssid() and p.get_ssid().get_data().strip(b'\0') and (k := p.get_ssid().get_data()) and (k not in en or p.get_strength() > en[k].get_strength()): en[k] = p
        e = s.etkin(); y = sorted(en.items(), key=lambda x: (x[0] != e, -(x[1].get_strength()//20), x[0])); im = [(k, p.get_strength()//20, guvenlik(p), k == e, bool(s.kayit(k))) for k, p in y]
        if im != s.imza:
            sec = s.secili(); s.imza = im; s.kur = True
            for r in s.l.get_children(): r.destroy()
            for (k, p), (_, g, gv, et, ka) in zip(y, im):
                r = Gtk.ListBoxRow(); r.ssid = k; r.ap = p; r.gv = gv; r.et = et; r.ka = ka; h = Gtk.Box(spacing=9, border_width=6); i = Gtk.Image.new_from_icon_name('network-wireless-connected-%02d' % min(100, (g+1)*25 if g < 4 else 100), 1); i.set_pixel_size(20); h.pack_start(i, False, False, 0)
                h.pack_start(Gtk.Label(label=NM.utils_ssid_to_utf8(k), xalign=0, ellipsize=3, max_width_chars=26), True, True, 0); m = tr_('Bağlı') if et else tr_('Kayıtlı') if ka else tr_('Şifresiz') if not gv else ''
                if m: t = Gtk.Label(label=m); t.set_opacity(.65); h.pack_end(t, False, False, 0)
                r.add(h); s.l.add(r); r.show_all()
                if k == sec: s.l.select_row(r)
            s.kur = False; s.alt()
        if not s.mesgul:
            m = tr_('Wi-Fi kartı bulunamadı.') if not s.dev else tr_('Wi-Fi laptopun tuşuyla kapatılmış.') if not s.c.wireless_hardware_get_enabled() else tr_('Wi-Fi kapalı.') if not ac else tr_('Ağlar aranıyor...') if not en else None
            if m: s.dur.set_text(m); s.ara = True
            elif getattr(s, 'ara', False): s.dur.set_text(''); s.ara = False
        return True
    def secili(s): r = s.l.get_selected_row(); return r.ssid if r else None
    def alt(s):
        if getattr(s, 'kur', False): return
        r = s.l.get_selected_row(); k = r.ssid if r else None
        if k != getattr(s, 'once', None): s.par.set_text(''); s.once = k; s.yeni = False; not s.mesgul and s.dur.set_text(tr_('Bu ağ türü henüz desteklenmiyor.') if r and r.gv == 'desteklenmiyor' else '')
        s.pk.set_visible(bool(r and r.gv in ('wpa-psk', 'sae') and not r.et and (not r.ka or getattr(s, 'yeni', False)))); [x.show() for x in s.pk.get_children()]
        s.b.set_visible(bool(r)); s.unut_b.set_visible(bool(r and r.ka)); s.b.set_sensitive(bool(r) and not s.mesgul and r.gv != 'desteklenmiyor'); s.b.set_label(tr_('Bağlantıyı kes') if r and r.et else tr_('Bağlan'))
    def unut(s):
        for k in s.kayit(s.secili() or b''): k.delete_async(None, lambda c, r: None)
    def bas(s):
        r = s.l.get_selected_row()
        if not r or s.mesgul or r.gv == 'desteklenmiyor': return
        if r.et: s.dev.disconnect_async(None, lambda d, x: None); return
        p = s.par.get_text(); k = s.kayit(r.ssid)
        if r.gv and (not k or s.yeni) and not 8 <= len(p.encode()) <= 63: s.dur.set_text(tr_('Wi-Fi parolası en az 8 karakter olmalı.')); return
        s.mesgul = True; s.ssid = r.ssid; s.dur.set_text(tr_('Bağlanılıyor...')); s.alt(); s.yeni_bag = None
        if k and not s.yeni: s.c.activate_connection_async(k[0], s.dev, r.ap.get_path(), None, lambda c, x: s.basladi(c.activate_connection_finish, x)); return
        for q in k: q.delete_async(None, lambda c, x: None)
        b = NM.SimpleConnection.new(); a = NM.SettingWireless.new(); a.set_property('ssid', GLib.Bytes.new(r.ssid)); b.add_setting(a); c = NM.SettingConnection.new(); c.set_property('id', NM.utils_ssid_to_utf8(r.ssid)); c.set_property('type', '802-11-wireless'); c.set_property('uuid', NM.utils_uuid_generate()); b.add_setting(c)
        if r.gv: g = NM.SettingWirelessSecurity.new(); g.set_property('key-mgmt', r.gv); g.set_property('psk', p); b.add_setting(g)
        s.yeni_bag = True; s.c.add_and_activate_connection_async(b, s.dev, r.ap.get_path(), None, lambda c, x: s.basladi(c.add_and_activate_connection_finish, x))
    def basladi(s, f, x):
        try: a = f(x)
        except GLib.Error as e: print('wifi:', e.message, flush=True); s.son(False); return
        s.zaman = GLib.timeout_add_seconds(45, lambda: s.son(False) and False); s.izle = a; a.connect('state-changed', lambda a, d, n: s.durum(d)); s.durum(a.get_state())
    def durum(s, d):
        if s.mesgul and d == NM.ActiveConnectionState.ACTIVATED: s.son(True)
        elif s.mesgul and d == NM.ActiveConnectionState.DEACTIVATED: s.son(False)
    def son(s, ok):
        if not s.mesgul: return
        s.mesgul = False
        if s.zaman: GLib.source_remove(s.zaman) if GLib.MainContext.default().find_source_by_id(s.zaman) else None; s.zaman = 0
        if ok: s.par.set_text(''); s.dur.set_text(tr_('Bağlandı.')); s.yeni = False
        else:
            s.dur.set_text(tr_('Bağlanılamadı. Parolayı denetleyip yeniden dene.'))
            if s.yeni_bag: [k.delete_async(None, lambda c, r: None) for k in s.kayit(s.ssid)]
            s.yeni = True
        s.imza = None; s.yenile(); s.alt()
        if not ok: s.par.grab_focus()
        if s.bitti: s.bitti(ok)
