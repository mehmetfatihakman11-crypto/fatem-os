import ast,sys,json,os,shutil
sys.path.insert(0,'/home/claude/fatem/src'); import cevir
K='/home/claude/fatem/ov12'; H='/home/claude/fatem/cik12'
en={}
for l in open('/home/claude/fatem/src/dil/en.txt').read().splitlines():
    a,_,b=l.partition('|'); en[a.replace('\\n','\n')]=b.replace('\\n','\n')
shutil.rmtree(H,True); shutil.copytree(K,H,symlinks=True)
for f in cevir.G:
    s=open(K+'/usr/'+f).read(); t=ast.parse(s); L=s.encode().split(b'\n'); bas=[0]
    for x in L: bas.append(bas[-1]+len(x)+1)
    B=s.encode(); yer=lambda n:(bas[n.lineno-1]+n.col_offset,bas[n.end_lineno-1]+n.end_col_offset); atla=set(); d=[]
    for n in ast.walk(t):
        if isinstance(n,ast.Call) and getattr(n.func,'id','')=='tr_': atla|={id(x) for x in ast.walk(n.args[0])}
        if isinstance(n,ast.JoinedStr): atla|={id(x) for x in ast.walk(n) if x is not n and isinstance(x,ast.Constant) and x in n.values}
        if isinstance(n,ast.Dict): atla|={id(k) for k in n.keys}
        if isinstance(n,ast.FormattedValue) and n.format_spec: atla|={id(x) for x in ast.walk(n.format_spec)}
    if f.endswith('bios.py'):
        for n in ast.walk(t):
            if isinstance(n,ast.Constant) and n.value in ('Otomatik','Dile göre'): atla.add(id(n))
    for n in ast.walk(t):
        if id(n) in atla: continue
        if isinstance(n,ast.JoinedStr):
            v=''.join(x.value if isinstance(x,ast.Constant) else '{}' for x in n.values)
            if v in en and any(isinstance(x,ast.FormattedValue) for x in n.values):
                p=[]
                for x in n.values:
                    if isinstance(x,ast.FormattedValue):
                        e=ast.unparse(x.value)
                        if x.format_spec or x.conversion!=-1: p.append('f'+repr('{'+'§'+('!'+chr(x.conversion) if x.conversion!=-1 else '')+(':'+''.join(q.value if isinstance(q,ast.Constant) else '{'+ast.unparse(q.value)+'}' for q in x.format_spec.values) if x.format_spec else '')+'}').replace('§','('+e+')') if "'" not in e and '"' not in e else 'format('+e+', '+repr(''.join(q.value for q in x.format_spec.values))+')')
                        else: p.append(e)
                d.append((*yer(n),'tr_(%r).format(%s)'%(v,', '.join(p))))
        elif isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value in en: d.append((*yer(n),'tr_(%r)'%n.value))
    d.sort(reverse=True); son=len(B)+1
    for a,b,y in d:
        if b>son: continue      # iç içe olanı atla
        B=B[:a]+y.encode()+B[b:]; son=a
    s=B.decode()
    if 'import tr_' not in s:
        i='import katalog, ortak\n' if f.endswith('cmd.py') else None
        if f.endswith('bios.py'): s=s.replace("D = '/var/lib/fatem/bios.json'","sys.path.insert(0, '/usr/lib/fatem'); import dil; dil.KOD in ('tr', 'en') or dil.yukle('en'); from dil import tr_\nD = '/var/lib/fatem/bios.json'",1)
        elif f=='bin/fatem-yilan': s=s.replace('import gi, random, json, os\n','import gi, random, json, os, sys\nsys.path.insert(0, "/usr/lib/fatem")\nfrom dil import tr_\n',1)
        elif f=='bin/fatem-cmd': s=s.replace('import gi, sys, os\n','import gi, sys, os\nsys.path.insert(0, "/usr/lib/fatem")\nfrom dil import tr_\n',1)
        else:
            i=s.index('\n',s.index('sys.path.insert(0,'))+1; s=s[:i]+'from dil import tr_\n'+s[i:]
    ast.parse(s); compile(s,f,'exec'); assert 'import tr_' in s,f; open(H+'/usr/'+f,'w').write(s); print(f,len(d))
# katalog bilgisi gösterim yerinde çevrilir
for f in ('bin/fatem-magaza','lib/fatem/cmd.py'):
    p=H+'/usr/'+f; s=open(p).read(); s=s.replace("p.get('bilgi', ''), xalign","tr_(p.get('bilgi', '')), xalign").replace("p['bilgi']}","tr_(p['bilgi'])}"); compile(s,f,'exec'); open(p,'w').write(s)
os.makedirs(H+'/usr/share/fatem/dil',exist_ok=True); json.dump(en,open(H+'/usr/share/fatem/dil/en.json','w'),ensure_ascii=False)
