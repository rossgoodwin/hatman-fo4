import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys,struct;sys.path.insert(0,ROOT+'/tools');from samples import *;from fk import FK
from collections import Counter,defaultdict
R=read(ROOT+'/mod/HatMan.esp');U=struct.unpack
van={v:k for k,v in FK.items()};ids={r.id:r for r in R};assert len(ids)==len(R)-1+1,'dup ids'
hd=dict(R[0].subs())['HEDR'];b=open(ROOT+'/mod/HatMan.esp','rb').read();ng=0
def cg(p,e):
    n=0
    while p<e:
        if b[p:p+4]==b'GRUP':s=U('<I',b[p+4:p+8])[0];n+=1+cg(p+24,p+s);p+=s
        else:n+=1;p+=24+U('<I',b[p+4:p+8])[0]
    return n
tl=24+U('<I',b[4:8])[0];assert cg(tl,len(b))==U('<fII',hd)[1],'header count'
# sizes and order vs. real plugins
S1=defaultdict(set);SEQ=defaultdict(set)
for r in read(V)+read(M):
    s=r.subs();[S1[(r.t,t)].add(len(d)) for t,d in s];ts=[t for t,_ in s];[SEQ[r.t].add((a,c)) for i,a in enumerate(ts) for c in ts[i+1:]]
fixed='HEDR OBND DATA DNAM FNAM ENIT EFIT ACBS AIDT XCLL MNAM SNAM BNAM LNAM KSIZ INTV BOD2 CNTO NAM6 MWGT ANAM ITID INDX QSDT PNAM GNAM YNAM ZNAM NVMI DOFT QNAM RNAM XPRM'.split();warn=Counter()
for r in R:
    s=r.subs();ts=[t for t,_ in s]
    for t,d in s:
        k=(r.t,t)
        if k not in S1:warn[f'{r.t}.{t} unseen in samples']+=1
        elif t in fixed and len(d) not in S1[k] and len(S1[k])<6:warn[f'{r.t}.{t} size {len(d)} vs {sorted(S1[k])}']+=1
    for i in range(len(ts)-1):
        a,c=ts[i],ts[i+1]
        if (a,c) not in SEQ[r.t] and (c,a) in SEQ[r.t]:warn[f'{r.t} order {a}->{c}, samples only have {c}->{a}']+=1
for k,v in warn.items():print('  ?',k,v)
# references resolve to something of the right kind
def nm(i):return ids[i].t+':'+(ids[i].edid() or '') if i in ids else ('.'.join(van[i]) if i in van else None)
want={'KWDA':'Keyword','SDSC':'SNDR','PTRN':'Transform','YNAM':'SoundD','ZNAM':'SoundD','DOFT':'OTFT','TPLT':'Npc','CNAM':None,'EITM':'ObjectEffect','EFID':'MagicEffect','LTMP':'Lighting','XCIM':'ImageSpace','XCMO':'MusicType','XCAS':'Acoustic','RNAM':'Race'}
seen=defaultdict(set)
for r in R:
    for t,d in r.subs():
        L=[]
        if t in('KWDA','SDSC','PTRN','DOFT','TPLT','EITM','EFID','LTMP','XCIM','XCMO','XCAS','NAME','LNAM') and not(r.t=='SNDR'):L=U(f'<{len(d)//4}I',d)
        elif t=='CNTO':L=U('<I',d[:4])
        elif t=='INAM' and r.t in('OTFT',):L=U(f'<{len(d)//4}I',d)
        elif (r.t,t) in{('NPC_','RNAM'),('NPC_','CNAM'),('ARMO','RNAM'),('ARMO','MODL'),('ARMA','RNAM'),('ARMA','MODL'),('NOTE','SNAM'),('NOTE','YNAM'),('NOTE','ZNAM'),('LSCR','NNAM'),('LSCR','TNAM'),('SNDR','GNAM'),('SNDR','ONAM'),('COBJ','CNAM'),('COBJ','BNAM'),('COBJ','FNAM')} and len(d)==4:L=U('<I',d)
        elif t=='FVPA':L=U(f'<{len(d)//4}I',d)[::2]
        for i in L:
            n=nm(i);seen[f'{r.t}.{t}'].add(n or hex(i))
for k,v in seen.items():print(k,sorted(map(str,v))[:9])
