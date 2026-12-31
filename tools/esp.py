"""Builds HatMan.esp from scratch: every record, the ward cell, its navmesh, and the script links."""
import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys,struct,json,os,math,pickle,io,contextlib;sys.path.insert(0,ROOT+'/tools')
from fk import FK
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):from content import MSG,TERM,APPT,NOTE,LOAD,OBJ
from espread import read
IDF=ROOT+'/tools/formids.json';IDS=json.load(open(IDF)) if os.path.exists(IDF) else {};OUT=ROOT+'/mod/HatMan.esp'
P=struct.pack
def F(name):
    if name not in IDS:IDS[name]=max(IDS.values(),default=0x7FF)+1
    return 0x01000000|IDS[name]
def X(t,n):return FK[(t,n)]
z=lambda s:s.encode('cp1252')+b'\0'
def S(t,d):
    t=t.encode('latin1') if isinstance(t,str) else t
    return (b'XXXX'+P('<HI',4,len(d))+t+b'\0\0'+d) if len(d)>65535 else t+P('<H',len(d))+d
u32=lambda v:P('<I',v&0xFFFFFFFF);f32=lambda v:P('<f',v)
G={};COUNT=[0]
def rec(t,fid,body,fl=0):COUNT[0]+=1;return t.encode()+P('<IIIIHH',len(body),fl,fid,0,131,0)+body
def add(t,name,body,fl=0):G.setdefault(t,[]).append(rec(t,F(name),S('EDID',z(name))+body,fl));return F(name)
def grp(label,k,body):COUNT[0]+=1;return b'GRUP'+P('<I',24+len(body))+label+P('<III',k,0,0)+body
ob=lambda *a:S('OBND',P('<6h',*a));MD=lambda f:S('MODL',z('HatMan\\'+f+'.nif'))
# ---------- script links ----------
class O(int):pass
def prop(n,v):
    h=P('<H',len(n))+n.encode()
    obj=lambda i,a=-1:P('<HhI',0,a,i)
    if isinstance(v,O):return h+b'\1\1'+obj(v)
    if isinstance(v,bool):return h+b'\5\1'+P('<B',v)
    if isinstance(v,int):return h+b'\3\1'+P('<i',v)
    if isinstance(v,float):return h+b'\4\1'+P('<f',v)
    if isinstance(v,list):return h+b'\x0b\1'+P('<I',len(v))+b''.join(obj(x) for x in v)
    raise TypeError(n,v)
def script(n,ps):return P('<H',len(n))+n.encode()+b'\0'+P('<H',len(ps))+b''.join(prop(k,v) for k,v in ps.items())
def vmad(*sc):return P('<hhH',6,2,len(sc))+b''.join(sc)
Q=O(F('HatMan_Main'))
# ---------- sounds ----------
def snd(k,wavs,loop=0,pri=128,var=0,som=0x0D78B8):
    n='HatMan_Snd'+k
    add('SNDR',n+'_SD',S('CNAM',u32(0x1EEF540A))+S('GNAM',u32(0x0172A1))+b''.join(S('ANAM',z('Data\\Sound\\FX\\HatMan\\%s.wav'%w)) for w in wavs)+S('ONAM',u32(som))+S('LNAM',bytes([0,8 if loop else 0,0,0]))+S('BNAM',P('<bbBBH',0,var,pri,0,0)))
    add('SOUN',n,ob(0,0,0,0,0,0)+S('SDSC',u32(F(n+'_SD'))))
for a in(('Arrive',['hm_arrive']),('Catch',['hm_catch']),('Whisper',['hm_whisper01','hm_whisper02']),('Haunt',['hm_haunt_lp'],1),('Step',['hm_step'],0,128,6,X('SoundOutputModel','SOMMono02000')),('Leave',['hm_leave']),('Hum',['hm_hum'],0,128,0,X('SoundOutputModel','SOMMono02000'))):snd(*a)
# ---------- settings ----------
for n,v in(('Threshold',5),('HoursPerDose',6),('HauntHours',12),('AllyChance',12),('Doses',0)):add('GLOB','HatMan_'+n,S('FNAM',b'f')+S('FLTV',f32(v)))
# ---------- him ----------
def acti(n,mesh,b,text=None,full=None,sc=None):add('ACTI',n,(S('VMAD',vmad(sc)) if sc else b'')+ob(*b)+(S('FULL',z(full)) if full else b'')+MD(mesh)+S('PNAM',bytes.fromhex('cc4c3300'))+(S('ATTX',z(text)) if text else b'')+S('FNAM',P('<H',0)))
him=(-70,-60,0,70,60,225)
for k in('Watch','Tilt','Reach','Loom','Tip'):acti('HatMan_'+k,'hatman_'+k.lower(),him)
door=(-60,-14,0,60,14,160)
acti('HatMan_ClinicDoor','clinicdoor',door,'Go In','Quiet Night Study',script('HatMan_Touch',dict(HatMan=Q,iWhat=1)))
acti('HatMan_ExitDoor','clinicdoor',door,'Go Home','The Way Out',script('HatMan_Touch',dict(HatMan=Q,iWhat=0)))
acti('HatMan_Spoonful','spoonful',(-10,-6,0,10,6,8),'Take','The Last Spoonful',script('HatMan_Touch',dict(HatMan=Q,iWhat=2)))
# ---------- lights ----------
KIND=dict(cold=((168,196,214),1.55,0,0,0),warm=((255,168,92),1.7,8,.35,.12),pink=((255,142,168),1.6,0,0,0))
def light(n,rad,kind,fade=None):
    c,fd,fl,per,amp=KIND[kind];add('LIGH',n,ob(-9,-9,-9,9,9,9)+S('DATA',P('<iI4BI',-1,rad,*c,0,fl)+P('<ff f fff fff fIf',1.,90.,1.,per,amp,0.,0.,1.,1.,0.,0,0.))+S('FNAM',f32(fade or fd)))
light('HatMan_ColdLight',300,'cold',1.9)
# ---------- syrup, hat, tapes, notes ----------
add('ALCH','HatMan_Syrup',ob(-4,-4,0,4,4,15)+S('PTRN',u32(X('Transform','MiscBottle')))+S('FULL',z('Hush-a-Bye'))+S('KSIZ',u32(2))+S('KWDA',u32(X('Keyword','ObjectTypeChem'))+u32(X('Keyword','VendorItemChems')))+MD('syrup')+S('DESC',z("Children's cough syrup. One teaspoon."))+S('DATA',f32(.25))+S('ENIT',P('<iIIfI',15,0x10001,0,0.,X('SoundDescriptor','NPCHumanDrinkGeneric')))+S('EFID',u32(X('MagicEffect','RestoreHealthFood')))+S('EFIT',P('<fII',10.,0,0)),1<<29)
add('FLST','HatMan_DoseList',S('LNAM',u32(F('HatMan_Syrup'))))
add('FLST','HatMan_Enemies',b''.join(S('LNAM',u32(X('Keyword',k))) for k in('ActorTypeNPC','ActorTypeHuman','ActorTypeFeralGhoul','ActorTypeSuperMutant','ActorTypeSynth','ActorTypeRobot','ActorTypeCreature','ActorTypeAnimal','ActorTypeMirelurk','ActorTypeDeathclaw')))
comps=sorted([(X('Component','c_Antiseptic'),2),(X('Component','c_Glass'),1),(X('Ingestible','HubFlower'),1)])
add('COBJ','HatMan_co_Syrup',S('FVPA',b''.join(P('<II',*c) for c in comps))+S('DESC',z(''))+S('CNAM',u32(F('HatMan_Syrup')))+S('BNAM',u32(X('Keyword','WorkbenchChemlab')))+S('FNAM',u32(X('Keyword','RecipeHealing')))+S('INTV',P('<HH',2,0)))
add('ARMA','HatMan_AA_HisHat',S('BOD2',u32(1))+S('RNAM',u32(0x13746))+S('DNAM',bytes.fromhex('000000000200001700000000'))+S('MOD2',z('HatMan\\hishat.nif'))+S('MOD3',z('HatMan\\hishat.nif'))+b''.join(S('MODL',bytes.fromhex(h)) for h in('b6af0e00','65bd1000','098d0e00')))
add('ARMO','HatMan_HisHat',ob(-16,-19,0,16,19,17)+S('PTRN',u32(X('Transform','ArmorHatLarge')))+S('FULL',z('His Hat'))+S('EITM',u32(X('ObjectEffect','EnchClothingCharisma2')))+S('MOD2',z('HatMan\\hishat_go.nif'))+S('BOD2',u32(1))+S('RNAM',u32(0x13746))+S('KSIZ',u32(1))+S('KWDA',u32(X('Keyword','ArmorTypeHat')))+S('DESC',z('It is a good hat.'))+S('INDX',P('<H',0))+S('MODL',u32(F('HatMan_AA_HisHat')))+S('DATA',P('<IfI',46,.5,0))+S('FNAM',P('<HHB3x',4,0,0)))
def term(n,t,sc=None):
    full,head,wel,items=t;b=(S('VMAD',vmad(sc)) if sc else b'')+S('OBND',bytes.fromhex('ecffe8ff3700140013005d00'))+S('NAM0',z(head))+S('WNAM',z(wel))+S('MODL',z('Furniture\\Terminals\\TerminalDesk01.nif'))+S('KSIZ',u32(3))+S('KWDA',b''.join(u32(k) for k in(0xA56D7,0x6D5BB,0x286E6)))+S('PNAM',bytes.fromhex('cc4c3300'))+S('FNAM',b'\0\0')+S('MNAM',bytes.fromhex('01000040'))+S('WBDT',b'\0')+S('SNAM',bytes.fromhex('00000000000074c2000000000000000000000000ffffffff'))+S('FULL',z(full))+S('BSIZ',u32(0))+S('ISIZ',u32(len(items)))
    for i,(h,body) in enumerate(items,1):b+=S('ITXT',z('['+h+']'))+S('RNAM',z(''))+S('ANAM',b'\x08')+S('ITID',P('<H',i))+S('UNAM',z(body))
    add('TERM',n,b)
for k in('TermDesk','TermNurse','TermDoctor'):term('HatMan_'+k,TERM[k])
term('HatMan_TermFollow',TERM['TermFollow'],script('HatMan_FollowTerminal',dict(HatMan=Q)))
term('HatMan_TermAppt',APPT,script('HatMan_ApptTerminal',dict(HatMan=Q,HatMan_Threshold=O(F('HatMan_Threshold')))))
def tape(n,full,t):add('NOTE',n,ob(-5,-4,0,5,4,2)+S('PTRN',u32(0x995A5))+S('FULL',z(full))+S('MODL',z('Props\\Holotape_Prop.nif'))+S('YNAM',u32(0xBBFA8))+S('ZNAM',u32(0xBBFA9))+S('DNAM',b'\3')+S('DATA',P('<If',0,0.))+S('SNAM',u32(F(t))))
tape('HatMan_TapeAppt','Appointment Reminder: No. 19','HatMan_TermAppt');tape('HatMan_TapeFollow','Follow-Up: No. 19','HatMan_TermFollow')
for k,(full,text) in NOTE.items():add('BOOK','HatMan_'+k,ob(-6,-7,0,6,7,1)+S('PTRN',u32(0x1CF026))+S('FULL',z(full))+MD('clipboard')+S('DESC',z(text))+S('DATA',P('<If',0,.1))+S('DNAM',bytes(13))+S('INAM',u32(0x140D7D)))
for k,(t,box,bt,ti) in MSG.items():add('MESG','HatMan_Msg'+k,S('DESC',z(t))+(S('FULL',z(ti)) if ti else b'')+S('INAM',u32(0))+S('DNAM',u32(1 if box else 0))+(b'' if box else S('TNAM',u32(6)))+b''.join(S('ITXT',z(b)) for b in bt))
# ---------- image modifiers ----------
def imad(n,anim,dur,**k):
    """k: sat, bri, con = mult keys; tint = (r,g,b,a); vig = (radius,strength); dv, rb = keys"""
    c=lambda v:v if isinstance(v,list) else [(0.,v),(1.,v)]
    fl=lambda v:b''.join(P('<ff',*q) for q in c(v));co=lambda v:b''.join(P('<fffff',t,*v) for t in(0.,1.));N=lambda v:len(c(v))
    cin=[k.get(q,1.) for q in('sat','bri','con')]+[1.];mult=[1.]*17+cin;dv,rb=k.get('dv',0.),k.get('rb',0.);vr,vs=k.get('vig',(0.,0.));Z=0.
    d=P('<If',anim,dur)+b''.join(P('<II',N(m),2) for m in mult)+P('<6I',2,2,N(dv),N(rb),2,2)+P('<Iff',0,.5,.5)+P('<3IBB2x',2,2,2,0,0)+P('<4I',2,2,2,2)+P('<II',N(vr),N(vs));assert len(d)==252
    b=S('DNAM',d)+S('BNAM',fl(Z))+S('VNAM',fl(dv))+S('TNAM',co(k.get('tint',(1.,1.,1.,0.))))+S('NAM3',co((0.,0.,0.,0.)))+S('RNAM',fl(rb))+S('SNAM',fl(Z))+S('UNAM',fl(Z))+S('NAM1',fl(Z))+S('NAM2',fl(Z))+S('WNAM',fl(Z))+S('XNAM',fl(Z))+S('YNAM',fl(Z))+S('NAM5',fl(vr))+S('NAM6',fl(vs))+S('NAM4',fl(Z))
    for i,m in enumerate(mult):b+=S(bytes([i])+b'IAD',fl(m))+S(bytes([0x40+i])+b'IAD',fl(0.))
    add('IMAD',n,b)
imad('HatMan_ImodUneasy',0,1.,sat=.62,con=1.1,bri=.95,vig=(.75,.35));imad('HatMan_ImodHaunt',0,1.,sat=.28,con=1.18,bri=.88,vig=(.6,.65),tint=(.55,.68,.72,.12))
imad('HatMan_ImodFlash',1,.7,bri=[(0.,1.),(.12,.03),(.3,1.25),(.42,.15),(1.,1.)],sat=[(0.,1.),(.12,0.),(1.,1.)],dv=[(0.,0.),(.3,.6),(1.,0.)],rb=[(0.,0.),(.2,.5),(1.,0.)])
# ---------- loading screens ----------
def stat(n,mesh,b=(-300,-300,0,300,300,206)):add('STAT',n,ob(*b)+MD(mesh)+S('DNAM',P('<fIfI',90.,0,0.,0)))
stat('HatMan_LoadHim','hatman_watch',him);stat('HatMan_LoadSyrup','syrup',(-4,-4,0,4,4,15))
for i,(k,t) in enumerate(LOAD.items() if isinstance(LOAD,dict) else enumerate(LOAD)):
    hm=i%2==0;add('LSCR',f'HatMan_Load{i+1:02d}',S('DESC',z(t))+S('NNAM',u32(F('HatMan_LoadHim' if hm else 'HatMan_LoadSyrup')))+S('TNAM',u32(X('Transform','LSMMStatue' if hm else 'LSNukaCola')))+S('ONAM',P('<hh',-20,20) if hm else P('<hh',-180,180))+S('ZNAM',P('<ff',-1.,1.)))
# ---------- the Brim ----------
hats=['ClothesTuxedoHat','ClothesMobsterhat','ClothesBowlerHat']
for i,h in enumerate(hats+['his']):add('OTFT',f'HatMan_Outfit{i}',S('INAM',b''.join(u32(x) for x in((X('Armor','ClothesTuxedo'),F('HatMan_HisHat')) if h=='his' else (X('Armor','Armor_RaiderMod_Underarmor'),X('Armor','Armor_RaiderMod_Torso') if i!=1 else X('Armor','Armor_RaiderMod_Underarmor'),X('Armor',h))[:3 if i!=1 else 3:1 if i!=1 else 2]))))
def npc(n,full,outfit,tpl,weap,lv,extra=()):
    inv=[(weap,1),(F('HatMan_Syrup'),1)]+list(extra);flags=0x1C7F
    add('NPC_',n,ob(-22,-14,0,22,14,128)+S('ACBS',P('<IhHHHhHHH',0x10,0,lv,0,0,35,flags,0,0))+S('TPLT',u32(tpl))+S('RNAM',u32(0x13746))+S('COCT',u32(len(inv)))+b''.join(S('CNTO',P('<II',a,b)) for a,b in inv)+S('AIDT',bytes.fromhex('0000320300020000')+bytes(16))+S('CNAM',u32(0x1326B))+S('FULL',z(full))+S('DATA',b'')+S('DNAM',bytes(8))+S('NAM5',b'\0\0')+S('NAM6',f32(1.))+S('NAM7',f32(0.))+S('NAM4',f32(1.))+S('MWGT',P('<fff',.33,.33,.34))+S('NAM8',u32(1))+S('DOFT',u32(F(outfit)))+S('QNAM',P('<4f',0,0,0,0)))
for i,n in enumerate(('Brim Usher','Brim Faithful','Brim Hatter')):npc(f'HatMan_Brim{i}',n,f'HatMan_Outfit{i}',X('Npc','LvlRaiderNoHelmet'),X('LeveledItem','LLI_Raider_Weapons'),1)
npc('HatMan_BrimBoss','Tall Lorna, Keeper of the Brim','HatMan_Outfit3',X('Npc','DN113_LvlRaiderBoss'),X('LeveledItem','LLI_Raider_Weapons_Boss'),1,[(F('HatMan_Syrup'),2)])
chest=[(F('HatMan_TapeFollow'),1),(F('HatMan_Syrup'),4),(X('Armor','ClothesTuxedoHat'),1),(X('LeveledItem','LL_Chems_Any'),2),(X('LeveledItem','LLI_Loot_Chems_Prewar'),1),(X('LeveledItem','LLI_Raider_Weapons_Boss'),1)]
add('CONT','HatMan_BrimChest',ob(-45,-28,0,45,26,54)+S('FULL',z('Collection Plate'))+S('MODL',z('SetDressing\\SteamerTrunk\\SteamerTrunk.nif'))+S('COCT',u32(len(chest)))+b''.join(S('CNTO',P('<II',a,b)) for a,b in chest)+S('DATA',bytes(5)))
# ---------- the ward ----------
w=pickle.load(open(ROOT+'/build/ward.pkl','rb'));CELL='HatMan_Ward';pers=[];temp=[]
def ref(base,p,rot=0.,scale=1.,name=None,persist=False,disabled=False,t='REFR',extra=b''):
    n=name or f'ward{len(pers)+len(temp):03d}';b=(S('EDID',z(n)) if name else b'')+S('NAME',u32(base))+extra+(S('XSCL',f32(scale)) if abs(scale-1)>1e-6 else b'')+S('DATA',P('<6f',*p,0.,0.,(-rot)%(2*math.pi)))
    (pers if persist else temp).append(rec(t,F(n),b,(0x400 if persist else 0)|(0x800 if disabled else 0)))
for r in w['rooms']:
    n='ward_'+r['name'];vv=np.concatenate([m[0] for m in r['mesh'].values()]);stat('HatMan_Room_'+r['name'],n,(*np.floor(vv.min(0)).astype(int).tolist(),*np.ceil(vv.max(0)).astype(int).tolist()));ref(F('HatMan_Room_'+r['name']),(0,0,0),name='HatMan_Ref_'+n)
stat('HatMan_Flame','flame',(-2,-2,0,2,2,6))
BASE=dict(ExitDoor='HatMan_ExitDoor',TermDesk='HatMan_TermDesk',TermNurse='HatMan_TermNurse',TermDoctor='HatMan_TermDoctor',Syrup='HatMan_Syrup',Watcher='HatMan_Watch',Flame='HatMan_Flame',Spoonful='HatMan_Spoonful',BrimChest='HatMan_BrimChest',**{f'Note{i}':f'HatMan_Note{i}' for i in range(1,6)})
VAN=dict(XMarkerHeading=0x34,Wheelchair=X('Static','WheelChair01Static'),IVstand=X('Static','IVstand01') if ('Static','IVstand01') in FK else 0x625DC,Gurney=X('Static','Gurney01Static'))
nr=0
for r in w['refs']:
    b=r['base'];nm='HatMan_Ref_'+r['name'] if r.get('name') else None
    if b=='Raider':nr+=1;ref(F(f'HatMan_Brim{nr%3}'),r['p'],r['rot'],name=f'HatMan_Ref_Brim{nr}',persist=True,t='ACHR')
    elif b=='RaiderBoss':ref(F('HatMan_BrimBoss'),r['p'],r['rot'],name=nm,persist=True,t='ACHR')
    else:ref(VAN[b] if b in VAN else F(BASE[b]),r['p'],r['rot'],r['scale'],nm or (f'HatMan_Ref_{b}' if r.get('persist') else None),r.get('persist',False),r.get('disabled',False))
for l in w['lights']:
    n='HatMan_Light_%s%d'%(l['kind'],l['radius'])
    if 'light:'+n not in G:G['light:'+n]=[];light(n,l['radius'],l['kind'])
    ref(F(n),l['p'],name='HatMan_Ref_'+l['name'] if l.get('name') else None,persist=bool(l.get('name')))
for a,b in w['boxes']:ref(0x21,(a+b)/2,extra=S('XPRM',P('<3f3ffI',*((b-a)/2),1.,1.,0.,.3,1)))
V,T,N=w['nav'];lo=V.min(0);hi=V.max(0);div=12;cx=(hi[0]-lo[0])/div;cy=(hi[1]-lo[1])/div
nv=P('<IIII',15,0xA5E9A03C,0,F(CELL))+P('<I',len(V))+V.astype('<f4').tobytes()+P('<I',len(T))+b''.join(P('<3H3hfBHH',*map(int,t),*map(int,e),3.4028234663852886e38,0,0x0800,0) for t,e in zip(T,N))+P('<5I',0,0,0,0,0)+P('<Iff',div,cx,cy)+P('<6f',*lo,*hi)
TB=V[T];tl,th=TB.min(1),TB.max(1)
for gy in range(div):
    for gx in range(div):
        x0,y0=lo[0]+gx*cx,lo[1]+gy*cy;ids=np.nonzero((tl[:,0]<=x0+cx)&(th[:,0]>=x0)&(tl[:,1]<=y0+cy)&(th[:,1]>=y0))[0];nv+=P('<I',len(ids))+ids.astype('<i2').tobytes()
temp.append(rec('NAVM',F('HatMan_WardNavmesh'),S('NVNM',nv)+S('MNAM',b'')))
mid=V.mean(0);G['NAVI']=[rec('NAVI',0xFF1,S('NVER',u32(15))+S('NVMI',P('<II3ffIII',F('HatMan_WardNavmesh'),0,*mid,0.,0,0,0)+b'\0'+P('<III',0xA5E9A03C,0,F(CELL))))]
C=lambda r,g,b:bytes((r,g,b,0));dal=C(34,38,42)*4+C(44,48,52)+C(24,26,30)
xcll=C(30,34,38)+C(18,22,26)+C(38,46,50)+P('<ff',300.,3600.)+P('<ii',0,60)+P('<fff',.6,0.,1.1)+dal+C(0,0,0)+f32(1.)+C(30,38,42)+P('<fff',.75,0.,0.)+u32(0)+P('<ff',0.,10000.)+C(38,46,50)+C(30,38,42)+P('<5f',1,1,1,1,1)+P('<ff',0.,10000.);assert len(xcll)==136,len(xcll)
cell=rec('CELL',F(CELL),S('EDID',z(CELL))+S('FULL',z('Quiet Night Study, Sublevel B'))+S('DATA',P('<H',1))+S('XCLL',xcll)+S('LTMP',u32(0x300E2))+S('XCLW',f32(0.))+S('XCIM',u32(X('ImageSpace','SalemWitchMuseumImagespace')))+S('XCMO',u32(X('MusicType','MUSDread')))+S('XCAS',u32(X('AcousticSpace','IntGenericC'))))
kids=grp(u32(F(CELL)),6,grp(u32(F(CELL)),8,b''.join(pers))+grp(u32(F(CELL)),9,b''.join(temp)));obid=F(CELL)&0xFFFFFF
G['CELL']=[grp(P('<I',obid%10),2,grp(P('<I',obid//10%10),3,cell+kids))]
# ---------- the quest ----------
o=lambda n:O(F(n));M=lambda k:o('HatMan_Msg'+k);R=lambda k:o('HatMan_Ref_'+k);H=lambda n:o('HatMan_'+n)
SNDS=['Arrive','Catch','Whisper','Haunt','Step','Leave','Hum']
props=dict(PlayerRef=O(0x14),**{'HatMan_'+k:H(k) for k in('Watch','Tilt','Reach','Loom','Tip','ClinicDoor','ColdLight','Syrup','TapeAppt','HisHat','Enemies','Threshold','HoursPerDose','HauntHours','AllyChance','Doses','ImodUneasy','ImodHaunt','ImodFlash')},**{'HatMan_Snd'+k:H('Snd'+k) for k in SNDS},XMarker=O(0x3B),
 LootLists=[X('LeveledItem',k) for k in('LLI_Loot_Chems_Basic','LLI_Loot_Chems_Prewar','LLI_Vendor_Chems_Basic','LL_Chems_Any','LL_Chems_Prewar')],Commonwealth=O(0x3C),HatMan_WardCell=o(CELL),MuseumOfWitchcraft01=O(0x15A1E3),DunwichBorers01=O(0x49B72),WakeMarker=R('WakeMarker'),EntryMarker=R('EntryMarker'),HostRef=R('Host'),
 DunwichStations=[0x10271D,0x102725,0x102726,0x102741],ActorTypeDeathclaw=O(X('Keyword','ActorTypeDeathclaw')),MuseumTenant=O(0x1696BB),GameHour=O(0x38),Health=O(0x2D4),ActionPoints=O(0x2D5),
 FadeToBlackImod=O(X('ImageSpaceAdapter','FadetoBlackImod')),HoldAtBlackImod=O(X('ImageSpaceAdapter','HoldAtBlackImod')),FadeFromBlackImod=O(X('ImageSpaceAdapter','FadefromBlackImod')),
 MsgDose=[M('Dose1')]+[M(f'Dose{i}') for i in(1,2,3,4)],MsgStalk=[M(f'Stalk{i}') for i in range(6)],MsgReply=[M(f'Reply{i}') for i in range(4)],MsgHostReply=[M(f'HostReply{i}') for i in range(4)],MsgAlly=[M(f'Ally{i}') for i in range(3)],MsgDunwich=[M(f'Dunwich{i}') for i in range(4)],
 **{'Msg'+n:M(n) for n in 'Welcome Arrive Caught CaughtAgain Admitted Appointment NotNow DoorHome Bedside Leaves SleptItOff Another Host Friend DunwichChamber DunwichFollow Museum MuseumSeen MuseumLeave'.split()})
al=script('HatMan_PlayerAlias',dict(HatMan=Q,HatMan_DoseList=H('DoseList')))
vm=vmad(script('HatMan_Quest',props))+b'\3'+P('<HH',0,0)+P('<H',1)+P('<HhI',0,0,Q)+P('<hhH',6,2,1)+al
body=S('VMAD',vm)+S('FULL',z('Quiet Night'))+S('DNAM',P('<HBBfI',0x11,40,0,0.,7))+S('NEXT',b'')
for i,t in OBJ.items():body+=S('QOBJ',P('<H',i))+S('FNAM',u32(0))+S('NNAM',z(t))
body+=S('ANAM',u32(1))+S('ALST',u32(0))+S('ALID',z('PlayerAlias'))+S('FNAM',u32(0))+S('ALFR',u32(0x14))+S('VTCK',u32(0))+S('ALED',b'')
add('QUST','HatMan_Main',body)
# ---------- write ----------
ORDER='GLOB SOUN ACTI ARMO BOOK CONT LIGH STAT NPC_ ALCH NOTE TERM NAVI CELL QUST LSCR IMAD FLST COBJ OTFT ARMA MESG SNDR'.split()
order=['GLOB','SOUN','ACTI','ARMO','BOOK','CONT','LIGH','STAT','NPC_','ALCH','NOTE','TERM','NAVI','CELL','QUST','LSCR','IMAD','FLST','ARMA','MESG','OTFT','SNDR','COBJ']
assert not [k for k in G if k not in order and not k.startswith('light:')]
bodyall=b''.join(grp(t.encode(),0,b''.join(G[t])) for t in order)
hdr=S('HEDR',P('<fII',1.,COUNT[0],max(IDS.values())+1))+S('CNAM',z('Ross Goodwin'))+S('SNAM',z('The Hat Man: Quiet Night. One teaspoon.'))+S('MAST',z('Fallout4.esm'))+S('DATA',bytes(8))+S('INTV',u32(1))
open(OUT,'wb').write(b'TES4'+P('<IIIIHH',len(hdr),0,0,0,131,0)+hdr+bodyall);json.dump(IDS,open(IDF,'w'),indent=0)
os.makedirs(ROOT+'/mod/Seq',exist_ok=True);open(ROOT+'/mod/Seq/HatMan.seq','wb').write(u32(Q))
print('records',COUNT[0],'size',os.path.getsize(OUT),'last id',hex(max(IDS.values())))
