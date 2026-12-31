"""Everything -> Fallout 4 .nif + .bgsm. Poses are baked: he never moves while you can see him, so he needs no animation."""
import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys,subprocess,pickle,os,math;sys.path[:0]=[ROOT+'/art',ROOT+'/deps/pynifly/io_scene_nifly'];import numpy as np
from scene import parts_all,get_weights,EYES,sphere,tess,bottle
from parts import *;import bgsm
from pyn import bhk_autopack as AP,bhk_autounpack as AU;from pyn.fo4_havok_materials import material_id;from dataclasses import replace
MOD=ROOT+'/mod/';ME=MOD+'Meshes/HatMan/';MA=MOD+'Materials/HatMan/';NT=ROOT+'/build/nif/';[os.makedirs(d,exist_ok=True) for d in(ME,MA,NT)];TX='HatMan/';HK=1/69.99125
# name: smoothness, spec, two-sided, alpha test, emissive
MATS=dict(plaster=(.9,1),tile=(1,1),lino=(1,1),ceil=(.7,.6),steel=(1,1),wood=(1,1),linen=(.6,.5,1),syrup=(1,1.4,0,0,(.42,.03,.12)),rubber=(.8,.8),redpaint=(1,1,1),bluepaint=(1,1,1),yellowpaint=(1,1,1),atlas=(.8,.6,0,1),bottle=(1,1.3),wax=(.8,.8,0,0,(.30,.18,.07)),lamp=(.6,.6,0,0,(.75,.95,.85)),skin=(1,1),cloth=(1,.8,1,1),hat=(1,.9,1))
def mats():
    for n,m in MATS.items():
        g,s,two,at,em=(list(m)+[0,0,0])[:5] if len(m)<5 else m;t={'lamp':'linen'}.get(n,n);k=dict(d=TX+f'{t}_d.dds',n=TX+f'{t}_n.dds',s=TX+f'{t}_s.dds',smooth=float(g),smult=float(s),two=int(bool(two)),atest=int(bool(at)),aref=110 if n=='cloth' else 100)
        if em:k.update(emit=1,er=em[0],eg=em[1],eb=em[2],emult=2.2 if n=='lamp' else .55)
        b=bgsm.write(**k);assert bgsm.read(b)['smooth'];open(MA+n+'.bgsm','wb').write(b)
def shape(f,name,kind,m,P,N,U,F,C=None,flags=None,al=(0,0),em=(0,0,0,1),emm=1.,soft=0.,scr=0.,tex=None,skin=None):
    if kind=='lit':
        g,s,two,at,e=(list(MATS[m])+[0,0,0])[:5] if len(MATS[m])<5 else MATS[m];t={'lamp':'linen'}.get(m,m);em=(*(e or(0,0,0)),1);emm=(2.2 if m=='lamp' else .55) if e else 1;f1=0x80400201;f2=1|(0x10 if two else 0)|(0x20 if C is not None else 0);al=(4844,110 if m=='cloth' else 100) if at else(0,0);L=[f'Materials\\HatMan\\{m}.bgsm',f'textures\\HatMan\\{t}_d.dds',f'textures\\HatMan\\{t}_n.dds',f'textures\\HatMan\\{t}_s.dds']
        if skin:f1|=2;f2|=0x80
    else:f1,f2=flags;g=s=1;L=['',f'textures\\HatMan\\{tex}.dds','','']
    f.append(f'shape {name}| {kind}| '+'| '.join(L)+f'| {f1:x} {f2:x} {al[0]} {al[1]} {g} {s} {em[0]} {em[1]} {em[2]} {em[3]} {emm} {soft} {scr} {len(P)} {len(F)} {int(C is not None)} {int(bool(skin))}')
    f+=[' '.join('%.5f'%x for x in r) for r in np.concatenate([P,N,U]+([C] if C is not None else []),1)];f+=[' '.join(map(str,t)) for t in F]
    if skin:f.append(skin)
def run(f,o):
    open(NT+o+'.txt','w').write('\n'.join(f)+'\n');q=subprocess.run([ROOT+'/build/mkfo4',NT+o+'.txt',ME+o+'.nif'],capture_output=True,text=True);assert q.returncode==0,(o,q);return o+' '+q.stdout.split('save')[1].strip()
# ---- collision
def boxvf(lo,hi):
    V=[(a,b,c) for c in(lo[2],hi[2]) for a,b in((lo[0],lo[1]),(hi[0],lo[1]),(hi[0],hi[1]),(lo[0],hi[1]))];return V,[[0,3,2,1],[4,5,6,7],[0,1,5,4],[2,3,7,6],[0,4,7,3],[1,2,6,5]]
def static_mesh(boxes,o,mat='Wood'):
    V=[];F=[]
    for lo,hi in boxes:
        v,q=boxvf(np.array(lo)*HK,np.array(hi)*HK);k=len(V);V+=[tuple(map(float,x)) for x in v]
        for a,b,c,d in q:F+=[[k+a,k+b,k+c],[k+a,k+c,k+d]]
    s=AU.CollisionShape('compressed_mesh','c',None,V,F,0.,[],physics=AU.PhysicsProps(),user_data=material_id(mat));d=AP.pack_shapes([s]);g=AU.parse_bytes(d);assert len(g)==1 and not g[0].physics.is_dynamic;A=np.array(g[0].verts);B=np.array(V);assert np.abs(A.min(0)-B.min(0)).max()<.01 and np.abs(A.max(0)-B.max(0)).max()<.01,(A.min(0),B.min(0));open(NT+o+'.hk','wb').write(d);return f'col {NT}{o}.hk|'
TOY=AU.parse_bytes(open(ROOT+'/build/toy.hk','rb').read())[0]
def dyn(V,F,o,mass,mat):
    s=replace(TOY,verts=[tuple(float(c*HK) for c in v) for v in V],faces=F,physics=replace(TOY.physics,mass=mass),transform=None,user_data=material_id(mat));d=AP.pack_shapes([s]);g=AU.parse_bytes(d)[0];assert g.physics.is_dynamic and abs(g.physics.mass-mass)<.01;open(NT+o+'.hk','wb').write(d);return f'col {NT}{o}.hk|'
# ---- him
def ring(r0,r1,z0,z1,a,ur,seed,nu=28,nv=6,curve=1.):
    u=np.linspace(0,1,nu+1);v=np.linspace(0,1,nv+1);Uu,V=np.meshgrid(u,v,indexing='ij');r=r0+(r1-r0)*V**curve;t=Uu*TAU;r=r*(1+.10*np.sin(3*t+seed)+.06*np.sin(5*t+2*seed));P=np.stack([np.sin(t)*r,np.cos(t)*r-1,z0+(z1-z0)*V],-1).reshape(-1,3);N=np.stack([np.sin(t),np.cos(t),0*t],-1).reshape(-1,3);al=(np.sin(np.pi*V)**1.3*a).reshape(-1,1);C=np.concatenate([np.ones((len(P),3)),al],1);uv=np.stack([Uu*ur+seed,1-V*.8],-1).reshape(-1,2);k=nv+1;i=np.arange((nu+1)*k).reshape(nu+1,k);A,b,c,d=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel();return P,N,uv,np.concatenate([np.stack([A,c,b],1),np.stack([A,d,c],1)]),C
POSE=dict(watch=('idle',0.),tilt=('idle',9.6),reach=('reach',1.),loom=('loom',1.2),tip=('tip',0.))
def him(name,smoke=True):
    k,t=POSE[name];G=world(pose(t,k,ANIM[k][0]));pa=parts_all();f=[f'root HatMan{name.title()}| 0'];grp={}
    for n,(P,N,U,F,m) in pa.items():
        nm,M=get_weights(n,P,F);p=skin(P,nm,M,G);q=skin(N,nm,M,G,True);q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-6);grp.setdefault(m,[]).append((p,q,U,F))
    for m,L in grp.items():
        o=0;Fs=[]
        for p,q,u,F in L:Fs.append(F+o);o+=len(p)
        shape(f,'HM '+m,'lit',m,*[np.concatenate([l[i] for l in L]) for i in(0,1,2)],np.concatenate(Fs))
    r,tt=G['HM Head'];hd=B['HM Head'][1];W=lambda p:(p-hd)@r.T+tt;Ps,Ns,Us,Fs=[],[],[],[];o=0
    for e in EYES:p,n,T=sphere(e,.44);Ps.append(W(p));Ns.append(n@r.T);Us.append(np.full((len(p),2),.5));Fs.append(T+o);o+=len(p)
    shape(f,'HM eyes','fx','',*map(np.concatenate,(Ps,Ns,Us,Fs)),flags=(0x80000000,0x1),em=(1,.965,.9,1),emm=3.,tex='glow')
    Ps,Us,Fs,Al=[],[],[],[]
    for e in EYES:
        for z,(s,al) in enumerate(((2.7,.95),(7.5,.30))):c=e+[0,.55+z*.1,0];Fs.append(np.array([[0,2,1],[0,3,2]])+4*len(Ps));Ps.append(W(np.array([c+[-s,0,-s*.8],c+[s,0,-s*.8],c+[s,0,s*.8],c+[-s,0,s*.8]])));Us.append(np.array([[0,1],[1,1],[1,0],[0,0.]]));Al+=[al]*4
    n=len(Al);shape(f,'HM eyeshine','fx','',np.concatenate(Ps),np.tile(r[:,1],(n,1)),np.concatenate(Us),np.concatenate(Fs),np.concatenate([np.ones((n,3)),np.array(Al)[:,None]],1),flags=(0x80000008,0x30),al=(4109,0),em=(1,.965,.9,1),tex='glow')
    if smoke:
        for m,a,T in(('A',ring(24,40,-1,30,.95,3,.3,curve=.7),7.),('B',ring(19,33,-1,46,.85,2,1.7,curve=.8),-11.),('C',ring(31,25,12,165,.22,2,2.9,nv=10),16.)):shape(f,'HM smoke'+m,'fx','',*a[:4],a[4],flags=(0xC0000008,0x30),al=(4333,0),em=(.012,.012,.015,1),soft=14 if m!='C' else 20,scr=T,tex='smoke')
    print(run(f,'hatman_'+name))
def wearable():   # rigid to HEAD, seated where the vanilla Minuteman hat sits
    vs=np.concatenate([np.linspace(0,.40,12),np.linspace(.43,1,22)]);P,N,U,F=tess(hat,46,len(vs)-1,vs=vs);P=P-HATP
    if N[P[:,2]>12][:,2].sum()<0:N=-N;F=F[:,::-1]
    k=.80;P=P*k*[.96,1.06,1]+[0,.4,4.9];f=['root HisHat| 0','bone HEAD| 0 -0.8818 120.844'];shape(f,'HisHat:0','lit','hat',P,N,U,F,skin='HEAD| 4.17233e-07 0.0649807 0.997887 2.98023e-08 0.997887 -0.0649807 -1 5.58794e-08 4.17233e-07 3.8147e-05 -2.67029e-05 3.48687e-05');print(run(f,'hishat'),'head bounds',P.min(0).round(1),P.max(0).round(1))
    P2=P-[0,0,P[:,2].min()];t=np.linspace(0,TAU,9)[:-1];pts=[(np.cos(a)*18,np.sin(a)*19,0) for a in t]+[(np.cos(a)*8,np.sin(a)*8,13) for a in t];from scipy.spatial import ConvexHull;q=ConvexHull(pts);tri=[]
    for s_,e in zip(q.simplices,q.equations):a,b,c=[np.array(pts[i]) for i in s_];tri.append([int(x) for x in(s_ if np.dot(np.cross(b-a,c-a),e[:3])>0 else s_[::-1])])
    f=['root HisHatGO| 194',dyn(pts,tri,'hishat',2.,'Cloth')];shape(f,'HisHatGO:0','lit','hat',P2,N,U,F);print(run(f,'hishat_go'))
def props():
    P,N,U,F=tess(bottle,32,30)
    if (N*(P*[1,1,0])).sum()<0:N=-N;F=F[:,::-1]
    n=len(P);t=np.linspace(0,TAU,25)[:-1];cap=np.concatenate([[[0,0,14.8]],np.stack([np.sin(t)*1.35,np.cos(t)*1.35,0*t+14.8],1)]);P=np.concatenate([P,cap]);N=np.concatenate([N,np.tile([0,0,1.],(25,1))]);U=np.concatenate([U,[[.5,.975]],np.stack([.5+.02*np.sin(t),.975+.02*np.cos(t)],1)]);F=np.concatenate([F,[[n,n+1+(i+1)%24,n+1+i] for i in range(24)]]);P=(P-[0,0,7.4])*.92
    a=np.linspace(0,TAU,9)[:-1];pts=[(np.cos(x)*3.7,np.sin(x)*3.7,z) for z in(-6.8,2.) for x in a]+[(np.cos(x)*1.6,np.sin(x)*1.6,6.8) for x in a]
    Fc=[list(range(7,-1,-1)),list(range(16,24))]+[[i,(i+1)%8,8+(i+1)%8,8+i] for i in range(8)]+[[8+i,8+(i+1)%8,16+(i+1)%8,16+i] for i in range(8)]
    f=['root HushABye| 194',dyn(pts,Fc,'syrup',1.,'Bottle')];shape(f,'HushABye:0','lit','bottle',P,N,U,F);print(run(f,'syrup'))
    from ward import R2,Room;import ward
    def r2n(r,o,cols,mat='Metal',extra=None):
        f=[f'root {o}| 130']+([static_mesh(cols,o,mat)] if cols else [])
        for m,L in r.m.items():shape(f,f'{o}:{m}','lit',m,*[np.concatenate(L[i]) for i in range(4)])
        if extra:extra(f)
        print(run(f,o))
    # the clinic door: stands by itself wherever it likes
    r=R2('door');W=30;H=140
    for s in(-1,1):r.b('steel',(s*W,-7,-30),(s*(W+8),7,H+8))
    r.b('steel',(-W,-7,H),(W,7,H+8));r.b('tile',(-W,-2.5,0),(W,2.5,58));r.b('plaster',(-W,-2.4,58),(W,2.4,H));r.b('wood',(-W-18,-30,-30),(W+18,34,2));r.lathe('steel',[(2.2,0),(3,1.4),(2,3)],(W-6,3,70),12);ward.decal(r,'sign',(0,3.1,100),'y',42);ward.decal(r,'sign',(0,-3.1,100),'Y',42);ward.hat_(r,(0,0,H+9),0,1.);ward.bottle_(r,(-W-6,18,2),.4)
    r2n(r,'clinicdoor',[((-W-8,-7,-30),(W+8,7,H+8)),((-W-18,-30,-30),(W+18,34,2))])
    r=R2('spoon');r.lathe('steel',[(4.6,0),(5.4,1),(5.0,8),(5.6,8.4),(5.2,9),(4.6,8.2),(4.4,2),(.01,1.6)],(0,0,0),20);r.lathe('syrup',[(4.4,6.4),(.01,6.6)],(0,0,0),20,(1,1));r.b('steel',(-1,-3,8.6),(1,15,9.4));r.lathe('syrup',[(2.4,0),(.01,.5)],(0,-3,9.2),12,(1,1));r2n(r,'spoonful',[((-6,-6,0),(6,14,10))])
    f=['root flame| 0'];FX=(0x80000008,0x30)
    def card(w,h,z):
        P=[];U=[];F=[]
        for i,(dx,dy) in enumerate(((1,0),(0,1))):P+=[[-w*dx,-w*dy,z-h],[w*dx,w*dy,z-h],[w*dx,w*dy,z+h],[-w*dx,-w*dy,z+h]];U+=[[0,1],[1,1],[1,0],[0,0]];F+=[[4*i,4*i+1,4*i+2],[4*i,4*i+2,4*i+3]]
        return np.array(P,float),np.tile([0,1.,0],(8,1)),np.array(U,float),np.array(F),np.ones((8,4))
    a=card(1.5,3.,1.6);shape(f,'Flame','fx','',*a[:4],a[4],flags=FX,al=(4109,0),em=(1,.72,.38,1),emm=1.6,tex='flame');a=card(9,9,1.5);a[4][:,3]=.2;shape(f,'Halo','fx','',*a[:4],a[4],flags=FX,al=(4109,0),em=(1,.55,.25,1),tex='glow');print(run(f,'flame'))
    # a clipboard page: the notes lying about
    r=R2('note');r.b('wood',(-5,-7,0),(5,7,.35));r.b('steel',(-2,5.6,.35),(2,7,1.));r.quad('linen',(-4.5,-6.6,.42),(9,0,0),(0,12.4,0),(0,0,1),20)
    V,Fq=boxvf((-5,-7,0),(5,7,1));f=['root clipboard| 194',dyn(V,Fq,'clipboard',.5,'Book')]
    for m,L in r.m.items():shape(f,f'cb:{m}','lit',m,*[np.concatenate(L[i]) for i in range(4)])
    print(run(f,'clipboard'))
def rooms():
    D=pickle.load(open(ROOT+'/build/ward_ao.pkl','rb'));bx=D['boxes'];lim=dict(reception=(-300,428),hall1=(428,764),ward=(764,1440),observation=None,hall2=(1440,1776),playroom=(1776,2272),dispensary=None,hall3=(2272,2668),bedtime=(2668,3500))
    def owner(lo,hi):
        x,y=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2
        if x>276 and 1100<y<1450:return 'observation'
        if x>307 and 1700<y<2350:return 'dispensary'
        return next(n for n,l in lim.items() if l and l[0]<=y<l[1])
    by={}
    for lo,hi in bx:by.setdefault(owner(lo,hi),[]).append((lo,hi))
    for r in D['rooms']:
        n='ward_'+r['name'];f=[f'root {n}| 130',static_mesh(by[r['name']],n,'MaterialGroundTileVinyl')]
        for m,(P,N,U,F) in r['mesh'].items():
            v=np.clip(.26+.80*r['ao'][m]**.7,0,1);assert len(P)<65000 and len(F)<65000;shape(f,f'{n}:{m}','lit',m,P,N,U,F,None if m in('atlas','lamp') else np.stack([v,v,v,0*v+1],1))
        print(run(f,n),'boxes',len(by[r['name']]))
if __name__=='__main__':
    a=sys.argv[1:] or['mats','him','props','rooms']
    if 'mats' in a:mats()
    if 'him' in a:[him(n) for n in POSE];wearable()
    if 'props' in a:props()
    if 'rooms' in a:rooms()
