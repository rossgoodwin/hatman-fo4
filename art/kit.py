"""Mesh builder shared by the ward and its props (first written for the Skyrim mod). Geometry (by room and material), collision hulls and object placements from one description."""
import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import numpy as np,sys,json,pickle
sys.path.insert(0,ROOT+'/art')
from parts import hat,HATP,bottle,tess,TAU,R as Rot,sstep,noise
SC=dict(plaster=300.,tile=128.,lino=256.,ceil=256.,steel=140.,rubber=100.,redpaint=120.,bluepaint=120.,yellowpaint=120.,atlas=1.,bottle=1.,stone=170.,floor=190.,wood=90.,brass=60.,syrup=240.,linen=110.,wax=40.,blackdoor=120.,syrupbottle=1.,hat=1.)
ST,WO,CL=1570821952,500811281,617099282
class Room:
    def __init__(s,n):s.n=n;s.m={};s.h=[]
    def add(s,mat,P,N,U,F):
        L=s.m.setdefault(mat,[[],[],[],[],0]);L[0].append(P);L[1].append(N);L[2].append(U);L[3].append(F+L[4]);L[4]+=len(P)
    def quad(s,mat,o,a,b,n,t=44,uv0=None,jit=0):
        """parallelogram o + u*a + v*b, normal n, tessellated so baked shading has somewhere to live"""
        o,a,b,n=[np.array(x,float) for x in(o,a,b,n)];la,lb=np.linalg.norm(a),np.linalg.norm(b);nu,nv=max(1,int(np.ceil(la/t))),max(1,int(np.ceil(lb/t)));u,v=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1),indexing='ij');P=o+u[...,None]*a+v[...,None]*b;P=P.reshape(-1,3)
        ax=int(np.argmax(np.abs(n)));k=SC[mat];U=np.stack([P[:,1] if ax==0 else P[:,0],-P[:,2] if ax!=2 else P[:,1]],1)/k
        if mat=='wood' and lb>la: U=U[:,::-1] if ax!=2 or True else U
        i=np.arange((nu+1)*(nv+1)).reshape(nu+1,nv+1);A,B,C,D=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel();F=np.concatenate([np.stack([A,B,C],1),np.stack([A,C,D],1)])
        if np.dot(np.cross(a,b),n)<0:F=F[:,::-1]
        s.add(mat,P,np.tile(n/np.linalg.norm(n),(len(P),1)),U,F)
    def box(s,mat,lo,hi,rot=0,at=(0,0,0),skip='',col=None,t=44):
        lo,hi=np.array(lo,float),np.array(hi,float);d=hi-lo;q=Rot('z',rot);T=lambda p:q@np.array(p,float)+at
        fs={'x':((hi[0],lo[1],lo[2]),(0,d[1],0),(0,0,d[2]),(1,0,0)),'X':((lo[0],lo[1],lo[2]),(0,d[1],0),(0,0,d[2]),(-1,0,0)),'y':((lo[0],hi[1],lo[2]),(d[0],0,0),(0,0,d[2]),(0,1,0)),'Y':((lo[0],lo[1],lo[2]),(d[0],0,0),(0,0,d[2]),(0,-1,0)),'z':((lo[0],lo[1],hi[2]),(d[0],0,0),(0,d[1],0),(0,0,1)),'Z':((lo[0],lo[1],lo[2]),(d[0],0,0),(0,d[1],0),(0,0,-1))}
        for k,(o,a,b,n) in fs.items():
            if k not in skip:s.quad(mat,T(o),q@np.array(a,float),q@np.array(b,float),q@np.array(n,float),t)
        if col:s.hull([T((x,y,z)) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])],col)
    def hull(s,pts,mat=ST):
        from scipy.spatial import ConvexHull
        P=np.array(pts,float);H=ConvexHull(P);pl=[]
        for e in H.equations:
            if not any(np.abs(e-x).max()<1e-3 for x in pl):pl.append(e)
        s.h.append((mat,P[H.vertices],np.array(pl)))
    def surf(s,mat,fn,nu,nv,at=(0,0,0),rot=0,sc=1,ctr=None,tilt=None,uvs=(1,1)):
        P,N,U,F=tess(fn,nu,nv)
        c=P.mean(0) if ctr is None else np.array(ctr)
        q=Rot('z',rot) if tilt is None else Rot('z',rot)@tilt
        if hasattr(sc,'__len__'):sc=np.array(sc,float);N=N/sc;N/=np.linalg.norm(N,axis=1,keepdims=True)
        s.add(mat,((P-HATP if fn is hat else P)*sc)@q.T+at,N@q.T,U*uvs,F)
    def lathe(s,mat,pr,at,n=24,uv=(3,1)):
        r=np.array([p[0] for p in pr],float);z=np.array([p[1] for p in pr],float);L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(r),np.diff(z)))])
        # hard edges: each profile segment gets its own verts
        for a in range(len(pr)-1):
            t=np.linspace(0,TAU,n+1);dr,dz=r[a+1]-r[a],z[a+1]-z[a];l=np.hypot(dr,dz)
            if l<1e-6:continue
            P=np.stack([np.stack([np.sin(t)*x,np.cos(t)*x,0*t+y],1) for x,y in((r[a],z[a]),(r[a+1],z[a+1]))],1).reshape(-1,3);N=np.stack([np.sin(t)*dz/l,np.cos(t)*dz/l,0*t-dr/l],1).repeat(2,0);U=np.stack([(t/TAU*uv[0]).repeat(2),np.tile([L[a],L[a+1]],n+1)/SC[mat]*uv[1]],1);i=np.arange(n)*2;F=np.concatenate([np.stack([i,i+3,i+2],1),np.stack([i,i+1,i+3],1)])
            fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);bad=(fn*N[F[:,0]]).sum(1)<0;F[bad]=F[bad][:,::-1];s.add(mat,P+at,N,U,F)
