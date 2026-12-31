"""Merriweather Pediatric Annex, Sublevel B: geometry, collision boxes, navmesh and placements from one description. +Y is deeper."""
import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys,pickle;sys.path.insert(0,ROOT+'/art');from kit import *;import numpy as np
WT=16.;REFS=[];LIGHTS=[];BOX=[];FLOOR=[];BLOCK=[];rg=np.random.default_rng(19)
def ref(base,p,rot=0.,scale=1.,**k):REFS.append(dict(base=base,p=[float(v) for v in p],rot=float(rot),scale=scale,**k))
def light(p,kind,radius,**k):LIGHTS.append(dict(p=[float(v) for v in p],kind=kind,radius=radius,**k))
def solid(lo,hi,nav=True):
    lo,hi=np.minimum(lo,hi).astype(float),np.maximum(lo,hi).astype(float);BOX.append((lo,hi))
    if nav and lo[2]<90 and hi[2]>12:BLOCK.append((lo[0],lo[1],hi[0],hi[1]))
class R2(Room):
    def b(s,mat,lo,hi,col=False,skip='',t=60):
        lo,hi=np.minimum(lo,hi),np.maximum(lo,hi);s.box(mat,lo,hi,skip=skip,t=t)
        if col:solid(lo,hi)
def bottle_(r,at,rot=0,n=12):r.surf('bottle',bottle,n,13,at,rot,.92)
def hat_(r,at,rot=0,sc=1.,tilt=None,n=(26,18)):r.surf('hat',hat,*n,at,rot,sc,tilt=tilt)
CELL={n:i for i,n in enumerate('ad spoon rules sign c_family c_bed c_hole c_salem c_many eye growth hop brim brim2 scream exit'.split())}
def decal(r,name,c,n,w,h=None,sub=None,roll=0.):
    """c centre on the wall, n wall normal ('x','X','y','Y','z')"""
    h=h or w;i=CELL[name];u0,v0=(i%4)/4,(i//4)/4;u1,v1=u0+.25,v0+.25
    if sub is not None:v0,v1=v0+sub*.0625,v0+(sub+1)*.0625
    e=.0015;u0+=e;u1-=e;v0+=e;v1-=e;N=dict(x=(1,0,0),X=(-1,0,0),y=(0,1,0),Y=(0,-1,0),z=(0,0,1))[n];N=np.array(N,float)
    up=np.array([0,0,1.]) if n!='z' else np.array([np.sin(roll),np.cos(roll),0]);rt=np.cross(up,N)
    if n!='z' and roll:up,rt=up*np.cos(roll)+rt*np.sin(roll),rt*np.cos(roll)-up*np.sin(roll)
    c=np.array(c,float)+N*.6;P=np.array([c-rt*w/2-up*h/2,c+rt*w/2-up*h/2,c+rt*w/2+up*h/2,c-rt*w/2+up*h/2]);r.add('atlas',P,np.tile(N,(4,1)),np.array([[u0,v1],[u1,v1],[u1,v0],[u0,v0]]),np.array([[0,1,2],[0,2,3]]))
def wall(r,ax,at,n,a0,a1,h,ops=(),wain=68,z=0.):
    """one interior wall. ax 'x' = plane x=at running along y. ops = [(centre,width,top,sill)]"""
    def P(a,q,d=0):return (at+d*n,a,q) if ax=='x' else (a,at+d*n,q)
    N=(n,0,0) if ax=='x' else (0,n,0);cuts=sorted(ops);segs=[];cur=a0
    def pane(l,rr,p,q):
        if rr-l<.5 or q-p<.5:return
        for m,pp,qq in(('tile',p,min(q,wain)),('plaster',max(p,wain),q)):
            if qq-pp>.5:r.quad(m,P(l,pp),np.subtract(P(rr,pp),P(l,pp)),(0,0,qq-pp),N,60)
        solid(P(l,p),P(rr,q,-WT))
    for c,w,top,sill in cuts:
        pane(cur,c-w/2,z,h);pane(c-w/2,c+w/2,top,h);pane(c-w/2,c+w/2,z,sill);cur=c+w/2
        # steel frame through the full wall thickness, reveals included
        for s in(-1,1):
            e=c+s*w/2;r.b('steel',P(e,sill,2.5),P(e+s*7,top+7,-WT/2),skip='')
            r.quad('steel',P(e,sill,0),np.subtract(P(e,sill,-WT),P(e,sill,0)),(0,0,top-sill),(0,-s,0) if ax=='x' else (-s,0,0),60)
        r.b('steel',P(c-w/2,top,2.5),P(c+w/2,top+7,-WT/2));r.quad('steel',P(c-w/2,top,0),np.subtract(P(c+w/2,top,0),P(c-w/2,top,0)),np.subtract(P(c,top,-WT),P(c,top,0)),(0,0,-1),60)
        if sill>z:r.b('steel',P(c-w/2-6,sill-5,6),P(c+w/2+6,sill,-WT))
        else:r.quad('lino',P(c-w/2,z,0),np.subtract(P(c+w/2,z,0),P(c-w/2,z,0)),np.subtract(P(c,z,-WT),P(c,z,0)),(0,0,1),60);FLOOR.append((min(P(c-w/2,0)[0],P(c+w/2,0,-WT)[0])-1,min(P(c-w/2,0)[1],P(c+w/2,0,-WT)[1])-1,max(P(c-w/2,0)[0],P(c+w/2,0,-WT)[0])+1,max(P(c-w/2,0)[1],P(c+w/2,0,-WT)[1])+1))
    pane(cur,a1,z,h)
    # chair rail and skirting, broken at the doorways
    cur=a0
    for c,w,top,sill in cuts+[(a1+1e3,2e3,0,0)]:
        e=min(c-w/2-7,a1)
        if e-cur>2:r.b('wood',P(cur,wain,0),P(e,wain+5,2.2));r.b('rubber',P(cur,0,0),P(e,8,1.2))
        cur=c+w/2+7
        if sill>0 and c<a1:r.b('rubber',P(c-w/2-7,0,0),P(c+w/2+7,8,1.2))
def shell(r,x0,x1,y0,y1,h,front=(),back=(),left=(),right=(),wain=68):
    r.quad('lino',(x0,y0,0),(x1-x0,0,0),(0,y1-y0,0),(0,0,1),60);r.quad('ceil',(x0,y0,h),(x1-x0,0,0),(0,y1-y0,0),(0,0,-1),60)
    solid((x0-WT,y0-WT,-24),(x1+WT,y1+WT,0),False);solid((x0-WT,y0-WT,h),(x1+WT,y1+WT,h+16),False);FLOOR.append((x0,y0,x1,y1))
    wall(r,'y',y1,-1,x0,x1,h,front,wain);wall(r,'y',y0,1,x0,x1,h,back,wain);wall(r,'x',x0,1,y0,y1,h,left,wain);wall(r,'x',x1,-1,y0,y1,h,right,wain)
    r.x=(x0,x1,y0,y1,h)
def tubelight(r,x,y,h,lit=True,rot=0,kind='cold',rad=420):
    w,d=((12,46),(46,12))[rot];r.b('steel',(x-w,y-d,h-7),(x+w,y+d,h),skip='z')
    for s in(-1,1):
        o=5*s;a=(x+(o if not rot else 0),y+(o if rot else 0));r.b('lamp' if lit else 'linen',(a[0]-(1.6 if not rot else 42),a[1]-(42 if not rot else 1.6),h-10),(a[0]+(1.6 if not rot else 42),a[1]+(42 if not rot else 1.6),h-7),skip='z')
    if lit:light((x,y,h-26),kind,rad)
def childbed(r,x,y,s,i,made=True):
    """head against the side wall; s=+1 east wall"""
    hx,fx=x+s*44,x-s*44
    for px,hh in((hx,52),(fx,38)):
        for yy in(-21,21):r.lathe('steel',[(1.5,0),(1.5,hh),(2.4,hh+1),(2.0,hh+4),(.01,hh+5)],(px,y+yy,0),8)
        for zz in(24,hh-3):r.b('steel',(px-1,y-21,zz),(px+1,y+21,zz+2))
        for k in range(1,5):r.b('steel',(px-.6,y-21+k*8.4-.6,24),(px+.6,y-21+k*8.4+.6,hh-3),skip='zZ')
    for yy in(-21,21):r.b('steel',(x-44,y+yy-1,20),(x+44,y+yy+1,24))
    r.b('linen',(x-42,y-19,22),(x+42,y+19,31),t=30);r.b('linen',(hx-s*4,y-15,31),(hx-s*22,y+15,36.5),t=20)
    hat_(r,(hx-s*13,y,38),rg.uniform(0,6),.62,n=(20,14));r.b('bluepaint',(fx+s*2,y-20.5,24),(fx+s*46,y+20.5,32.4),t=20);solid((x-46,y-22,0),(x+46,y+22,33))
    r.b('steel',(hx-1,y-30-9,0),(hx-s*20,y-30+7,26));solid((hx-1,y-39,0),(hx-s*20,y-23,26))   # bedside locker
def chair(r,x,y,rot,mat,k=1.):
    at=(x,y,0);B=lambda lo,hi,m:r.box(m,np.array(lo)*k,np.array(hi)*k,rot,at)
    for a in(-9,7):
        for b in(-9,7):B((a,b,0),(a+2,b+2,17),'steel')
    B((-10,-10,17),(10,10,19.5),mat);B((-10,-10,19.5),(-8,-8,38),'steel');B((8,-10,19.5),(10,-8,38),'steel');B((-10,-10.5,28),(10,-8.5,38),mat)
def table(r,x0,y0,x1,y1,h,mat='wood',top=4):
    r.b(mat,(x0,y0,h-top),(x1,y1,h))
    for a in(x0+2,x1-6):
        for b in(y0+2,y1-6):r.b('steel',(a,b,0),(a+4,b+4,h-top),skip='zZ')
    solid((x0,y0,0),(x1,y1,h))
def desk(r,x0,y0,x1,y1,h=52):
    r.b('wood',(x0,y0,h-4),(x1,y1,h));xs=(x0+3,x0+27,x1-27,x1-3) if x1-x0>y1-y0 else None
    if xs:
        for a,b in((xs[0],xs[1]),(xs[2],xs[3])):r.b('steel',(a,y0+3,0),(b,y1-3,h-4),skip='z')
    else:
        for a,b in((y0+3,y0+27),(y1-27,y1-3)):r.b('steel',(x0+3,a,0),(x1-3,b,h-4),skip='z')
    solid((x0,y0,0),(x1,y1,h))
def shelves(r,x,y,rot,w=120,h=140,lv=5,fill=.8,take=(),deep=18):
    q=Rot('z',rot);at=np.array([x,y,0.]);B=lambda m,lo,hi:r.box(m,lo,hi,rot,at)
    for sx in(-w/2,w/2-3):B('steel',(sx,0,0),(sx+3,deep,h))
    B('steel',(-w/2,0,0),(w/2,1,h));n=int((w-12)/9.4)
    for l in range(lv):
        zz=6+l*(h-10)/lv;B('steel',(-w/2+3,1,zz-2),(w/2-3,deep-.5,zz))
        for i in range(n):
            px=-w/2+9+i*9.4
            if (l,i) in take:ref('Syrup',q@np.array([px,deep*.55,zz+6.9])+at,rot);continue
            if rg.random()<fill:bottle_(r,q@np.array([px+rg.uniform(-.8,.8),deep*.42,zz])+at,rg.uniform(0,6),10)
    B('steel',(-w/2,0,h),(w/2,deep,h+3));c=np.array([q@np.array(p)+at for p in((-w/2,0,0),(w/2,deep,h+3.))]);solid(c.min(0),c.max(0))
def candles(r,x,y,z,n=4,seed=0,lit=True):
    g=np.random.default_rng(seed)
    for i in range(n):
        a=g.uniform(0,TAU);d=g.uniform(3,9) if i else 0;h=g.uniform(4,14);q=g.uniform(1.1,1.8);p=(x+np.cos(a)*d,y+np.sin(a)*d,z);r.lathe('wax',[(q*1.9,0),(q*1.1,.8),(q,h),(q*.75,h-.3),(.01,h-.7)],p,10,(1,1));ref('Flame',(p[0],p[1],z+h+1.6),g.uniform(0,6))
    if lit:light((x,y,z+34),'warm',230)
def blocks(r,x,y,word,rot=0.):
    q=Rot('z',rot)
    for i,ch in enumerate(word):
        p=q@np.array([i*9.,0,0]);r.box(('redpaint','bluepaint','yellowpaint')[i%3],(-3.6,-3.6,0),(3.6,3.6,7.2),rot+rg.uniform(-.25,.25),(x+p[0],y+p[1],0))
def terminal(name,x,y,z,rot):ref(name,(x,y,z),rot,persist=True)
def build():
    A=[];SC['lamp']=60.
    # 1 -- RECEPTION
    r=R2('reception');shell(r,-220,220,0,420,190,front=[(0,104,150,0)]);A.append(r)
    r.b('steel',(-34,0,0),(34,3,146));r.b('steel',(-42,0,0),(-34,6,154));r.b('steel',(34,0,0),(42,6,154));r.b('steel',(-42,0,146),(42,6,154));ref('ExitDoor',(0,4,0),0.,persist=True,name='ExitDoor');ref('XMarkerHeading',(0,74,2),0.,persist=True,name='EntryMarker')
    decal(r,'sign',(0,419.6,170) if 0 else (-132,419.4,118),'Y',86);decal(r,'ad',(-219.4,120,118),'x',74);decal(r,'spoon',(-219.4,290,118),'x',74);decal(r,'growth',(219.4,70,96),'X',92,190);decal(r,'brim',(130,419.4,122),'Y',110)
    desk(r,60,236,204,276);terminal('TermDesk',150,256,52,0.);chair(r,150,306,np.pi,'redpaint');bottle_(r,(80,250,52));bottle_(r,(90,262,52));ref('Syrup',(74,262,58.9),0);ref('Note1',(110,258,52.6),.3)
    for i,(x,y,a) in enumerate([(-196,80,-np.pi/2),(-196,130,-np.pi/2),(-196,180,-np.pi/2),(-196,250,-np.pi/2),(-196,300,-np.pi/2),(-196,350,-np.pi/2)]):chair(r,x,y,a,('redpaint','bluepaint','yellowpaint')[i%3],.8);hat_(r,(x,y,17.6),rg.uniform(0,6),.55,n=(18,12)) if i!=4 else 0
    solid((-206,64,0),(-184,366,17));tubelight(r,-90,150,190);tubelight(r,100,320,190);tubelight(r,-90,340,190,False);table(r,-60,180,-6,214,20,'yellowpaint',3);blocks(r,-52,150,'HUSH',.1);ref('Wheelchair',(168,120,0),.7);ref('Raider',(60,350,2),3.4,persist=True);ref('Raider',(-110,250,2),2.6,persist=True)
    # hall
    def hall(n,x0,x1,y0,y1,h,decs):
        q=R2(n);shell(q,x0,x1,y0,y1,h,front=[((x0+x1)/2,x1-x0-.02,h-.02,0)] if 0 else [],back=[]);return q
    def corridor(n,x0,x1,y0,y1,h=150,dw=104):
        q=R2(n);c=(x0+x1)/2;q.quad('lino',(x0,y0,0),(x1-x0,0,0),(0,y1-y0,0),(0,0,1),60);q.quad('ceil',(x0,y0,h),(x1-x0,0,0),(0,y1-y0,0),(0,0,-1),60);solid((x0-WT,y0-WT,-24),(x1+WT,y1+WT,0),False);solid((x0-WT,y0,h),(x1+WT,y1,h+16),False);FLOOR.append((x0,y0,x1,y1));wall(q,'x',x0,1,y0,y1,h);wall(q,'x',x1,-1,y0,y1,h)
        for y,m in((y0,1),(y1,-1)):   # shoulders between a 120 corridor and a 104 doorway
            for a,b in((x0,c-dw/2),(c+dw/2,x1)):q.quad('plaster',(a,y,0),(b-a,0,0),(0,0,h),(0,m,0),60);
        return q
    r=corridor('hall1',-60,60,436,756);A.append(r);decal(r,'exit',(-59.4,560,112),'x',70,18,0);decal(r,'rules',(59.4,600,100),'X',74);decal(r,'c_family',(-59.4,660,84),'x',34,roll=.06);decal(r,'c_many',(-59.4,702,90),'x',34,roll=-.08);tubelight(r,0,540,150,rad=330);tubelight(r,0,700,150,False)
    # 2 -- WARD
    r=R2('ward');shell(r,-270,270,772,1432,190,front=[(0,104,150,0)],back=[(0,104,150,0)],right=[(1290,170,132,52)]);A.append(r)
    for i in range(5):
        for s in(-1,1):
            y=848+i*104
            if s>0 and i==4:continue
            childbed(r,s*221,y,s,i)
            if i in(1,3) or (s<0 and i==2):bottle_(r,(s*254,y-32,26),rg.uniform(0,6))
    ds=['c_bed','c_family','c_salem','c_hole','c_many','c_bed','c_family','c_salem','c_hole']
    for i,(d,p) in enumerate(zip(ds,[(-1,896),(-1,1000),(-1,1104),(-1,1210),(1,896),(1,1000),(1,1104),(-1,800),(1,800)])):decal(r,d,(p[0]*269.4,p[1],104+(i*7)%11),'x' if p[0]<0 else 'X',36,roll=rg.uniform(-.1,.1))
    decal(r,'eye',(-160,1431.4,112),'Y',84);decal(r,'brim2',(150,1431.4,122),'Y',104);decal(r,'rules',(150,772.6,112),'y',70);decal(r,'spoon',(-150,772.6,112),'y',70);desk(r,-240,1330,-96,1372);terminal('TermNurse',-170,1352,52,0.);chair(r,-170,1404,np.pi,'bluepaint');ref('Note2',(-120,1350,52.6),.2);ref('Syrup',(-214,1346,58.9),0);ref('IVstand',(150,900,0),.4);ref('IVstand',(-150,1115,0),2.);ref('Wheelchair',(60,1130,0),2.4);ref('XMarkerHeading',(-160,1104,2),-np.pi/2,persist=True,name='WakeMarker')
    for y,l in((870,True),(1080,False),(1290,True)):tubelight(r,0,y,190,l,rad=470)
    light((-215,1056,70),'pink',190);light((215,952,70),'pink',190)
    # observation: he used the window too
    r=R2('observation');shell(r,286,476,1200,1380,170,left=[(1290,170,132,52)]);A.append(r);chair(r,330,1250,np.pi/2,'redpaint');chair(r,330,1340,np.pi/2,'redpaint');table(r,420,1220,470,1360,44);ref('Filing',(440,1190+22,0),0) if 0 else None;light((400,1290,130),'pink',260);decal(r,'c_many',(475.4,1290,100),'X',40);ref('Watcher',(392,1290,0),np.pi/2,persist=True,name='ObsWatcher')
    r=corridor('hall2',-60,60,1448,1768);A.append(r);decal(r,'exit',(59.4,1560,112),'X',70,18,1);decal(r,'exit',(59.4,1560,92),'X',70,18,2);decal(r,'brim',(-59.4,1620,92),'x',88);tubelight(r,0,1600,150,rad=330);candles(r,-44,1740,0,4,3)
    # 3 -- PLAYROOM
    r=R2('playroom');shell(r,-300,300,1784,2264,210,front=[(0,104,150,0)],back=[(0,104,150,0)],right=[(2024,104,150,0)]);A.append(r)
    decal(r,'scream',(-299.4,2024,118),'x',300,170);decal(r,'hop',(150,1880,0),'z',110);decal(r,'growth',(299.4,1840,96),'X',92,190);decal(r,'eye',(170,2263.4,112),'Y',70);decal(r,'c_hole',(-140,2263.4,100),'Y',40);decal(r,'c_salem',(-190,2263.4,104),'Y',40,roll=.07);decal(r,'c_bed',(-240,2263.4,98),'Y',40,roll=-.05)
    table(r,-170,1960,-50,2030,24,'yellowpaint',3)
    for x,y,a,m in((-140,1944,0,'redpaint'),(-84,1944,0,'bluepaint'),(-140,2048,np.pi,'bluepaint'),(-84,2048,np.pi,'redpaint')):chair(r,x,y,a+np.pi if 0 else a+np.pi,m,.75);hat_(r,(x,y,16.6),rg.uniform(0,6),.55,n=(18,12))
    hat_(r,(-110,1995,25.6),.4,1.,n=(40,26));blocks(r,-210,2130,'FIVE',.2);blocks(r,40,2120,'COUNT',-.3);blocks(r,-240,1830,'NO',1.2);ref('Note3',(-70,2000,24.8),.7)
    # rocking horse, made for someone small
    for s in(-1,1):r.surf('redpaint',lambda u,v,s=s:np.stack([200+(u-.5)*76,2180+s*9+(v-.5)*3,3+((u-.5)*2)**2*9+0*v],-1),16,1)
    r.b('redpaint',(180,2171,18),(222,2189,30));r.b('redpaint',(214,2175,28),(228,2185,48));r.b('redpaint',(222,2176,42),(240,2184,51))
    for a in(184,214):
        for b in(2172,2185):r.b('wood',(a,b,5),(a+4,b+3,19))
    solid((165,2166,0),(240,2194,50));tubelight(r,-120,1900,210,rad=470);tubelight(r,140,2140,210,False);candles(r,-20,2230,0,5,4) if 0 else candles(r,-90,2236,0,5,4);ref('Raider',(60,2060,2),3.9,persist=True)
    # 4 -- DISPENSARY
    r=R2('dispensary');shell(r,316,776,1784,2264,210,left=[(2024,104,150,0)]);A.append(r)
    shelves(r,420,1784.5,0,seed_ := 150,take=((1,3),(2,8))) if 0 else shelves(r,430,1784.5,0,150,take=((1,3),(2,8)));shelves(r,600,1784.5,0,150,take=((2,5),));shelves(r,775.5,1900,np.pi/2,150,take=((1,9),(3,2)));shelves(r,775.5,2150,np.pi/2,150,take=((2,4),))
    for x in(440,560):   # mixing vats, still warm
        r.lathe('steel',[(34,0),(34,6),(30,8),(38,20),(42,60),(40,84),(43,86),(43,90),(38,90),(37,78)],(x,2190,0),28,(4,1));r.lathe('syrup',[(37,80),(.01,81)],(x,2190,0),28,(1,1));solid((x-40,2150,0),(x+40,2230,90));light((x,2190,112),'pink',250);r.b('steel',(x-3,2190-3,90),(x+3,2193,210),skip='zZ');r.b('steel',(x-26,2189,86),(x+26,2191,96))
    desk(r,640,2020,776-90+44,2064) if 0 else desk(r,560,2000,704,2044);terminal('TermDoctor',632,2022,52,0.);chair(r,632,2076,np.pi,'bluepaint');ref('Note4',(676,2020,52.6),.1);ref('Syrup',(584,2016,58.9),0);decal(r,'ad',(775.4,2026,130),'X',64);decal(r,'spoon',(660,2263.4,120),'Y',70);tubelight(r,520,1900,210,rad=430);tubelight(r,640,2140,210,False);ref('Raider',(500,2060,2),4.2,persist=True);ref('Raider',(700,2110,2),3.6,persist=True);ref('Gurney',(380,2130,0),0.)
    r=corridor('hall3',-60,60,2280,2660);A.append(r);decal(r,'exit',(-59.4,2380,112),'x',70,18,3);decal(r,'brim2',(59.4,2470,92),'X',88);candles(r,-44,2440,0,5,6);candles(r,44,2590,0,5,7);[hat_(r,(s*52,y,0.6),rg.uniform(0,6),rg.uniform(.6,1),n=(18,12)) for s,y in((-1,2320),(1,2360),(1,2420),(-1,2510),(-1,2560),(1,2530))]
    # 5 -- BEDTIME
    r=R2('bedtime');shell(r,-400,400,2676,3396,380,back=[(0,104,150,0)],wain=92);A.append(r);cy=3130
    for hw,hh in((190,12),(150,24)):r.b('wood',(-hw,cy-hw*.8,hh-12),(hw,cy+hw*.8,hh));BOX.append((np.array([-hw,cy-hw*.8,hh-12.]),np.array([hw,cy+hw*.8,float(hh)])))
    # the one bed, the lamp, the cup
    B=lambda m,lo,hi,c=False:r.b(m,(lo[0],lo[1]+cy,lo[2]+24),(hi[0],hi[1]+cy,hi[2]+24),c)
    for y,h in((58,58),(-58,40)):
        for x in(-26,26):r.lathe('steel',[(2,0),(2,h),(3,h+1),(2.4,h+5),(.01,h+6)],(x,cy+y,24),10)
        B('steel',(-26,y-1,h-4),(26,y+1,h-1));B('steel',(-26,y-1,26),(26,y+1,29));[B('steel',(-26+k*7.4-.7,y-.7,29),(-26+k*7.4+.7,y+.7,h-4)) for k in range(1,7)]
    B('steel',(-27,-58,20),(-25,58,24));B('steel',(25,-58,20),(27,58,24));B('linen',(-24,-56,22),(24,56,34));B('linen',(-18,32,34),(18,54,41));B('bluepaint',(-25.5,-56,24),(25.5,14,35.6));solid((-28,cy-60,24),(28,cy+60,60));table_=(44,cy+30,76,cy+62);r.b('wood',(44,cy+30,24),(76,cy+62,52));solid((44,cy+30,24),(76,cy+62,52));ref('Spoonful',(60,cy+46,76.2-24+0),0.,persist=True,name='Spoonful')
    hat_(r,(0,cy-10,300),.0,7.0,n=(56,34));[r.b('rubber',(x-1,y-1,330),(x+1,y+1,380),skip='zZ') for x,y in((-50,cy-50),(50,cy-50),(0,cy+50))]
    for row,yy in enumerate((2790,2850,2910)):
        for i in range(8):
            x=(-3.5+i)*62+(12 if row%2 else 0)
            if abs(x)<46:continue
            chair(r,x,yy,np.pi+np.pi,('redpaint','bluepaint','yellowpaint')[(i+row)%3],.8)
            if rg.random()<.72:hat_(r,(x,yy,17.6),rg.uniform(0,6),.55,n=(16,11))
            solid((x-9,yy-9,0),(x+9,yy+9,18))
    for i,(x,y) in enumerate(((-170,2990),(170,2990),(-210,3270),(210,3270),(-90,3010),(90,3010))):candles(r,x,y,24 if abs(x)<150 and 0 else 12.05 if abs(x)<190 and y>cy-152 else 0,6,20+i,i<4)
    decal(r,'brim',(0,3395.4,230),'Y',300);decal(r,'brim2',(-399.4,2900,170),'x',170);decal(r,'brim2',(399.4,2900,170),'X',170);decal(r,'c_many',(-399.4,3200,130),'x',90);decal(r,'c_many',(399.4,3200,130),'X',90);light((0,cy,250),'warm',520,name='BedLight',persist=True);light((0,3340,200),'pink',470);light((0,2740,200),'cold',360)
    shelves(r,-270,3395.5,np.pi,170,take=((1,5),(2,9)));shelves(r,270,3395.5,np.pi,170,take=((1,8),(3,3)));ref('RaiderBoss',(0,2990,14),np.pi,persist=True,name='Boss');ref('Raider',(-250,3050,2),2.6,persist=True);ref('Raider',(250,3050,2),3.7,persist=True);ref('BrimChest',(-330,2730,0),np.pi/4,persist=True,name='Chest');ref('Watcher',(0,cy+100,24),np.pi,1.15,persist=True,name='Host',disabled=True);ref('Note5',(-10,cy-30,60),.2)
    out=[]
    for r in A:
        m={k:tuple(np.concatenate(L[i]) for i in range(4)) for k,L in r.m.items()};out.append(dict(name=r.n,mesh=m))
    return out
# ---- navmesh: a clean grid of right triangles over everything walkable
def nav(step=26.,pad=17.):
    fx=np.array(FLOOR);x0,y0=fx[:,0].min(),fx[:,1].min();nx=int((fx[:,2].max()-x0)/step)+2;ny=int((fx[:,3].max()-y0)/step)+2;ok=np.zeros((nx+1,ny+1),bool);H=np.zeros((nx+1,ny+1))
    X=x0+step*np.arange(nx+1)
    # keep column 0 of the grid on the corridor centre line so doorways are always sampled
    X=X-((X[np.argmin(np.abs(X))]));Y=y0+step*np.arange(ny+1);gx,gy=np.meshgrid(X,Y,indexing='ij')
    ins=lambda px,py:np.any([(px>=a-1e-6)&(px<=c+1e-6)&(py>=b-1e-6)&(py<=d+1e-6) for a,b,c,d in FLOOR],0)
    ok=ins(gx,gy)
    for dx in(-pad,0,pad):
        for dy in(-pad,0,pad):ok&=ins(gx+dx,gy+dy)
    for a,b,c,d in BLOCK:ok&=~((gx>a-pad)&(gx<c+pad)&(gy>b-pad)&(gy<d+pad))
    for lo,hi in BOX:
        if 5<hi[2]<=24.5 and hi[0]-lo[0]>200:H=np.where((gx>=lo[0])&(gx<=hi[0])&(gy>=lo[1])&(gy<=hi[1]),np.maximum(H,hi[2]),H)
    q=ok[:-1,:-1]&ok[1:,:-1]&ok[1:,1:]&ok[:-1,1:]
    # keep the component that holds the entrance
    from scipy.ndimage import label;lb,n=label(q);i=np.argmin(np.abs(X-13));j=np.argmin(np.abs(Y-90));q=lb==lb[i,j];vid=-np.ones(ok.shape,int);V=[];T=[];
    def v(i,j):
        if vid[i,j]<0:vid[i,j]=len(V);V.append((gx[i,j],gy[i,j],H[i,j]))
        return vid[i,j]
    own={}
    for i,j in zip(*np.nonzero(q)):
        a,b,c,d=v(i,j),v(i+1,j),v(i+1,j+1),v(i,j+1);T.append((a,b,c));T.append((a,c,d))
    E={};
    for t,tr in enumerate(T):
        for e in range(3):E.setdefault(frozenset((tr[e],tr[(e+1)%3])),[]).append((t,e))
    N=[[-1]*3 for _ in T]
    for k,l in E.items():
        if len(l)==2:(t,e),(t2,e2)=l;N[t][e]=t2;N[t2][e2]=t
    return np.array(V),np.array(T),np.array(N),q,X,Y
if __name__=='__main__':
    o=build();V,T,N,q,X,Y=nav();pickle.dump(dict(rooms=o,refs=REFS,lights=LIGHTS,boxes=BOX,nav=(V,T,N)),open(ROOT+'/build/ward.pkl','wb'))
    for r in o:print(r['name'],sum(len(m[0]) for m in r['mesh'].values()),'verts',len(r['mesh']),'mats')
    print(len(REFS),'refs',len(LIGHTS),'lights',len(BOX),'boxes; nav',len(V),'verts',len(T),'tris');
    for r in REFS:
        if r['base'] in('Raider','RaiderBoss','XMarkerHeading'):
            d=np.hypot(V[:,0]-r['p'][0],V[:,1]-r['p'][1]).min();assert d<40,(r,d)
    for t in [r for r in REFS if r['base'].startswith('Term')]:print(t['base'],'nearest walkable',np.hypot(V[:,0]-t['p'][0],V[:,1]-t['p'][1]).min().round())
