import cairocffi as C, math, os, random, numpy as np
from PIL import Image
O='/home/claude/fatem/ov12'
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

for n in (16,24,32,48,64,128):
    s,c=surf(n,n); c.scale(n/64,n/64); c.set_source(rad(24,18,2,32,34,32,(0,h('8fd2ff')),(.6,h('2178d6')),(1,h('073372')))); c.arc(32,33,28,0,7); c.fill(); c.set_source_rgb(1,1,1)
    for q in (22,42): c.save(); c.translate(q,29); c.scale(.75,1); c.new_path(); c.arc(0,0,7,0,7); c.restore(); c.fill()
    c.set_line_width(3.4); c.set_line_cap(1); c.new_path(); c.arc(32,38,10,.35,math.pi-.35); c.stroke(); c.save(); c.translate(32,18); c.scale(1,.5); c.new_path(); c.arc(0,0,20,0,7); c.restore(); c.set_source(lin(0,7,0,28,(0,(1,1,1,.55)),(1,(1,1,1,0)))); c.fill(); s.write_to_png(d(f'/usr/share/icons/hicolor/{n}x{n}/apps/fatem-asistan.png'))
    s,c=surf(n,n); c.scale(n/64,n/64); c.move_to(18,17); c.curve_to(26,14,38,14,46,17); c.curve_to(58,20,64,48,56,51); c.curve_to(49,53,46,42,41,41); c.line_to(23,41); c.curve_to(18,42,15,53,8,51); c.curve_to(0,48,6,20,18,17); c.close_path(); c.set_source(lin(0,14,0,52,(0,h('f4f7fa')),(.5,h('b9c6d4')),(1,h('7d8da0')))); c.fill_preserve(); c.set_source_rgba(.15,.22,.32,.8); c.set_line_width(1.6); c.stroke()
    c.set_source_rgb(.16,.22,.32); c.rectangle(14,27,13,4.4); c.rectangle(18.3,22.7,4.4,13); c.fill()
    for x,y,k in ((45,22,'3fbf4a'),(50.5,28,'e0402c'),(39.5,28,'2f7fe0'),(45,34,'f0b41c')): c.new_path(); c.arc(x,y,3.2,0,7); c.set_source_rgba(*h(k)); c.fill()
    s.write_to_png(d(f'/usr/share/icons/hicolor/{n}x{n}/apps/fatem-oyun.png'))
