import cairocffi as C, math, os, random, numpy as np
from PIL import Image
O='/home/claude/fatem/ov'
def d(p):
    p=O+p; os.makedirs(os.path.dirname(p),exist_ok=True); return p
def surf(w,h): 
    s=C.ImageSurface(C.FORMAT_ARGB32,w,h); return s,C.Context(s)
def lin(x0,y0,x1,y1,*st):
    g=C.LinearGradient(x0,y0,x1,y1)
    for o,c in st: g.add_color_stop_rgba(o,*c)
    return g
def rad(x,y,r0,X,Y,r1,*st):
    g=C.RadialGradient(x,y,r0,X,Y,r1)
    for o,c in st: g.add_color_stop_rgba(o,*c)
    return g
def h(s,a=1): return (int(s[0:2],16)/255,int(s[2:4],16)/255,int(s[4:6],16)/255,a)
def rr(c,x,y,w,hh,r,corners='1111'):
    r=min(r,w/2,hh/2); a=[r if k=='1' else 0 for k in corners]
    c.new_sub_path()
    c.arc(x+w-a[1],y+a[1],a[1],-math.pi/2,0); c.arc(x+w-a[2],y+hh-a[2],a[2],0,math.pi/2)
    c.arc(x+a[3],y+hh-a[3],a[3],math.pi/2,math.pi); c.arc(x+a[0],y+a[0],a[0],math.pi,1.5*math.pi); c.close_path()
def fmark(c,cx,cy,s,col=(1,1,1,1)):
    # F harfi: kavisli gövde + iki kanat (özgün işaret)
    c.save(); c.translate(cx,cy); c.scale(s,s)
    c.set_source_rgba(*col)
    c.move_to(-.36,-.50); c.curve_to(-.05,-.62,.25,-.40,.56,-.56); c.curve_to(.50,-.36,.44,-.30,.38,-.28)
    c.curve_to(.18,-.22,-.02,-.36,-.20,-.28); c.close_path(); c.fill()
    c.move_to(-.21,-.10); c.curve_to(0,-.20,.18,-.04,.42,-.14); c.curve_to(.37,.04,.31,.09,.25,.11)
    c.curve_to(.10,.16,-.04,.05,-.17,.11); c.close_path(); c.fill()
    c.move_to(-.45,-.44); c.curve_to(-.30,-.10,-.30,.30,-.42,.62); c.line_to(-.20,.54); c.curve_to(-.12,.25,-.14,-.05,-.28,-.36)
    c.close_path(); c.fill(); c.restore()
def orb(c,cx,cy,r,mode=0,glow=True):
    a,b,e=[('6fd0ff','1267c4','06285c'),('a8ecff','1f8df0','0a3f8a'),('4aa6dd','0b4a94','041d45')][mode]
    if glow:
        c.set_source(rad(cx,cy,r*.8,cx,cy,r*1.25,(0,h('4db8ff',.75 if mode==1 else .35)),(1,h('4db8ff',0)))); c.arc(cx,cy,r*1.25,0,7); c.fill()
    c.set_source(rad(cx,cy+r*.55,0,cx,cy,r,(0,h(a)),(.55,h(b)),(1,h(e)))); c.arc(cx,cy,r,0,7); c.fill()
    c.set_line_width(max(1,r*.045)); c.set_source_rgba(1,1,1,.45); c.arc(cx,cy,r*.965,0,7); c.stroke()
    fmark(c,cx+r*.03,cy+.01*r,r*.88,(0,.1,.3,.35)); fmark(c,cx,cy-r*.03,r*.88)
    c.save(); c.arc(cx,cy,r*.93,0,7); c.clip()
    c.save(); c.translate(cx,cy-r*.55); c.scale(1,.62); c.set_source(lin(0,-r*.8,0,r*.8,(0,(1,1,1,.62)),(1,(1,1,1,.06)))); c.arc(0,0,r*.85,0,7); c.restore(); c.fill(); c.restore()
SANS='Open Sans'
def text(c,s,x,y,size,col=(1,1,1,1),weight=C.FONT_WEIGHT_NORMAL,center=True,face=SANS,sp=0):
    c.select_font_face(face,C.FONT_SLANT_NORMAL,weight); c.set_font_size(size); e=c.text_extents(s)
    if center: x=x-e[2]/2-e[0]
    c.set_source_rgba(*col); c.move_to(x,y); c.show_text(s); return e[4]
# logolar
for n in (16,24,32,48,64,128,256):
    s,c=surf(n,n); orb(c,n/2,n/2,n*.46,0,False); s.write_to_png(d(f'/usr/share/icons/hicolor/{n}x{n}/apps/fatem.png'))
for i,m in enumerate(('normal','hover','press')):
    s,c=surf(56,56); orb(c,28,28,21,i); s.write_to_png(d(f'/usr/share/fatem/orb-{m}.png'))
# cmd simgesi, kurulum, denetim masası
for n in (32,48,64,128):
    s,c=surf(n,n); c.scale(n/64,n/64); rr(c,4,9,56,46,4); c.set_source(lin(0,9,0,55,(0,h('d8dde4')),(1,h('7d8896')))); c.fill()
    rr(c,7,18,50,34,1.5); c.set_source(lin(0,18,0,52,(0,h('2a2a2a')),(1,h('000000')))); c.fill()
    text(c,'C:\\_',11,34,13,(1,1,1,1),C.FONT_WEIGHT_BOLD,False,'DejaVu Sans Mono'); s.write_to_png(d(f'/usr/share/icons/hicolor/{n}x{n}/apps/fatem-cmd.png'))
    s,c=surf(n,n); c.scale(n/64,n/64); rr(c,6,34,52,20,4); c.set_source(lin(0,34,0,54,(0,h('f2f5f8')),(1,h('97a4b3')))); c.fill()
    c.arc(50,46,2.4,0,7); c.set_source_rgba(.2,.8,.3,1); c.fill(); orb(c,32,22,18,0,False)
    c.set_source(lin(0,20,0,48,(0,h('9bf07a')),(1,h('2c9a1c')))); c.move_to(26,26); c.line_to(38,26); c.line_to(38,36); c.line_to(45,36); c.line_to(32,49); c.line_to(19,36); c.line_to(26,36); c.close_path(); c.fill_preserve(); c.set_source_rgba(1,1,1,.9); c.set_line_width(1.6); c.stroke()
    s.write_to_png(d(f'/usr/share/icons/hicolor/{n}x{n}/apps/fatem-kur.png'))
for n in (24,32,48,64,128):
    s,c=surf(n,n); c.scale(n/64,n/64); c.set_source(lin(0,20,0,60,(0,h('ffd98a')),(1,h('d9932e')))); rr(c,8,22,48,36,3); c.fill()
    c.set_source(lin(0,14,0,26,(0,h('ffe9b8')),(1,h('eab65c')))); c.move_to(8,24); c.line_to(16,12); c.line_to(48,12); c.line_to(56,24); c.close_path(); c.fill(); c.set_source_rgba(1,1,1,.55); c.rectangle(27,12,10,46); c.fill()
    c.set_source(lin(0,18,0,56,(0,h('9bf07a')),(1,h('2c9a1c')))); c.move_to(25,20); c.line_to(39,20); c.line_to(39,36); c.line_to(49,36); c.line_to(32,54); c.line_to(15,36); c.line_to(25,36); c.close_path(); c.fill_preserve(); c.set_source_rgba(1,1,1,.95); c.set_line_width(2); c.stroke()
    s.write_to_png(d(f'/usr/share/icons/hicolor/{n}x{n}/apps/fatem-magaza.png'))
# duvar kağıtları
def wall(name,cols,seed,mark=True,W=1920,H=1080):
    s,c=surf(W,H); c0,c1,c2,c3=cols
    c.set_source(rad(W*.5,H*.62,0,W*.5,H*.55,W*.72,(0,h(c0)),(.32,h(c1)),(.7,h(c2)),(1,h(c3)))); c.paint()
    R=random.Random(seed)
    for i in range(16):   # ışık huzmeleri
        a=-math.pi/2+(R.random()-.5)*2.6; w=.015+R.random()*.06; L=W*.9
        x,y=W*.5,H*.66
        c.set_source(rad(x,y,0,x,y,L,(0,(1,1,1,.16*R.random()+.03)),(.6,(1,1,1,.02)),(1,(1,1,1,0))))
        c.move_to(x,y); c.line_to(x+L*math.cos(a-w),y+L*math.sin(a-w)); c.line_to(x+L*math.cos(a+w),y+L*math.sin(a+w)); c.close_path(); c.fill()
    for i in range(9):    # kurdeleler
        y=H*(.58+.05*i); k=R.random()*120
        c.move_to(-20,y+k); c.curve_to(W*.3,y-220+k,W*.62,y+260-k,W+20,y-160+R.random()*160); c.line_to(W+20,H+20); c.line_to(-20,H+20); c.close_path()
        c.set_source(lin(0,y-160,0,H,(0,h(c0,.14)),(.5,h(c2,.10)),(1,h(c3,.20)))); c.fill_preserve(); c.set_line_width(1.3); c.set_source_rgba(1,1,1,.10); c.stroke()
    for i in range(70):
        x,y,r=R.random()*W,R.random()*H,1+R.random()*R.random()*26
        c.set_source(rad(x,y,0,x,y,r,(0,(1,1,1,.16)),(.8,(1,1,1,.06)),(1,(1,1,1,0)))); c.arc(x,y,r,0,7); c.fill()
    if mark:
        c.set_source(rad(W/2,H*.44,0,W/2,H*.44,360,(0,(1,1,1,.42)),(1,(1,1,1,0)))); c.arc(W/2,H*.44,360,0,7); c.fill(); orb(c,W/2,H*.44,120)
    a=np.ndarray((H,W,4),np.uint8,s.get_data())[:,:,:3][:,:,::-1].astype(np.int16)
    a=np.clip(a+np.random.default_rng(1).integers(-2,3,a.shape,dtype=np.int16),0,255).astype(np.uint8)
    Image.fromarray(a).save(d(f'/usr/share/backgrounds/fatem/{name}.jpg'),quality=91)
wall('1-FATEM',('9fe6ff','2f9fe0','0d56a6','05224f'),4)
wall('2-Gece',('7a6cf0','3a2f9a','17134f','05051c'),9)
wall('3-Gun Batimi',('ffe2a0','ff9a52','b8385f','2a1040'),21)
wall('4-Orman',('d9f7a8','5fbf5a','14704a','04291f'),33)
# plymouth
P='/usr/share/plymouth/themes/fatem/'
for i in range(24):
    t=i/24*2*math.pi; s,c=surf(300,300); g=.28+.22*(1+math.sin(t))/2*1.6
    c.set_source(rad(150,150,50,150,150,146,(0,h('4db8ff',g)),(1,h('2a7fff',0)))); c.paint()
    orb(c,150,150,72,0,False)
    c.save(); c.arc(150,150,70,0,7); c.clip(); x=150+190*(i/24*2-1); c.set_source(lin(x-40,110,x+40,150,(0,(1,1,1,0)),(.5,(1,1,1,.38)),(1,(1,1,1,0)))); c.paint(); c.restore()
    s.write_to_png(d(P+f'logo{i}.png'))
s,c=surf(900,90); text(c,'FATEM OS',450,64,60); s.write_to_png(d(P+'isim.png'))
s,c=surf(900,80); text(c,'Hoş geldiniz',450,50,36,h('bfe4ff')); s.write_to_png(d(P+'hos.png'))
s,c=surf(900,40); text(c,'FATEM OS başlatılıyor',450,26,18,(1,1,1,.6)); s.write_to_png(d(P+'alt.png'))
s,c=surf(900,40); text(c,'FATEM OS kapatılıyor',450,26,18,(1,1,1,.6)); s.write_to_png(d(P+'kapat.png'))
s,c=surf(14,14); c.set_source(rad(7,7,0,7,7,6.5,(0,(1,1,1,1)),(.5,h('9fdcff')),(1,h('4db8ff',0)))); c.paint(); s.write_to_png(d(P+'nokta.png'))
# GRUB: FATEM BIOS POST ekranı
s,c=surf(1024,768); c.set_source_rgb(0,0,0); c.paint()
c.set_source(rad(512,250,20,512,250,420,(0,h('0f4fa0',.75)),(1,h('0f4fa0',0)))); c.paint()
orb(c,512,215,88); text(c,'FATEM BIOS',512,372,44); text(c,'Sürüm 1.0   •   FATEM OS Hoş geldiniz',512,408,19,h('9fd4ff'))
c.set_source_rgba(1,1,1,.18); c.rectangle(0,716,1024,1); c.fill()
text(c,'F2 / DEL : BIOS Ayarları        ↑ ↓ : Seç        Enter : Başlat',512,748,17,(1,1,1,.8),face='DejaVu Sans')
s.write_to_png('/tmp/g.png'); Image.open('/tmp/g.png').convert('RGB').save(d('/usr/share/fatem/grub/arka.png'))
for nm,(wd,hg) in {'sec_w':(6,32),'sec_c':(8,32),'sec_e':(6,32)}.items():
    s,c=surf(wd,hg); k={'sec_w':'1001','sec_c':'0000','sec_e':'0110'}[nm]; rr(c,0,0,wd,hg,5,k); c.set_source(lin(0,0,0,32,(0,h('4aa8f0',.95)),(.5,h('1a6fc8',.95)),(1,h('3a9cf0',.95)))); c.fill(); s.write_to_png(d(f'/usr/share/fatem/grub/{nm}.png'))
# VirtualBox BIOS logosu (8 bit BMP)
s,c=surf(640,480); c.set_source_rgb(0,0,0); c.paint(); orb(c,320,190,86,0,False); text(c,'FATEM BIOS',320,340,40); text(c,'FATEM OS Hoş geldiniz',320,380,20,h('9fd4ff'))
s.write_to_png('/tmp/b.png'); os.makedirs('/home/claude/fatem/cikti',exist_ok=True); Image.open('/tmp/b.png').convert('RGB').quantize(256).save('/home/claude/fatem/cikti/fatem-bios.bmp')
# kullanıcı resmi
s,c=surf(96,96); rr(c,2,2,92,92,8); c.set_source(lin(0,0,96,96,(0,h('fdfeff')),(1,h('9fb6cc')))); c.fill(); c.save(); rr(c,7,7,82,82,4); c.clip(); c.set_source(lin(0,0,0,96,(0,h('6cc6ff')),(1,h('0d4f9c')))); c.paint(); orb(c,48,48,30); c.restore(); s.write_to_png(d('/usr/share/fatem/kullanici.png'))
# ---- xfwm4 pencere teması
T='/usr/share/themes/FATEM/xfwm4/'; HT=30; B=7
for st in ('active','inactive'):
    A=st=='active'; top,mid,bot=('e3f1fd','a9cbea','c3dcf3') if A else ('f3f6f9','dbe3ea','e6ecf1'); edge=h('38506b') if A else h('8a97a5')
    G=lambda: lin(0,0,0,HT,(0,h(top)),(.48,h(bot)),(.5,h(mid)),(1,h(bot)))
    side=h(bot)
    def save(s,n): s.write_to_png(d(T+n+f'-{st}.png'))
    for i in range(1,6):
        s,c=surf(8,HT); c.set_source(G()); c.paint(); c.set_source_rgba(*edge); c.rectangle(0,0,8,1); c.fill(); c.set_source_rgba(1,1,1,.8); c.rectangle(0,1,8,1); c.fill(); save(s,f'title-{i}')
    for n,k,fl in (('top-left','1000',0),('top-right','0100',1)):
        s,c=surf(B,HT)
        if fl: c.translate(B,0); c.scale(-1,1)
        rr(c,0,0,40,60,7); c.set_source(G()); c.fill_preserve(); c.save(); c.clip_preserve(); c.set_source_rgba(1,1,1,.8); c.set_line_width(4); c.stroke_preserve(); c.set_source_rgba(*edge); c.set_line_width(2); c.stroke(); c.restore()
        # içerik kenarı
        save(s,n)
    s,c=surf(B,8); c.set_source_rgba(*side); c.paint(); 
    def v(x,col): c.set_source_rgba(*col); c.rectangle(x,0,1,8); c.fill()
    v(0,edge); v(1,(1,1,1,.8)); v(B-1,h('6f8399')); save(s,'left')
    s,c=surf(B,8); c.set_source_rgba(*side); c.paint(); v(B-1,edge); v(B-2,(1,1,1,.8)); v(0,h('6f8399')); save(s,'right')
    s,c=surf(8,B); c.set_source_rgba(*side); c.paint()
    for y,col in ((B-1,edge),(B-2,(1,1,1,.8)),(0,h('6f8399'))): c.set_source_rgba(*col); c.rectangle(0,y,8,1); c.fill()
    save(s,'bottom')
    for n,fl in (('bottom-left',0),('bottom-right',1)):
        s,c=surf(16,B)
        if fl: c.translate(16,0); c.scale(-1,1)
        rr(c,0,-40,60,40+B,3); c.set_source_rgba(*side); c.fill_preserve(); c.save(); c.clip_preserve(); c.set_source_rgba(1,1,1,.8); c.set_line_width(4); c.stroke_preserve(); c.set_source_rgba(*edge); c.set_line_width(2); c.stroke(); c.restore()
        c.set_source_rgba(*h('6f8399')); c.rectangle(B-1,0,20,1); c.fill(); save(s,n)
def btn(name,state,w,kind,corner):
    s,c=surf(w,HT); hh=20
    inactive=state=='inactive'; act=state!='inactive'
    top,mid,bot=('e3f1fd','a9cbea','c3dcf3') if act else ('f3f6f9','dbe3ea','e6ecf1')
    c.set_source(lin(0,0,0,HT,(0,h(top)),(.48,h(bot)),(.5,h(mid)),(1,h(bot)))); c.paint()
    c.set_source_rgba(*(h('38506b') if act else h('8a97a5'))); c.rectangle(0,0,w,1); c.fill()
    red=kind=='x'
    pal={'active':('eaa594','cf5a42','b1280f','df7d62') if red else ('dcebf8','b4cfe8','93b6d8','c5dcf0'),
     'inactive':('eef2f6','dde4ea','d0d9e1','e3e9ee'),
     'prelight':('ffb9a6','f0644a','d42c10','ffa27c') if red else ('e6f8ff','8fd4fb','3fa9ea','a6ecff'),
     'pressed':('b87a6c','93341f','6d1505','a85238') if red else ('9fc0dc','6596c0','3f77a8','86b6dc')}[state]
    c.save(); rr(c,.5,-3.5,w-1,hh+3,4,corner); c.set_source(lin(0,0,0,hh,(0,h(pal[0])),(.48,h(pal[1])),(.5,h(pal[2])),(1,h(pal[3])))); c.fill_preserve()
    c.set_source_rgba(.12,.2,.3,.75 if act else .35); c.set_line_width(1); c.stroke(); c.restore()
    c.set_source_rgba(*(h('ffffff') if red and act else h('2b3b4d') if act else h('7d8a97')))
    cx,cy=w/2,hh/2
    if kind=='x':
        c.set_line_width(2.4)
        for q in (1,-1): c.move_to(cx-4,cy-3.6*q); c.line_to(cx+4,cy+3.6*q); c.stroke()
    if kind=='-': c.rectangle(cx-5,cy+2,10,2.6); c.fill()
    if kind=='o': c.set_line_width(2); c.rectangle(cx-5,cy-4,10,8.5); c.stroke(); c.rectangle(cx-5,cy-5,10,3); c.fill()
    if kind=='oo':
        c.set_line_width(1.6); c.rectangle(cx-2,cy-5,7.5,6); c.stroke(); c.rectangle(cx-6,cy-1.5,7.5,6); c.stroke()
    s.write_to_png(d(T+f'{name}-{state}.png'))
for st in ('active','inactive','prelight','pressed'):
    s,c=surf(24,HT); q=('f3f6f9','dbe3ea','e6ecf1') if st=='inactive' else ('e3f1fd','a9cbea','c3dcf3'); c.set_source(lin(0,0,0,HT,(0,h(q[0])),(.48,h(q[2])),(.5,h(q[1])),(1,h(q[2])))); c.paint(); c.set_source_rgba(*(h('8a97a5') if st=='inactive' else h('38506b'))); c.rectangle(0,0,24,1); c.fill(); c.set_source_rgba(1,1,1,.8); c.rectangle(0,1,24,1); c.fill(); s.write_to_png(d(T+f'menu-{st}.png'))
    btn('hide',st,29,'-','0001'); btn('maximize',st,27,'o','0000'); btn('maximize-toggled',st,27,'oo','0000'); btn('close',st,47,'x','0010')
open(d(T+'themerc'),'w').write('''active_text_color=#0b1a2a
inactive_text_color=#5d6b79
title_shadow_active=false
title_shadow_inactive=false
full_width_title=true
title_vertical_offset_active=0
title_vertical_offset_inactive=0
button_offset=2
button_spacing=0
show_app_icon=true
maximized_offset=0
title_horizontal_offset=4
shadow_delta_height=2
shadow_delta_width=2
shadow_delta_x=0
shadow_delta_y=-4
shadow_opacity=55
''')
