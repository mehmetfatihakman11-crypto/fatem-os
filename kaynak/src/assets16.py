# 1.6: açılış menüsü resmi, VirtualBox logosu, karşılama renkleri ve yeni açılış sesleri
import numpy as np, wave, colorsys, os
from PIL import Image
G='/home/claude/fatem/'; src=open(G+'src/assets.py').read(); L=src.split('\n')
ilk=next(i for i,l in enumerate(L) if l.startswith('# GRUB:')); tan=[]          # yalnızca tanımları al
import ast
t=ast.parse(src); K='\n'.join(ast.get_source_segment(src,n) for n in t.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef)) or isinstance(n,ast.Assign) and getattr(n.targets[0],'id','').isupper() and len(n.targets[0].id)>1).replace("/home/claude/fatem/ov'","/home/claude/fatem/ov12'")
E={'O':'/home/claude/fatem/ov12'}; exec(K,E)
b=[n for n in t.body if n.lineno>ilk]; exec('\n'.join(ast.get_source_segment(src,n) for n in b if n.end_lineno<=ilk+7),E); exec('\n'.join(ast.get_source_segment(src,n) for n in b if ilk+9<n.lineno<=ilk+13),E)
S=G+'ov12/usr/share/fatem/'; im=next(p for p in (G+'ov12/usr/share/icons/hicolor/128x128/apps/fatem.png',G+'root/usr/share/icons/hicolor/128x128/apps/fatem.png') if os.path.exists(p)); a=np.asarray(Image.open(im).convert('RGBA')).astype(float)
hsv=np.asarray(Image.open(im).convert('RGB').convert('HSV')).copy()
for ad,h,d in (('neon',205,1.0),('altin',28,1.15),('zumrut',112,.95)):
    q=hsv.copy(); q[...,0]=h; q[...,2]=np.clip(q[...,2]*d,0,255); r=np.dstack([np.asarray(Image.fromarray(q,'HSV').convert('RGB')),a[...,3].astype(np.uint8)]); Image.fromarray(r,'RGBA').save(S+f'logo-{ad}.png')
sr=32000
def yaz(ad,m): m=(m/np.abs(m).max()*.62*32767).astype('<i2'); w=wave.open(S+ad,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(m.tobytes()); w.close()
def nota(n,bas,f,sure,fn): t=np.arange(int(sr*sure))/sr; i=int(sr*bas); y=fn(2*np.pi*f*t,t); n[i:i+len(y)]+=y[:len(n)-i]
n=np.zeros(int(sr*1.6))                                                       # retro: kare dalga
for i,f in enumerate((523.25,659.25,783.99,1046.5,783.99,1046.5)): nota(n,i*.12,f,.13 if i<5 else .7,lambda p,t:np.sign(np.sin(p))*np.exp(-t*(3 if i==5 else 5))*np.clip(t*400,0,1))
yaz('acilis-retro.wav',n)
n=np.zeros(int(sr*3.6))                                                       # sakin: yumuşak akor
for i,f in enumerate((261.63,329.63,392.0,493.88,587.33)): nota(n,i*.22,f,3.6-i*.22,lambda p,t:(np.sin(p)+.3*np.sin(2*p))*np.clip(t*5,0,1)*np.exp(-t*1.3))
n*=np.clip((3.6-np.arange(len(n))/sr)*2,0,1); yaz('acilis-sakin.wav',n)
