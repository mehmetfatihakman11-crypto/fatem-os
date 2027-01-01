# 2.0 teması: FATEM 2 (koyu ve açık): pencere çerçeveleri, uygulama renkleri, duvar kâğıtları, simgeler ve Gaming Mode sesi
import cairocffi as cairo, math, os, random, wave, shutil
import numpy as np
from PIL import Image, ImageFilter
O='/home/claude/fatem/ov12'
def yuv(c,x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
H=lambda s,a=1:(*(int(s[i:i+2],16)/255 for i in (1,3,5)),a)
# ---------- pencere çerçevesi
def cerceve(ad,bas,pas,yazi,pyazi,cizgi,vurgu,r,ht=32,b=4,kapat='#d9304c',cubuk=None,tus=44):
    D=f'{O}/usr/share/themes/{ad}/xfwm4/'; os.makedirs(D,exist_ok=True)
    def yaz(n,w,h,f):
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); c=cairo.Context(s); f(c); s.write_to_png(D+n+'.png')
    for d,z,cz in (('active',bas,cizgi),('inactive',pas,cizgi)):
        for i in range(1,6):
            def t(c,z=z,d=d):
                c.set_source_rgba(*H(z)); c.paint(); c.set_source_rgba(*H(cz)); c.rectangle(0,0,16,1); c.fill()
                if cubuk and d=='active': c.set_source_rgba(*H(cubuk)); c.rectangle(0,0,16,2); c.fill()
            yaz(f'title-{i}-{d}',8,ht,t)
        def kose(c,sol,z=z,d=d):
            w=b+r; 
            if not sol: c.translate(w,0); c.scale(-1,1)
            c.move_to(w,0); c.line_to(r,0); c.arc_negative(r,r,r,1.5*math.pi,math.pi) if r else c.line_to(0,0); c.line_to(0,ht); c.line_to(w,ht); c.close_path(); c.set_source_rgba(*H(z)); c.fill()
            c.move_to(w,.5); c.line_to(r+.5,.5); c.arc_negative(r+.5,r+.5,r,1.5*math.pi,math.pi) if r else c.line_to(.5,.5); c.line_to(.5,ht); c.set_source_rgba(*H(cz)); c.set_line_width(1); c.stroke()
            if cubuk and d=='active': c.set_source_rgba(*H(cubuk)); c.rectangle(r,0,w-r,2); c.fill()
        yaz(f'top-left-{d}',b+r,ht,lambda c:kose(c,True)); yaz(f'top-right-{d}',b+r,ht,lambda c:kose(c,False))
        def yan(c,x,z=z): c.set_source_rgba(*H(z)); c.paint(); c.set_source_rgba(*H(cz)); c.rectangle(x,0,1,8); c.fill()
        yaz(f'left-{d}',b,8,lambda c:yan(c,0)); yaz(f'right-{d}',b,8,lambda c:yan(c,b-1))
        def alt(c,x,z=z):
            c.set_source_rgba(*H(z)); c.paint(); c.set_source_rgba(*H(cz)); c.rectangle(0,b-1,16,1); c.fill()
            if x is not None: c.rectangle(x,0,1,b); c.fill()
        yaz(f'bottom-{d}',8,b,lambda c:alt(c,None)); yaz(f'bottom-left-{d}',16,b,lambda c:alt(c,0)); yaz(f'bottom-right-{d}',16,b,lambda c:alt(c,15))
        yaz(f'menu-{d}',26,ht,lambda c,z=z:(c.set_source_rgba(*H(z)),c.paint(),c.set_source_rgba(*H(cubuk if cubuk and d=='active' else cz)),c.rectangle(0,0,26,2 if cubuk and d=='active' else 1),c.fill()))
    for n in ('prelight','pressed'): shutil.copy(D+'menu-active.png',D+f'menu-{n}.png')
    def dugme(c,tur,durum):
        ak=durum!='inactive'; c.set_source_rgba(*H(bas if ak else pas)); c.paint(); c.set_source_rgba(*H(cubuk if cubuk and ak else cizgi)); c.rectangle(0,0,tus,2 if cubuk and ak else 1); c.fill()
        uz=durum in('prelight','pressed'); g=yazi if ak else pyazi
        if uz: yuv(c,3,5,tus-6,ht-9,min(8,max(2,r))); c.set_source_rgba(*(H(kapat) if tur=='close' else H(vurgu,.28 if durum=='prelight' else .45))); c.fill()
        c.set_source_rgba(*H('#ffffff' if uz and tur=='close' else g)); c.set_line_width(1.4); x,y=tus/2,ht/2+.5; q=4.5
        if tur=='close': c.move_to(x-q,y-q); c.line_to(x+q,y+q); c.move_to(x+q,y-q); c.line_to(x-q,y+q)
        elif tur=='hide': c.move_to(x-q,y+.5); c.line_to(x+q,y+.5)
        elif tur=='max': yuv(c,x-q,y-q,2*q,2*q,min(2,r)+.01)
        else: c.rectangle(x-q,y-q+2.5,2*q-2.5,2*q-2.5); c.move_to(x-q+2.5,y-q+2.5); c.line_to(x-q+2.5,y-q); c.line_to(x+q,y-q); c.line_to(x+q,y+q-2.5); c.line_to(x+q-2.5,y+q-2.5)
        c.stroke()
    for du in ('active','inactive','prelight','pressed'):
        for t,n in (('close','close'),('hide','hide'),('max','maximize')): yaz(f'{n}-{du}',tus,ht,lambda c:dugme(c,t,du))
        yaz(f'maximize-toggled-{du}',tus,ht,lambda c:dugme(c,'tog',du))
    open(D+'themerc','w').write(f'active_text_color={yazi}\ninactive_text_color={pyazi}\ntitle_shadow_active=false\ntitle_shadow_inactive=false\nfull_width_title=true\ntitle_vertical_offset_active=1\ntitle_vertical_offset_inactive=1\nbutton_offset=0\nbutton_spacing=0\nshow_app_icon=true\nmaximized_offset=0\ntitle_horizontal_offset=4\nshadow_delta_height=2\nshadow_delta_width=2\nshadow_delta_x=0\nshadow_delta_y=-4\nshadow_opacity=60\n')
# ---------- uygulama renkleri
def gtk(ad,koyu,bg,base,fg,sol,v,vy,kenar,r,ek=''):
    D=f'{O}/usr/share/themes/{ad}/'; os.makedirs(D+'gtk-3.0',exist_ok=True)
    open(D+'index.theme','w').write(f'[Desktop Entry]\nType=X-GNOME-Metatheme\nName={ad}\nEncoding=UTF-8\n[X-GNOME-Metatheme]\nGtkTheme={ad}\nMetacityTheme={ad}\nIconTheme=oxygen\n')
    open(D+'gtk-3.0/gtk.css','w').write(f'''@import url("resource:///org/gtk/libgtk/theme/Adwaita/gtk-contained{'-dark' if koyu else ''}.css");
@define-color theme_bg_color {bg}; @define-color theme_base_color {base}; @define-color theme_fg_color {fg}; @define-color theme_text_color {fg}; @define-color theme_selected_bg_color {v}; @define-color theme_selected_fg_color {vy};
window, dialog, .background {{ background-color: {bg}; color: {fg}; }}
.view, textview text, iconview, treeview.view, list, list row {{ background-color: {base}; color: {fg}; }}
menubar, toolbar, .toolbar, toolbar.primary-toolbar, headerbar, statusbar {{ background: {bg}; color: {fg}; border-bottom: 1px solid {kenar}; box-shadow: none; }}
menubar > menuitem {{ padding: 4px 8px; }} menubar > menuitem:hover {{ background: alpha({v},.25); box-shadow: none; color: {fg}; }}
menu, .menu, .context-menu {{ background: {base}; color: {fg}; border: 1px solid {kenar}; padding: 4px; }}
menu menuitem {{ padding: 5px 9px; border-radius: {r}px; color: {fg}; }} menu menuitem:hover {{ background: alpha({v},.28); color: {fg}; }} menu menuitem:disabled {{ color: alpha({fg},.4); }}
button {{ background: {sol}; border: 1px solid {kenar}; border-radius: {r}px; box-shadow: none; color: {fg}; text-shadow: none; -gtk-icon-shadow: none; padding: 4px 10px; min-height: 18px; }}
button:hover {{ background: alpha({v},.22); border-color: {v}; }} button:active, button:checked {{ background: alpha({v},.42); border-color: {v}; box-shadow: none; color: {fg}; }}
button:disabled {{ background: {bg}; color: alpha({fg},.4); border-color: alpha({kenar},.6); }}
button.flat, toolbar button, headerbar button, scrollbar button {{ background: none; border-color: transparent; }} button.flat:hover, toolbar button:hover, headerbar button:hover {{ background: alpha({v},.2); border-color: transparent; }}
button.suggested-action {{ background: {v}; color: {vy}; border-color: {v}; }}
entry {{ background: {base}; color: {fg}; border: 1px solid {kenar}; border-radius: {r}px; box-shadow: none; min-height: 24px; }} entry:focus {{ border-color: {v}; box-shadow: inset 0 0 0 1px alpha({v},.5); }}
progressbar.horizontal > trough {{ min-height: 10px; border: none; border-radius: 6px; background: alpha({fg},.14); }} progressbar.horizontal > trough > progress {{ min-height: 10px; border: none; border-radius: 6px; background: {v}; }}
scale > trough > highlight, switch:checked {{ background: {v}; border-color: {v}; }}
treeview.view:selected, iconview:selected, .view:selected, list row:selected {{ background: alpha({v},.30); color: {fg}; }} list row:selected label {{ color: {fg}; }} list row:hover {{ background: alpha({v},.12); }}
entry selection, textview text selection, label selection {{ background: {v}; color: {vy}; }}
.yan, .sidebar, .sidebar .view {{ background: {sol}; color: {fg}; border-right: 1px solid {kenar}; }} .yan row {{ background: none; }} .yan row:selected {{ background: alpha({v},.30); }}
treeview.view header button {{ background: {bg}; border: none; border-bottom: 1px solid {kenar}; border-radius: 0; color: alpha({fg},.8); }}
frame > border {{ border-color: {kenar}; border-radius: {r}px; }} scrolledwindow.frame, scrolledwindow {{ border-color: {kenar}; }}
scrollbar {{ background: {bg}; border: none; }} scrollbar slider {{ min-width: 7px; min-height: 26px; border: 2px solid transparent; border-radius: 8px; background-clip: padding-box; background-color: alpha({fg},.35); }} scrollbar slider:hover {{ background-color: {v}; }}
notebook > header {{ background: {sol}; border-color: {kenar}; }} notebook > header tab:checked {{ box-shadow: inset 0 -3px {v}; }} notebook > stack {{ background: {bg}; }}
tooltip {{ background: {base}; border: 1px solid {v}; border-radius: {r}px; }} tooltip * {{ color: {fg}; }} link, button.link label {{ color: {v}; }}
window:backdrop, dialog:backdrop, .background:backdrop {{ background-color: {bg}; color: {fg}; }} .view:backdrop, textview text:backdrop, iconview:backdrop, treeview.view:backdrop, list:backdrop, list row:backdrop {{ background-color: {base}; color: {fg}; }}
button:backdrop {{ background: {sol}; border-color: {kenar}; color: {fg}; }} button.flat:backdrop, toolbar button:backdrop, headerbar button:backdrop {{ background: none; border-color: transparent; }} entry:backdrop {{ background: {base}; border-color: {kenar}; color: {fg}; }} label:backdrop {{ color: {fg}; }}
menubar:backdrop, toolbar:backdrop, statusbar:backdrop, headerbar:backdrop, scrollbar:backdrop {{ background: {bg}; }} .yan:backdrop, .sidebar:backdrop, .sidebar .view:backdrop {{ background: {sol}; }}
.yan list, .yan list row, .yan list:backdrop, .yan row:backdrop, .sidebar list, .sidebar row {{ background-color: transparent; }} list row:selected:backdrop, .yan list row:selected, .yan list row:selected:backdrop, treeview.view:selected:backdrop, iconview:selected:backdrop, .sidebar row:selected, list row.activatable:selected, list row.activatable:selected:hover, list row.activatable:selected:active, list row.activatable:selected:focus {{ background-color: alpha({v},.30); color: {fg}; }}
{ek}''')
# ---------- duvar kâğıtları (1920x1200)
W,HH=1920,1200; BG=O+'/usr/share/backgrounds/fatem/'; os.makedirs(BG,exist_ok=True)
def tuval(): s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,HH); return s,cairo.Context(s)
def kaydet(s,ad,parla=0):
    im=Image.frombuffer('RGB',(W,HH),bytes(s.get_data()),'raw','BGRX',s.get_stride(),1)
    if parla: from PIL import ImageChops; im=ImageChops.screen(im,im.resize((W//4,HH//4)).filter(ImageFilter.GaussianBlur(parla/4)).resize((W,HH),Image.BICUBIC))
    a=np.asarray(im).astype(np.int16)+np.random.default_rng(1).integers(-2,3,(HH,W,1)); Image.fromarray(a.clip(0,255).astype(np.uint8)).save(BG+ad,quality=88)

cerceve('FATEM-Yeni','#131c33','#172036','#eaf1ff','#7f8cab','#2a3858','#4f94ff',11,36,3,'#e5484d')
gtk('FATEM-Yeni',True,'#151e36','#101829','#e8efff','#1d2945','#4f94ff','#ffffff','#2e3d61',8,'.yan { background: #111a30; } button.suggested-action { background-image: linear-gradient(to right,#3f86ff,#5aa9ff); }')
cerceve('FATEM-Yeni-Acik','#f6f8fc','#fbfcfe','#16213a','#8c97ad','#ccd5e5','#2f78ec',11,36,3,'#e5484d')
gtk('FATEM-Yeni-Acik',False,'#f4f7fc','#ffffff','#16213a','#ffffff','#2f78ec','#ffffff','#cfd8e8',8,'.yan { background: #e8eef9; }')
def tepe(c,y0,g1,g2,f,a,faz,egim=0):
    c.move_to(0,HH)
    for x in range(0,W+13,12): c.line_to(x,y0+egim*(x/W)+a*math.sin(x/W*f+faz)+a*.45*math.sin(x/W*f*2.3+faz*1.7)+a*.18*math.sin(x/W*f*5.1+faz*.6))
    c.line_to(W,HH); c.close_path(); g=cairo.LinearGradient(0,y0-a,0,HH); g.add_color_stop_rgba(0,*H(g1)); g.add_color_stop_rgba(1,*H(g2)); c.set_source(g); c.fill_preserve(); c.set_source_rgba(1,1,1,.10); c.set_line_width(2); c.stroke()
def manzara(ad,gok,gunes,hale,tepeler,yildiz):
    s,c=tuval(); g=cairo.LinearGradient(0,0,0,HH*.8); [g.add_color_stop_rgba(p,*H(q)) for p,q in gok]; c.set_source(g); c.paint(); random.seed(21)
    for i in range(yildiz): c.arc(random.random()*W,random.random()*HH*.45,random.random()*1.4+.4,0,7); c.set_source_rgba(1,1,1,random.random()*.7); c.fill()
    X,Y=W*.68,HH*.43; g=cairo.RadialGradient(X,Y,60,X,Y,760); g.add_color_stop_rgba(0,*H(hale,.55)); g.add_color_stop_rgba(1,*H(hale,0)); c.set_source(g); c.paint(); c.arc(X,Y,92,0,7); c.set_source_rgba(*H(gunes)); c.fill()
    for n,(a,b) in enumerate(tepeler): tepe(c,HH*(.50+n*.088),a,b,5.2+n*1.1,64-n*5,n*1.9+.7,(-1)**n*50)
    kaydet(s,ad)
manzara('10-FATEM-2.jpg',((0,'#0a1228'),(.55,'#1c3a78'),(1,'#4d86d8')),'#ffd58a','#ffb45e',(('#3466b4','#234a8c'),('#26508f','#18376c'),('#1a3b73','#102650'),('#11294f','#0a1a38'),('#0b1a36','#060f22')),130)
manzara('11-FATEM-2-Acik.jpg',((0,'#a9cdfb'),(.55,'#dcebff'),(1,'#fff1dc')),'#fff6df','#ffd595',(('#b4d0f5','#93b9ec'),('#93b9ec','#719fdf'),('#719fdf','#5286d0'),('#5286d0','#386cb8'),('#386cb8','#27549a')),0)
