# 1.4 temaları: pencere çerçeveleri, uygulama renkleri, duvar kâğıtları, simgeler ve Gaming Mode sesi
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
cerceve('FATEM-Gaming','#0d1019','#10131c','#dff8ff','#66708a','#1c2738','#19e3ff',9,34,3,'#ff2e88','#19e3ff')
gtk('FATEM-Gaming',True,'#10131d','#0b0e16','#e2f3fa','#171c2a','#19e3ff','#04121a','#273349',6,'button:hover { box-shadow: 0 0 7px alpha(#19e3ff,.45); } button.suggested-action { background-image: linear-gradient(to right,#19e3ff,#7a6cff); }')
cerceve('FATEM-Kristal','#f3f5fd','#f8f9fd','#1a2440','#8b93a8','#c9d0e4','#5c6bff',12,34,3)
gtk('FATEM-Kristal',False,'#f3f5fd','#ffffff','#1a2440','#ffffff','#5c6bff','#ffffff','#cfd6ea',9,'.yan { background: #e9edfb; }')
cerceve('FATEM-Gece','#1b1e27','#20232c','#eceff7','#7d8494','#333846','#4aa3ff',6)
gtk('FATEM-Gece',True,'#1d2029','#16181f','#e9ecf4','#262a35','#4aa3ff','#06121f','#373d4b',4)
cerceve('FATEM-Kod','#10161c','#131a21','#cfe8d8','#5f7268','#23303a','#3ddc84',0,28,2,'#e5484d',tus=38)
gtk('FATEM-Kod',True,'#10161c','#0b1015','#cfe3d7','#161e26','#3ddc84','#03170b','#26343f',2,'* { font-family: "DejaVu Sans Mono", "Noto Sans", monospace; }')
# ---------- duvar kâğıtları (1920x1200)
W,HH=1920,1200; BG=O+'/usr/share/backgrounds/fatem/'; os.makedirs(BG,exist_ok=True)
def tuval(): s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,HH); return s,cairo.Context(s)
def kaydet(s,ad,parla=0):
    im=Image.frombuffer('RGB',(W,HH),bytes(s.get_data()),'raw','BGRX',s.get_stride(),1)
    if parla: from PIL import ImageChops; im=ImageChops.screen(im,im.resize((W//4,HH//4)).filter(ImageFilter.GaussianBlur(parla/4)).resize((W,HH),Image.BICUBIC))
    a=np.asarray(im).astype(np.int16)+np.random.default_rng(1).integers(-2,3,(HH,W,1)); Image.fromarray(a.clip(0,255).astype(np.uint8)).save(BG+ad,quality=88)
random.seed(4)
s,c=tuval(); g=cairo.LinearGradient(0,0,0,HH)
for p,q in ((0,'#05060d'),(.55,'#0d1030'),(.62,'#2a0f45'),(.625,'#0a0b18'),(1,'#04050b')): g.add_color_stop_rgba(p,*H(q))
c.set_source(g); c.paint(); u=HH*.62
for i in range(200): c.arc(random.random()*W,random.random()*u*.9,random.random()*1.3+.3,0,7); c.set_source_rgba(.8,.9,1,random.random()*.7); c.fill()
random.seed(9); x=0
while x<W:
    w=random.randint(40,110); h=random.randint(60,300)*(1-.55*abs(x-W/2)/(W/2)*random.random()); c.rectangle(x,u-h,w,h); c.set_source_rgba(.03,.04,.09,1); c.fill_preserve(); c.set_source_rgba(.10,.89,1,.22); c.set_line_width(1); c.stroke()
    for a in range(int(h//16)):
        for b in range(w//14):
            if random.random()<.24: c.rectangle(x+6+b*14,u-h+8+a*16,6,6); c.set_source_rgba(*random.choice(((.1,.89,1),(1,.18,.53),(.55,.45,1))),.65); c.fill()
    x+=w+random.randint(0,12)
for i in range(-46,47): c.move_to(W/2+i*26,u); c.line_to(W/2+i*190,HH); c.set_source_rgba(1,.18,.53,.42); c.set_line_width(1.5); c.stroke()
for i in range(18): y=u+(HH-u)*(i/18)**2; c.move_to(0,y); c.line_to(W,y); c.set_source_rgba(1,.18,.53,.15+.4*i/18); c.stroke()
c.rectangle(0,u-1.5,W,3); g=cairo.LinearGradient(0,0,W,0); [g.add_color_stop_rgba(p,*H(q,a)) for p,q,a in ((0,'#19e3ff',0),(.5,'#ffffff',1),(1,'#ff2e88',0))]; c.set_source(g); c.fill(); kaydet(s,'7-Gaming.jpg',26)
s,c=tuval(); g=cairo.LinearGradient(0,0,W,HH); [g.add_color_stop_rgba(p,*H(q)) for p,q in ((0,'#eef2ff'),(.5,'#d5ddff'),(1,'#f6e6ff'))]; c.set_source(g); c.paint(); random.seed(12)
R=['#5c6bff','#7fd4ff','#b48cff','#ff9fd0','#8fa2ff']
for i in range(15):
    cx,cy=W*.5+(i-7)*92,HH*.60; bo=HH*(.62-.05*abs(i-7)+.09*random.random()); e=(i-7)*.085; w=105
    c.save(); c.translate(cx,cy); c.rotate(e); P=[(-w/2,0),(-w*.62,-bo*.55),(0,-bo*.72),(w*.62,-bo*.5),(w/2,0),(0,bo*.35)]; A,Bq=H(R[i%5],.62),H(R[(i+2)%5],.28)
    for a,b,k in ((0,2,.95),(2,4,.65)):
        c.move_to(0,bo*.35); [c.line_to(*P[j]) for j in range(a,b+1)]; c.close_path(); g=cairo.LinearGradient(0,-bo*.7,0,bo*.35); g.add_color_stop_rgba(0,1,1,1,.85*k); g.add_color_stop_rgba(.35,*A[:3],.6*k); g.add_color_stop_rgba(1,*Bq); c.set_source(g); c.fill_preserve(); c.set_source_rgba(1,1,1,.75); c.set_line_width(1.6); c.stroke()
    c.restore()
kaydet(s,'8-Kristal.jpg')
s,c=tuval(); c.set_source_rgb(*H('#0b1015')[:3]); c.paint(); g=cairo.RadialGradient(W*.5,HH*.48,40,W*.5,HH*.48,W*.6); g.add_color_stop_rgba(0,*H('#1c4634',.75)); g.add_color_stop_rgba(1,*H('#0b1015',0)); c.set_source(g); c.paint(); random.seed(3)
c.select_font_face('DejaVu Sans Mono'); c.set_font_size(17)
for y in range(-10,HH+30,30):
    x=random.randint(0,3)*34+30
    while x<W: n=random.randint(3,13); c.rectangle(x,y,n*11,7); c.set_source_rgba(*random.choice((H('#3ddc84'),H('#4aa3ff'),H('#c792ea'),H('#8aa39a'))) [:3],.03+.07*random.random()); c.fill(); x+=n*11+random.randint(12,60)*(1 if random.random()<.8 else 9)
c.set_line_width(20); c.set_line_cap(1); c.set_line_join(1); c.set_source_rgba(*H('#3ddc84',.95)); X,Y=W/2,HH*.47; c.move_to(X-190,Y-110); c.line_to(X-80,Y); c.line_to(X-190,Y+110); c.stroke(); c.move_to(X-10,Y+112); c.line_to(X+170,Y+112); c.set_source_rgba(*H('#e6fff1',.95)); c.stroke(); kaydet(s,'9-Kod.jpg',30)
# ---------- simgeler
def simge(ad,f):
    for n in (16,24,32,48,64,128):
        d=f'{O}/usr/share/icons/hicolor/{n}x{n}/apps/'; os.makedirs(d,exist_ok=True); s=cairo.ImageSurface(cairo.FORMAT_ARGB32,n,n); c=cairo.Context(s); c.scale(n/64,n/64); f(c); s.write_to_png(d+ad+'.png')
def dol(c,a,b,y0=0,y1=64): g=cairo.LinearGradient(0,y0,0,y1); g.add_color_stop_rgba(0,*H(a)); g.add_color_stop_rgba(1,*H(b)); c.set_source(g)
def kalkan(c):
    def y(k): c.move_to(32,32-29*k); c.curve_to(41*1,32-22*k,50,32-20*k,32+24*k,32-20*k); c.curve_to(32+25*k,32+6*k,32+16*k,32+22*k,32,32+29*k); c.curve_to(32-16*k,32+22*k,32-25*k,32+6*k,32-24*k,32-20*k); c.curve_to(14,32-20*k,23,32-22*k,32,32-29*k); c.close_path()
    y(1); dol(c,'#0a4f8f','#062b57'); c.fill(); y(.88); dol(c,'#59c8ff','#1b6fd0'); c.fill(); c.move_to(20,32); c.line_to(29,41); c.line_to(45,22); c.set_source_rgb(1,1,1); c.set_line_width(6); c.set_line_cap(1); c.set_line_join(1); c.stroke()
def kamera(c):
    yuv(c,4,16,56,38,7); dol(c,'#5b6675','#262d38'); c.fill(); yuv(c,20,9,22,12,4); c.set_source_rgb(*H('#3a4350')[:3]); c.fill(); c.arc(32,35,15,0,7); c.set_source_rgb(.92,.95,1); c.fill(); c.arc(32,35,12,0,7); dol(c,'#0c2a4d','#2b8be0',23,47); c.fill(); c.arc(28,31,4,0,7); c.set_source_rgba(1,1,1,.7); c.fill(); c.arc(51,23,2.6,0,7); c.set_source_rgb(1,.35,.3); c.fill()
def kod(c):
    yuv(c,4,8,56,48,7); dol(c,'#26343f','#0d1419'); c.fill(); c.set_line_width(5); c.set_line_cap(1); c.set_line_join(1); c.set_source_rgb(*H('#3ddc84')[:3]); c.move_to(24,22); c.line_to(14,32); c.line_to(24,42); c.move_to(40,22); c.line_to(50,32); c.line_to(40,42); c.stroke(); c.set_source_rgb(1,1,1); c.set_line_width(4); c.move_to(35,20); c.line_to(29,44); c.stroke()
simge('fatem-kalkan',kalkan); simge('fatem-kamera',kamera); simge('fatem-kod',kod)
# ---------- Gaming Mode sesi: motor devri + rüzgâr + vuruş (sentez, 32 kHz)
sr=32000; n=int(sr*4.2); t=np.arange(n)/sr; rng=np.random.default_rng(7)
dev=np.interp(t,[0,.35,.8,.95,1.75,4.2],[55,70,190,120,330,330]); faz=2*np.pi*np.cumsum(dev)/sr; mot=sum(np.sin(faz*k+k*k)/k**.8 for k in (.5,1,1.5,2,3,4)); mot=np.tanh(mot*1.1)*np.interp(t,[0,.15,1.7,1.82,2.2],[0,.45,.75,.2,0])
gur=np.convolve(rng.normal(0,1,n),np.ones(24)/24,'same'); ruz=gur*np.interp(t,[0,.9,1.75,1.85,2.3],[0,.3,1.6,.6,0])
v=t-1.78; e=v>0; dar=np.where(e,np.sin(2*np.pi*(46*v+22*(1-np.exp(-np.clip(v,0,9)*14))/2))*np.exp(-np.clip(v,0,9)*3.2),0)*1.3+np.where(e,gur*np.exp(-np.clip(v,0,9)*16),0)*2.2
ak=sum(np.sin(2*np.pi*f*t)*.12 for f in (220,330,440,554.4,880))*np.where(e,np.exp(-np.clip(v,0,9)*1.7),0)*np.clip(v*60,0,1)
m=np.tanh((mot*.5+ruz*.5+dar+ak)*.9)*np.interp(t,[0,3.6,4.2],[1,1,0]); m=(m/np.abs(m).max()*.8*32767).astype('<i2')
def wav(ad,m):
    with wave.open(O+'/usr/share/fatem/'+ad,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(m.tobytes())
os.makedirs(O+'/usr/share/fatem',exist_ok=True); wav('gaming-ac.wav',m)
n=int(sr*1.3); t=np.arange(n)/sr; d=np.interp(t,[0,1.1],[300,45]); f=2*np.pi*np.cumsum(d)/sr; k=np.tanh(sum(np.sin(f*q)/q for q in (.5,1,2,3)))*np.interp(t,[0,.05,.8,1.3],[0,.6,.35,0]); wav('gaming-kapat.wav',(k*.7*32767).astype('<i2'))
