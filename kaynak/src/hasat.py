import gettext,os,json,re,sys,collections
sys.path.insert(0,'/home/claude/fatem/cik12/usr/lib/fatem'); import diller
M='/home/claude/dil/mo/usr/share/locale-langpack/'; R='/home/claude/fatem/root/usr/share/locale/'
en=json.load(open('/home/claude/fatem/cik12/usr/share/fatem/dil/en.json'))
ONC=['gnome-shell','gnome-control-center-2.0','gnome-session-46','gtk30','gtk40','nautilus','gnome-initial-setup','gnome-software','gnome-terminal','gnome-system-monitor','indicator-session','indicator-sound','update-manager','gnome-calculator','gedit','gnome-screenshot','ubiquity-debconf','unity','xfce4-panel','xfdesktop','thunar','xfwm4','xfce4-settings']
# eş anlamlı İngilizce kaynaklar
ES={'Shut down':['Power Off','Shut Down','Shutdown','_Shut Down'],'Restart':['Restart','_Restart','Reboot'],'Recycle Bin':['Trash','Rubbish Bin'],'Command Prompt':['Terminal'],'Control Panel':['Settings','System Settings','Control Center'],'Start':['Menu','Applications','Start'],'Start ':['Start'],'▸  All Programs':['All Applications','Show Applications','Applications'],'Programs':['Applications'],'◂  Back':['Back','Go Back','_Back'],'Search programs and files':['Type to search','Search…','Search...','Search'],'My Documents':['Documents'],'Task Manager':['System Monitor','Task Manager'],'Personalize':['Appearance','Preferences'],'Personalization':['Appearance','Personalization'],'Empty Recycle Bin':['Empty Trash','_Empty Trash','Empty Trash…'],'Properties':['Properties','_Properties'],'Refresh':['Refresh','Reload','_Reload'],'New folder':['New Folder','Create Folder','Untitled Folder'],'Date and time settings':['Date and Time Settings','Date & Time Settings','Date & Time'],'Date and Time':['Date & Time','Date and Time'],'Date and time':['Date & Time','Date and Time'],'Network settings':['Network Settings','Network Preferences','Network'],'Show desktop':['Show Desktop','Show desktop','Hide all normal windows'],'Screen resolution':['Resolution','Screen Resolution'],'Network and internet':['Network'],'Volume':['Volume','Sound Volume','Output Volume'],'Wrong password.':['Sorry, that didn’t work. Please try again.','Sorry, that didn\'t work. Please try again.','Incorrect password','Wrong password','Authentication failure'],'Current password':['Current Password','_Current Password'],'New password':['New Password','_New Password'],'New password (again)':['Verify New Password','Confirm New Password','_Confirm New Password','_Verify New Password','Confirm Password'],'Password (again)':['Confirm Password','_Confirm password','Verify Password','Verify New Password'],'Change password':['Change Password','Ch_ange','Change password'],'Your name':['Full Name','Name','_Full Name'],'Finish':['Finish','Done','_Finish'],'Time zone':['Time Zone','Time _Zone'],'User':['User','Users','User Accounts'],'Unpin from taskbar':['Remove from Favorites','Unpin'],'Pin to taskbar':['Add to Favorites','Pin to Dash','Pin'],'Close window':['Close Window','Close'],'Close all windows':['Close All Windows','Quit','Close All'],'Rename':['Rename','_Rename','Rename…','Re_name…','Rena_me…'],'Download':['Download','Install','_Download'],'Remove':['Remove','Uninstall','_Remove'],'Lock':['Lock','Lock Screen','Lock screen'],'Lock now':['Lock Screen','Lock screen','Lock'],'Restart now':['Restart','_Restart Now','Restart Now'],'Sound':['Sound'],'Sound & Video':['Sound & Video'],'Processor':['Processor','CPU'],'Computer name':['Device Name','Computer Name','Computer name'],'Memory (RAM)':['Memory'],'Status':['Status'],'IP address':['IP Address','IPv4 Address'],'System type':['OS Type','System Type'],'Notepad':['Text Editor'],'File Explorer':['Files','File Manager','Nautilus'],'Internet':['Internet','Web'],'Game over':['Game Over!','Game Over','Game over'],'Paused':['Paused','Game Paused'],'Play':['Play','_Play','New Game'],'Snake':['Nibbles','Snake'],'Mines':['Mines','GNOME Mines'],'Solitaire':['AisleRiot Solitaire','Solitaire'],'Preparing...':['Preparing…','Preparing...','Please wait…','Please wait','Please wait...'],'New version available':['Software Updates Available','Update Available','Updates Available','Software Update Available','Updates available'],'You have the latest version.':['Up to Date','Up to date','Your system is up to date','The software on this computer is up to date.','System Up to Date'],'Checking for updates...':['Checking for updates…','Checking for Updates…','Checking for updates...','Checking for updates'],'What\'s new in this version':['What’s New','What\'s New','Release Notes','Version History'],'Download and install update':['Install Updates','Update','Download','Install Updates','_Install Updates','Update'],'Language and Keyboard':['Region & Language','Language & Region','Language'],'Language and keyboard':['Region & Language','Language & Region','Language'],'Search languages':['Search languages','Search'],'Notifications':['Notifications'],'Wallpaper':['Background','Wallpaper','Backgrounds'],'Display':['Displays','Display'],'Text Document':['Text Document','Plain Text','plain text document','Document'],'Welcome':['Welcome','Welcome!'],'Choose a picture':['Select a file','Select Image','Choose a picture','Select'],'Not connected':['Not connected','Disconnected'],'Connected':['Connected'],'Open command window here':['Open in Terminal','Open in T_erminal','Open Terminal'],'Game Center':['Games'],'Reminder':['Reminder','Reminders','Alarm'],'Help':['Help','_Help'],'Restore':['Restore','_Restore','Reset'],'Installed':['Installed'],'Calculator':['Calculator'],'Command Prompt ':['Terminal'],'Screen Resolution':['Resolution'],'OK':['OK','_OK'],'Cancel':['Cancel','_Cancel'],'Yes':['Yes','_Yes'],'No':['No','_No'],'Gadgets':['Tools','Utilities','Widgets'],'Update programs':['Update All','Install Updates'],'FATEM is locked':['Locked'],'Failed.':['Failed','failed'],'Saved.':['Saved','saved'],'Try again':['Try Again']}
OZEL={'Processor and memory':('Processor','Memory'),'FATEM Store':None}
nor=lambda s: re.sub(r'\s*\(_\w\)','',s).replace('_','').rstrip('.…:').strip().casefold()
def kaynak(k):
    b=k.replace('@','_').split('_')[0]; l=[k,b] if k not in ('nb',) else ['nb']
    return [x for x in dict.fromkeys({'zh_HK':['zh_HK','zh_TW'],'sr@latin':['sr@latin','sr@Latn'],'de_AT':['de'],'de_CH':['de'],'es_MX':['es'],'fr_CA':['fr'],'nl_BE':['nl'],'en':['en']}.get(k,l)) if os.path.isdir(M+x)]
son={}
for k in diller.D:
    if k in ('tr','en'): continue
    ix=collections.defaultdict(list)
    for sira,x in enumerate(kaynak(k)):
        for kok in (M,R):
            q=kok+x+'/LC_MESSAGES/'
            if not os.path.isdir(q): continue
            for f in os.listdir(q):
                if not f.endswith('.mo'): continue
                try: c=gettext.GNUTranslations(open(q+f,'rb'))._catalog
                except Exception: continue
                d=f[:-3]; p=ONC.index(d) if d in ONC else 60
                if re.match('gimp|git|gcc|gdb|binutils|bfd|ld$|kde|desktop_kde|bison|aptitude|gnucash|inkscape',d): p=200
                for a,b in c.items():
                    if isinstance(a,tuple) or not isinstance(b,str) or not b or not a or len(a)>90: continue
                    a=a.split('\x04')[-1]; ix[a].append((sira*300+p,b)); n=nor(a)
                    if n!=a: ix['~'+n].append((sira*300+p+20,b))
    def bul(e):
        for c in ES.get(e,[])+[e]:
            for a in (c,'~'+nor(c)):
                if ix.get(a):
                    l=sorted(ix[a]); en_iyi=l[0][0]; say=collections.Counter(b for p,b in l if p<=en_iyi+25); b=say.most_common(1)[0][0]
                    b=re.sub(r'\s*\(_?[A-Za-z]\)$','',b); b=re.sub(r'(?<!_)_(?!_)','',b).strip()
                    if '%' in b or '{' in b or '\n' in b or '<' in b: continue
                    if not e.rstrip().endswith(('.',':','…')): b=b.rstrip('.…:。').strip()
                    return b
    o={}
    for t,e in en.items():
        if '{}' in e or len(e)>70 or '\n' in e: continue
        b=bul(e.strip('▸◂ ')) if e[:1] in '▸◂' else bul(e)
        if e=='▸  All Programs': b=bul('▸  All Programs')
        if b and (b!=e or k.startswith('en_')): o[t]=(e[:3]+b) if e[:1] in '▸◂' else b
    son[k]=o
el=json.load(open('/home/claude/fatem/src/dil/elle.json')); kk=el.pop('_k')
assert all(x in en for x in kk),[x for x in kk if x not in en]
for k,v in el.items():
    assert len(v)==len(kk),(k,len(v))
    for h in ([k] if k in son else []): son[h].update(dict(zip(kk,v)))
BASE={x.replace('@','_').split('_')[0] for x in son}
D='/home/claude/fatem/cik12/usr/share/fatem/dil/'
for k,v in son.items():
    b=k.replace('@','_').split('_')[0]
    if b!=k and b in son: v={a:c for a,c in v.items() if son[b].get(a)!=c}
    json.dump(v,open(D+k+'.json','w'),ensure_ascii=False)
json.dump(son,open('/tmp/hasat.json','w'),ensure_ascii=False); print(sorted(((len(v),k) for k,v in son.items())))
for k in ('de','es','ar','ja','ru','pt_BR','zh_CN','hi','sr@latin','kab'): print(k,[son[k].get(x) for x in ('Başlat','▸  Tüm Programlar','Kapat','Yeniden başlat','Geri Dönüşüm Kutusu','Denetim Masası','Bilgisayar','Kilitle','Parola yanlış.','Hoş geldiniz','Ayarlar','Yeni klasör','Program Yöneticisi','Görev Yöneticisi','Komut İstemi','Ara','Oyunlar','Güncellemeyi indir ve kur','En yeni sürümü kullanıyorsun.')])

AD={'fatem-asistan':'FATEM Asistan','fatem-oyun':'Oyun Merkezi','fatem-cmd':'Komut İstemi','fatem-control':'Denetim Masası','fatem-magaza':'FATEM Mağaza','fatem-internet':'İnternet','fatem-kur':"FATEM OS'u Diske Kur",'fatem-yilan':'Yılan','fatem-guncelle':'FATEM Update','thunar':'Dosya Gezgini','galculator':'Hesap Makinesi','org.xfce.mousepad':'Not Defteri','xfce4-taskmanager':'Görev Yöneticisi','mtpaint':'Paint'}
U='/home/claude/fatem/cik12/usr/share/applications/'
def yerler(k): return {'zh_CN':'zh_CN','zh_TW':'zh_TW','zh_HK':'zh_HK'}.get(k,k)
for f,t in AD.items():
    p=U+f+'.desktop'; g=p if os.path.exists(p) else '/home/claude/fatem/root/usr/share/applications/'+f+'.desktop'; l=[x for x in open(g).read().splitlines() if not re.match(r'Name(\[|=)',x) or 0]; i=l.index('[Desktop Entry]')+1
    l[i:i]=['Name='+en.get(t,t),'Name[tr]='+t]+[f'Name[{yerler(k)}]={v[t]}' for k,v in son.items() if v.get(t) and v[t]!=en.get(t)]; L_='/home/claude/fatem/cik12/usr/local/share/applications/'; os.makedirs(L_,exist_ok=True); p=p if f.startswith('fatem') else L_+f+'.desktop'; open(p,'w').write('\n'.join(l)+'\n')

for f in ('org.xfce.mousepad-settings','thunar-bulk-rename','thunar-settings'): open(L_+f+'.desktop','w').write('[Desktop Entry]\nType=Application\nName='+f+'\nExec=true\nNoDisplay=true\n')
