"""Second pair of eyes: reads the finished files back and cross-checks scripts, assets, navmesh and the ward."""
import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys,struct,os,re,glob,math;sys.path.insert(0,ROOT+'/tools');from samples import *;from fk import FK;from pexvm import load
U=struct.unpack_from;R=read(ROOT+'/mod/HatMan.esp');ids={r.id:r for r in R};van={v:k for k,v in FK.items()}
PT={}
for f in glob.glob(ROOT+'/mod/Scripts/*.pex'):h,o=load(f);PT[o['name'].lower()]={k:t.lower() for k,(t,_) in o['props'].items()}
REC=dict(actor=['PLYR','ACHR'],activator=['ACTI'],light=['LIGH'],potion=['ALCH'],holotape=['NOTE'],armor=['ARMO'],message=['MESG'],globalvariable=['GLOB','GlobalShort','GlobalFloat','Global'],sound=['SOUN'],imagespacemodifier=['IMAD','ImageSpaceAdapter'],formlist=['FLST'],objectreference=['REFR'],cell=['CELL','Cell'],quest=['QUST'],keyword=['Keyword'],leveleditem=['LeveledItem'],static=['Static'],actorvalue=['ActorValueInformation'],worldspace=['Worldspace'],hatman_quest=['QUST'])
def vm(d,quest=False):
    p=6;n=U('<H',d,4)[0];out=[]
    def s():
        nonlocal p;k=U('<H',d,p)[0];p+=2+k;return d[p-k:p].decode()
    def sc():
        nonlocal p;name=s();p+=1;c=U('<H',d,p)[0];p+=2;pr={}
        for _ in range(c):
            k=s();t,st=d[p],d[p+1];p+=2;assert st==1
            if t==1:pr[k]=('ref',U('<HhI',d,p)[2]);p+=8
            elif t==3:pr[k]=('int',U('<i',d,p)[0]);p+=4
            elif t==4:pr[k]=('float',U('<f',d,p)[0]);p+=4
            elif t==5:pr[k]=('bool',d[p]);p+=1
            elif t==11:
                m=U('<I',d,p)[0];p+=4;pr[k]=('refs',[U('<HhI',d,p+8*i)[2] for i in range(m)]);p+=8*m
            else:raise Exception(t)
        out.append((name,pr))
    for _ in range(n):sc()
    if quest:
        assert d[p]==3;p+=3;assert s()=='';a=U('<H',d,p)[0];p+=2
        for _ in range(a):p+=8;_,_,c=U('<hhH',d,p);p+=6;[sc() for _ in range(c)]
    assert p==len(d),(p,len(d));return out
n=0
for r in R:
    for t,d in r.subs():
        if t!='VMAD':continue
        for name,pr in vm(d,r.t=='QUST'):
            T=PT[name.lower()];assert set(k.lower() for k in pr)==set(T),(name,set(k.lower() for k in pr)^set(T))
            for k,(kind,v) in pr.items():
                ty=T[k.lower()];n+=1
                if kind in('ref','refs'):
                    assert (kind=='refs')==ty.endswith('[]'),(k,ty);b=ty.replace('[]','')
                    for i in (v if kind=='refs' else [v]):
                        got=ids[i].t if i in ids else van.get(i,('?',))[0]
                        if b!='form' and got not in REC[b]:print('  type?',name,k,ty,hex(i),got,van.get(i))
                else:assert kind==ty,(k,kind,ty)
print('script properties checked',n)
# assets
mod=ROOT+'/mod/';have={os.path.relpath(f,mod).lower() for f in glob.glob(mod+'**/*',recursive=True) if os.path.isfile(f)};used=set()
for r in R:
    for t,d in r.subs():
        if t in('MODL','MOD2','MOD3') and b'\\' in d and d[:6]==b'HatMan':used.add('meshes/'+d[:-1].decode().replace('\\','/').lower())
        if t=='ANAM' and r.t=='SNDR':used.add(d[5:-1].decode().replace('\\','/').lower())
for f in glob.glob(mod+'Meshes/HatMan/*.nif'):
    b=open(f,'rb').read()
    for m in set(re.findall(rb'(?i)(?:materials|textures)[\\/][\w\\/ .-]+?\.(?:bgsm|bgem|dds)',b)):used.add(m.decode().replace('\\','/').lower())
for f in glob.glob(mod+'Materials/HatMan/*.bgsm'):
    for m in set(re.findall(rb'(?i)hatman[\\/][\w\\/.-]+?\.dds',open(f,'rb').read())):used.add('textures/'+m.decode().replace('\\','/').lower())
print('assets used',len(used),'missing',sorted(u for u in used if u not in have));print('unused',sorted(h for h in have if h not in used and not h.endswith(('.pex','.esp','.seq'))))
# navmesh reader, proven on real navmeshes first
def nav(N):
    p=16;c=U('<I',N,p)[0];p+=4;v=[U('<3f',N,p+12*i) for i in range(c)];p+=12*c;c=U('<I',N,p)[0];p+=4;t=[U('<3H3hfBHH',N,p+21*i) for i in range(c)];p+=21*c
    e=U('<I',N,p)[0];p+=4+11*e if U('<I',N,0)[0]>=15 else 0;d=U('<I',N,p)[0];p+=4+10*d;c=U('<I',N,p)[0];p+=4+8*c;c=U('<I',N,p)[0];p+=4+4*c;w=U('<I',N,p)[0];p+=4+18*w
    div,cx,cy=U('<Iff',N,p);p+=12;bb=U('<6f',N,p);p+=24;g=[]
    for _ in range(div*div):c=U('<I',N,p)[0];p+=4;g.append(U(f'<{c}h',N,p));p+=2*c
    return v,t,bb,div,cx,cy,g,p-len(N)
ok=bad=0
for r in read(V):
    if r.t=='NAVM':
        try:x=nav(dict(r.subs())['NVNM']);ok+=x[-1]==0;bad+=x[-1]!=0
        except Exception as e:bad+=1
print('real navmeshes parsed exactly',ok,'not',bad)
N=[dict(r.subs())['NVNM'] for r in R if r.t=='NAVM'][0];v,t,bb,div,cx,cy,g,left=nav(N);assert left==0
for i,q in enumerate(t):
    for k in range(3):
        j=q[3+k]
        if j>=0:a,b=q[k],q[(k+1)%3];o=t[j];assert any({o[m],o[(m+1)%3]}=={a,b} and o[3+m]==i for m in range(3))
    a,b,c=(v[q[m]] for m in range(3));assert (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])>0
assert set().union(*map(set,g))==set(range(len(t)));print('ward navmesh ok',len(t),'triangles, cell',div,round(cx),round(cy))
print({t:sum(r.t==t for r in R) for t in sorted({r.t for r in R})})
