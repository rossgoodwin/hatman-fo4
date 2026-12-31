"""Tiling materials for a pre-war children's ward, two centuries later."""
import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys;sys.path.insert(0,ROOT+'/art');from tex import vn,nrm,save,T,TAU;import numpy as np;from scipy.ndimage import gaussian_filter as G
from PIL import Image
S=1024;y,x=np.mgrid[0:S,0:S].astype(np.float32);a,b,c=vn(S,S,8,8,6,1),vn(S,S,90,90,4,2),vn(S,S,3,3,5,3);cl=lambda v:np.clip(v,0,1);L=lambda *q:np.array(q)
def out(n,col,H,gloss,spec=.5,al=None,k=.9):
    save(np.dstack([cl(col)**(1/2.2),np.ones((S,S)) if al is None else al]),n+'_d.png');save(np.dstack([nrm(H,k,k),np.ones((S,S))]),n+'_n.png');g=np.broadcast_to(np.asarray(gloss,float),(S,S));s=np.broadcast_to(np.asarray(spec,float),(S,S));save(np.dstack([s,g,0*g]),n+'_s.png')
def grid(n,m,gap,seed):
    r=np.random.default_rng(seed);w,h=S/n,S/m;i=(x//w).astype(int);j=(y//h).astype(int);e=np.minimum.reduce([x%w,w-x%w,y%h,h-y%h]);return cl(e/gap),r.uniform(0,1,(m,n))[j,i],i,j
grime=cl((c-.50)*3.2);chip=lambda sd,t,sh=9:cl((vn(S,S,7,7,6,sd)-t)*sh)
# painted plaster, cream over grey, letting go of the wall
ch=chip(21,.62,16);ed=cl(G(ch,3)-ch*.8)*1.4;v=(.62+.12*a)[...,None]*L(.98,.90,.72);base=v*(1-.55*grime[...,None])*(1-.35*cl((vn(S,S,3,40,4,8)-.5)*3)[...,None]);out('plaster',base*(1-ch[...,None])+(.20+.10*b)[...,None]*L(1,.97,.92)*ch[...,None]-.12*ed[...,None],a*5+b*1.2-ch*11,.22*(1-ch)+.05,.3)
# mint glazed tile
g,t,i,j=grid(8,8,5,4);miss=(t>.955);v=(.40+.16*t+.05*a)[...,None]*L(.62,1.0,.82);v=v*(1-.6*grime[...,None]);crack=cl(1-np.abs(vn(S,S,6,6,5,31)-.5)*70)*(t<.3);v=v*(1-.6*crack[...,None]);v=np.where(miss[...,None],(.17+.08*b)[...,None]*L(1,.95,.85),v);gr=(.12+.05*b)[...,None]*L(1,.93,.8);out('tile',v*g[...,None]+gr*(1-g[...,None]),g**.5*9*(1-miss)+b*(.6+2.5*miss)+(t-.5)*x%128*.0,.82*g*(1-miss)*(1-.6*grime)+.08,.55*g+.1)
# linoleum, checked, worn along where small feet went
g,t,i,j=grid(8,8,1.6,9);k=(i+j)%2;v=np.where(k[...,None],L(.60,.55,.43),L(.44,.13,.17))*(.72+.2*t+.25*a)[...,None];wear=cl((vn(S,S,4,4,5,14)-.48)*3.5);v=v*(1-.42*wear[...,None])+L(.12,.105,.085)*wear[...,None]*.7;st=cl((vn(S,S,3,3,6,77)-.66)*12);v=v*(1-st[...,None])+L(.40,.045,.12)*(.5+.6*a[...,None])*st[...,None];out('lino',v*(.35+.65*g[...,None]),g*3+a*2+b*.6+st*2,.60*(1-wear)*(1-st)+st*.95+.1,.4+.3*st)
# acoustic ceiling
g,t,i,j=grid(4,4,7,5);pin=(np.sin(x*TAU/21)*np.sin(y*TAU/21)>.72)*1.;w=cl((vn(S,S,3,3,6,41)-.55)*5);v=(.56+.1*t+.08*a-.3*pin)[...,None]*L(1,.96,.86);v=v*(1-.62*w[...,None]*L(.55,.8,1));out('ceil',v*(.25+.75*g[...,None]),g*8-pin*3+b,.05,.1)
# enamelled steel: beds, frames, cabinets
r_=chip(51,.60,14);v=(.66+.10*a)[...,None]*L(.93,.97,.92);ru=(.16+.14*b)[...,None]*L(1,.46,.20);out('steel',v*(1-.45*grime[...,None])*(1-r_[...,None])+ru*r_[...,None],a*1.5-r_*5+b*r_*4,.72*(1-r_)+.12,.7*(1-r_)+.15)
v=(.26+.2*vn(S,S,90,3,5,11))[...,None]*L(1.,.62,.36);out('wood',v*(1-.4*grime[...,None]),vn(S,S,90,3,5,11)*8,.35,.3)
v=(.58+.2*a)[...,None]*L(.98,.94,.84)*(1-.5*grime[...,None]);str_=((x//64)%4==0)*1.;out('linen',v*(1-str_[...,None]*L(.05,.35,.35)),b*3+vn(S,S,10,30,4,41)*9,.06,.1)
w=vn(S,S,5,5,4,31);w2=vn(S,S,14,14,3,32);out('syrup',np.stack([.50+.30*w,.035+.05*w*w2,.13+.12*w],-1),w*22+w2*8,.97,1.)
v=(.030+.03*a)[...,None]*L(1,1,1.04);out('rubber',v,b*3,.4,.3)
for n,cc in(('redpaint',L(.55,.10,.13)),('bluepaint',L(.12,.30,.48)),('yellowpaint',L(.72,.50,.12))):h=chip(60+len(n),.60,14);out(n,(cc*(.75+.4*a[...,None]))*(1-h[...,None])*(1-.4*grime[...,None])+(.3+.2*b)[...,None]*L(1,.75,.5)*h[...,None],a-h*4,.45*(1-h)+.05,.4)
v=.62*(.75+.35*a);out('wax',np.stack([v,v*.86,v*.62],-1),vn(S,S,3,40,4,51)*8,.45,.3)
# atlas: age it, keep alpha
at=np.asarray(Image.open(T+'atlas.png')).astype(np.float32)/255;q=vn(2048,2048,14,14,6,3);f=cl((vn(2048,2048,6,6,5,4)-.5)*3);rgb=at[...,:3]**2.2*(.60+.55*q[...,None])*(1-.35*f[...,None]*L(.5,.8,1));m=at[...,3]*np.where(q>.70,.0,1)**1;al=np.where(np.add.outer(np.arange(2048)//512*4,np.arange(2048)//512)==11,at[...,3],at[...,3]);save(np.dstack([rgb**(1/2.2),al]),'atlas_d.png');save(np.dstack([nrm(q*5+vn(2048,2048,300,300,2,8)),np.ones((2048,2048))]),'atlas_n.png');save(np.dstack([0*q+.2,0*q+.25,0*q]),'atlas_s.png')
# the bottle: bottle.v runs base to lip
from parts import bp
z=1024;V=np.linspace(0,1,z)[:,None]*np.ones((1,z));U=np.ones((z,1))*np.linspace(0,1,z);LL=np.concatenate([[0],np.cumsum(np.hypot(np.diff(bp[0]),np.diff(bp[1])))]);Z=np.interp(V*LL[-1],LL,bp[1]);med=vn(z,z,10,10,5,3);fi=vn(z,z,120,120,3,4)
liq=G((Z<9.4).astype(np.float32),3);col=np.stack([.34+.44*liq,.05+.06*liq,.13+.13*liq],-1)*(.8+.35*med[...,None]);cap=((Z>12.6)|(V>.93)).astype(np.float32);col=col*(1-cap[...,None])+np.stack([.80+0*V,.74+0*V,.60+0*V],-1)*(.7+.3*med[...,None])*cap[...,None];gl=.95*(1-.4*cap);H=med*2+np.sin(U*TAU*40)*cap*3
ys=[int(np.argmin(np.abs(np.where(V[:,0]>.1,Z[:,0],99)-q))) for q in(2.0,8.0)];y0,y1=ys;lh=y1-y0;lw=470;la=np.asarray(Image.open(T+'label.png').convert('RGBA').resize((lw,lh),Image.LANCZOS)).astype(np.float32)[::-1,::-1]/255
for x0 in(256-lw//2,768-lw//2):
    sl=np.s_[y0:y1,x0:x0+lw];ag=(.72+.4*med[sl])[...,None]*L(1,.97,.88);wn=cl((vn(lh,lw,9,9,5,x0)-.17)*9);col[sl]=col[sl]*(1-wn[...,None])+la[...,:3]**2.2*ag*wn[...,None];gl[sl]=gl[sl]*(1-wn)+.18*wn;H[sl]+=wn*4
S=z;out('bottle',col,G(H,.6),gl,.8)
o=Image.new('RGB',(1500,900))
for i,n in enumerate('plaster tile lino ceil steel wood linen syrup rubber redpaint bluepaint yellowpaint bottle atlas'.split()):o.paste(Image.open(T+n+'_d.png').convert('RGB').resize((300,300)),(i%5*300,i//5*300))
o.save(ROOT+'/art/render/tex.png')
