# 1.7 simgeleri: FATEM Link, Windows programları, oyun kolu
import cairocffi as cairo, os, math
K='/home/claude/fatem/ov12/usr/share/icons/hicolor/'
H=lambda s,a=1:(*(int(s[i:i+2],16)/255 for i in (1,3,5)),a)
def kare(c,a,b):
    r=13; c.new_sub_path(); c.arc(60-r,4+r,r,-math.pi/2,0); c.arc(60-r,60-r,r,0,math.pi/2); c.arc(4+r,60-r,r,math.pi/2,math.pi); c.arc(4+r,4+r,r,math.pi,1.5*math.pi); c.close_path()
    g=cairo.LinearGradient(0,4,0,60); g.add_color_stop_rgba(0,*H(a)); g.add_color_stop_rgba(1,*H(b)); c.set_source(g); c.fill_preserve(); c.set_source_rgba(1,1,1,.35); c.set_line_width(1.5); c.stroke()
def yk(c,x,y,w,h,r): c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def link(c):
    kare(c,'#2fc3e8','#1257a8'); c.set_source_rgb(1,1,1); yk(c,12,16,17,31,3.5); c.fill(); c.set_source_rgba(*H('#17528f')); c.rectangle(14.5,20,12,21); c.fill(); c.arc(20.5,44,1.4,0,7); c.fill()
    c.set_source_rgb(1,1,1); yk(c,35,20,19,16,2.5); c.fill(); c.set_source_rgba(*H('#17528f')); c.rectangle(37.5,22.5,14,11); c.fill(); c.set_source_rgb(1,1,1); c.rectangle(41,37,7,4); c.fill(); c.rectangle(37.5,41,14,2.5); c.fill()
    c.set_source_rgba(*H('#ffe066')); c.set_line_width(2.6); c.set_line_cap(1); c.move_to(26,12); c.curve_to(31,8,37,8,42,13); c.stroke(); c.move_to(43.5,8.5); c.line_to(43.8,15); c.line_to(37.2,14); c.close_path(); c.fill()
def exe(c):
    kare(c,'#8a7bf0','#3f2fa0'); c.set_source_rgb(1,1,1); yk(c,12,15,40,32,3.5); c.fill(); g=cairo.LinearGradient(0,15,0,23); g.add_color_stop_rgba(0,*H('#7fc4ff')); g.add_color_stop_rgba(1,*H('#3a86d6')); c.set_source(g); c.rectangle(13.5,16.5,37,6.5); c.fill()
    c.set_source_rgb(1,1,1); [ (c.arc(x,19.8,1.5,0,7), c.fill()) for x in (40,44,48)]; c.set_source_rgba(*H('#2faa5c')); c.arc(32,35.2,8.6,0,7); c.fill(); c.set_source_rgb(1,1,1); c.move_to(29.3,30.6); c.line_to(37,35.2); c.line_to(29.3,39.8); c.close_path(); c.fill(); c.rectangle(18,50,28,2.6); c.set_source_rgba(1,1,1,.6); c.fill()
def kol(c):
    kare(c,'#ff7a59','#a3246e'); c.set_source_rgb(1,1,1); c.move_to(20,21); c.curve_to(25,19,39,19,44,21); c.curve_to(52,24,56,42,52,46); c.curve_to(48,49,43,41,40,39); c.line_to(24,39); c.curve_to(21,41,16,49,12,46); c.curve_to(8,42,12,24,20,21); c.close_path(); c.fill()
    c.set_source_rgba(*H('#7a2a62')); c.rectangle(18.6,27.4,8.4,2.6); c.fill(); c.rectangle(21.5,24.5,2.6,8.4); c.fill()
    for x,y,r in ((41,25,'#3bb273'),(45,29,'#e15554'),(41,33,'#4d9de0'),(37,29,'#e1bc29')): c.set_source_rgba(*H(r)); c.arc(x,y,1.9,0,7); c.fill()
for ad,f in (('fatem-link',link),('fatem-exe',exe),('fatem-kol',kol)):
    for b in (16,24,32,48,64,128):
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,b,b); c=cairo.Context(s); c.scale(b/64,b/64); f(c); d=f'{K}{b}x{b}/apps'; os.makedirs(d,exist_ok=True); s.write_to_png(f'{d}/{ad}.png')
def koltuk(c):
    kare(c,'#2b5fc4','#14285c'); c.set_source_rgba(*H('#ffd58a')); yk(c,14,14,36,22,4); c.fill(); c.set_source_rgba(*H('#17305f')); yk(c,17,17,30,16,2); c.fill(); c.set_source_rgb(1,1,1); c.move_to(28.5,20.5); c.line_to(36.5,25); c.line_to(28.5,29.5); c.close_path(); c.fill()
    c.set_source_rgb(1,1,1); yk(c,12,41,8,11,3.5); c.fill(); yk(c,44,41,8,11,3.5); c.fill(); yk(c,18,40,28,8,3); c.fill(); c.set_source_rgba(1,1,1,.8); c.rectangle(18,47,28,5); c.fill()
for b in (16,24,32,48,64,128): s=cairo.ImageSurface(cairo.FORMAT_ARGB32,b,b); c=cairo.Context(s); c.scale(b/64,b/64); koltuk(c); s.write_to_png(f'{K}{b}x{b}/apps/fatem-koltuk.png')
