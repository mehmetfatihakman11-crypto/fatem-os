# ov12 kaynaklarını tr_() ile çevrilebilir hâle getirir. python3 cevir.py [liste]
import ast,re,sys,json,os
O='/home/claude/fatem/ov12/usr/'; G=['bin/fatem-shell','bin/fatem-control','bin/fatem-guncelle','bin/fatem-magaza','bin/fatem-kilit','bin/fatem-yilan','bin/fatem-cmd','lib/fatem/cmd.py','lib/fatem/bios.py']
HAM=['bin/fatem-ilk','bin/fatem-asistan','bin/fatem-oyun','lib/fatem/anla.py','lib/fatem/parola-sor','lib/fatem/kablosuz.py','bin/fatem-wifi','bin/fatem-gaming','bin/fatem-kalkan','bin/fatem-kamera','bin/fatem-kod','lib/fatem/sescihaz.py','lib/fatem/ayarlar.py','bin/fatem-exe','bin/fatem-link','bin/fatem-kol','bin/fatem-koltuk','bin/fatem-kur','lib/fatem/oyunlar.py']
DIS=re.compile(r'org\.|font:|standard::|<node|Open Sans|/usr/|\.desktop|_NET|/fatem|\\d|\$\{|^/[A-Za-z]|^  ~|%\w%|\(\?')
YOK={'kaldır','güncelle','yardım','Gtk','Gdk','Wnck','GdkX11','PangoCairo','Vte','Notify','Delete','Return','KP_Enter','BackSpace','Escape','Network','Game','Graphics','AudioVideo','Audio','Video','Office','Development','Utility','TextEditor','Settings','System','MemAvailable','MemTotal','NotificationClosed','ActionInvoked','CloseNotification','GetCapabilities','Packages','Up','Down','Left','Right','Yeni.bat','ı','Linux ','çöp:','FATEM','Evet/','Masaüstü/','Komut İstemi/'}
def aday(v): return isinstance(v,str) and len(v)<420 and v not in YOK and not DIS.search(v) and (re.search(r'[A-ZÇĞİÖŞÜ]?[a-zçğıöşü]{2,}',v) and (re.search('[çğışöüİĞÇŞÖÜ]',v) or re.search(r'(^|[ >•◂▸\n])[A-ZÇĞİÖŞÜ][a-zçğıöşü]+',v)))
def dolas(f):
    s=open(O+f).read(); t=ast.parse(s); atla=set(); r=[]
    for n in ast.walk(t):
        if isinstance(n,ast.JoinedStr):
            for x in ast.walk(n):
                if x is not n: atla.add(id(x))
        if isinstance(n,ast.Call) and getattr(n.func,'id','')=='tr_': atla.add(id(n.args[0]))
        if isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant): atla.add(id(n.value))
        if isinstance(n,ast.Dict) and f.endswith('bios.py'):
            for k in n.keys: atla.add(id(k))
    for n in ast.walk(t):
        if id(n) in atla: continue
        if isinstance(n,ast.JoinedStr):
            v=''.join(x.value if isinstance(x,ast.Constant) else '{}' for x in n.values)
            if aday(v): r.append((n,v,True))
        elif isinstance(n,ast.Constant) and aday(n.value): r.append((n,n.value,False))
    return s,r
def tr_ler(f):
    t=ast.parse(open(O+f).read()); return [n.args[0].value for n in ast.walk(t) if isinstance(n,ast.Call) and getattr(n.func,'id','')=='tr_' and n.args and isinstance(n.args[0],ast.Constant)]
def hepsi():
    d={}
    for f in G: d[f]=list(dict.fromkeys(v for _,v,_ in dolas(f)[1]))
    for f in HAM: d[f]=list(dict.fromkeys(tr_ler(f)))
    return d
if __name__=='__main__' and sys.argv[1:]==['liste']:
    g=set()
    for f,l in hepsi().items():
        l=[x for x in l if x not in g]; g|=set(l); print('==',f,len(l)); print(' ¦ '.join(x.replace('\n','\\n') for x in l))
    print(len(g))
