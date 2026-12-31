"""The 30-second vertical trailer. p out.png a:1 b:3 ... draws single frames; r a b c d renders the scenes."""
import sys,subprocess,time as tm;from gl import *
from gl import _load
from scipy.ndimage import gaussian_filter1d as gf
FPS=30;sm=lambda a,b,x:float(np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1)));mix=lambda a,b,k:np.array(a,float)*(1-k)+np.array(b,float)*k
def cap(t,a,b,lines,**k):
    if a<=t<b:return caption(lines,sm(a,a+.18,t)*(1-sm(b-.18,b,t)),**k)
def over(*c):
    o=None
    for x in c:
        if x is not None:o=x if o is None else Image.alpha_composite(o,x)
    return o
NOTE=("From the mod's own 3D files. Not gameplay.",)
def recube(ids,objs):
    for i in ids:
        if i in CUBE:CUBE.pop(i).release()
        l=D['lights'][i];shadow(i,np.array(l['p']),l['radius']*1.15,objs)
def al(o,hats=()):return o+[m for h in hats for m in h.parts.values()]
def mk(k,pos,rot,sc=1.,t=0.,smoke=1.,eyes=1.):h=Hat(k);h.pos=np.array(pos,float);h.rot=rot;h.sc=sc;h.smoke=smoke;h.eyes=eyes;h.pose(t);return h
WORLD=STATIC+SYR
for l in range(len(D['lights'])):recube([l],WORLD)
near=lambda p,r=520:[i for i,l in enumerate(D['lights']) if np.linalg.norm(np.array(l['p'])-p)<r]
CLEAN=[i for i in range(len(D['lights']))];dirty=set()
def put(hats):
    """redo the shadows of the lights around him, and restore the ones he has left"""
    ids=set(i for h in hats for i in near(h.pos+[0,0,90],420));recube(ids|dirty,al(WORLD,hats));dirty.clear();dirty.update(ids)
# ---------- 1. the night desk. He moves when the light goes.
FL1=(1.5,2.35,3.05,3.6);END1=4.25;T1=5.5
POS=[None,('watch',(-6,812,0),0.),('watch',(-26,985,0),-.05),('tilt',(-44,1130,0),-.08),('reach',(-70,1192,0),-.08)]
BOT=prop('syrup',None,(-104,1359,58.9),math.pi/2)
S1=[m for m in WORLD if not(m.mat=='bottle' and abs(m.lo[1]+m.hi[1]-2*1346)<2 and m.hi[0]<-180)]+BOT
st1=[None,[]]
def desk(k):
    if st1[0]!=k:st1[0]=k;st1[1]=[mk(*POS[k])] if POS[k] else [];put(st1[1])
    return st1[1]
def flick(t,at,w=.13):
    v=1.
    for a in at:
        if a-w<t<a:v=0.
        elif a<=t<a+.10:v=min(v,.25+.75*(int((t-a)*60)%2))
        elif a-.42<t<a-w and int((t-a)*23)%3==0:v=min(v,.55)
    return v
def shot1(t,first,card=False):
    k=sum(t>=x-.07 for x in FL1);h=desk(k);v=flick(t,FL1)
    for x in h:x.pose(3+t)
    q=sm(0,END1,t);eye=mix((-104,1407,70),(-100,1399,72),q);aim=mix((-93,1200,60),(-86,1200,84),q);fv=52
    if t>=END1:v=0
    LAMP[0]=v;x=over(cap(t,.0 if t<.2 else 0,2.25,["This cough syrup has","one side effect."],y=330) if t>.02 or not first else caption(["This cough syrup has","one side effect."],0.,y=330),cap(t,4.35,5.4,["He only moves when","you're not looking."],y=960))
    if t>=END1:
        for z in h:z.smoke=0;z.pos=np.array([-68,1262+8*(t-END1),0.]);z.pose(3+t)
    return frame(eye,aim,fv,S1,h,time=t,text=x,lightscale=v*.8,amb=tuple(np.array((.016,.021,.020))*(.05+.95*v)),cand=0,flame=False,ex=1.25 if v>0 else 1.2,cut=first,shut=.2,skin=1.6)
# ---------- 2. the flight through the ward
WP=np.array([(0,14,96),(-6,150,92),(-4,300,84),(0,436,76),(0,600,70),(0,760,66),(-14,900,62),(-34,1060,58),(-24,1220,62),(0,1400,66),(0,1600,68),(0,1770,74),(34,1890,92),(56,2010,92),(26,2170,80),(0,2290,70),(0,2460,62),(0,2650,70),(0,2730,92),(0,2800,116),(0,2870,122),(0,2930,118),(0,2965,114)],float)
def cr(P,n=60):
    P=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]);o=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3];t=np.linspace(0,1,n,endpoint=False)[:,None];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.concatenate(o+[P[-2:-1]])
PT=cr(WP);S_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(PT,axis=0),axis=1))]);LEN=S_[-1];u=np.arange(0,LEN,4.);PU=np.stack([gf(np.interp(u,S_,PT[:,i]),7,mode='nearest') for i in range(3)],1)
at=lambda s:np.array([np.interp(s,u,PU[:,i]) for i in range(3)])
T2=15.6
_tt=np.linspace(0,T2,2000);_v=np.interp(_tt,[0,.8,2.2,3.2,4.4,6.4,7.4,8.4,10.2,11.2,12.4,13.4,T2],[120,210,330,340,170,140,300,300,150,280,300,130,14]);_v=gf(_v,60,mode='nearest');_s=np.concatenate([[0],np.cumsum((_v[1:]+_v[:-1])/2*np.diff(_tt))]);_s*=LEN/_s[-1]
sat_=lambda t:float(np.interp(t,_tt,_s))
def crossing(y):return float(np.interp(np.interp(y,PU[:,1],u),_s,_tt))
HOST=next(q for q in D['refs'] if q.get('name')=='Host');OBS=next(q for q in D['refs'] if q.get('name')=='ObsWatcher')
GONE=crossing(2440);st2={}
def zone(Y,t):return 'w' if Y<1500 else 'p' if Y<2240 else 'c' if t<GONE-.07 else 'b'
def who(z):
    if st2.get('z')!=z:
        st2['z']=z;st2['h']=dict(w=lambda:[mk('watch',OBS['p'],OBS['rot'],1.,1)],p=lambda:[mk('tilt',(-238,2140,0),-2.05,1.,1)],c=lambda:[mk('watch',(0,2640,0),math.pi,1.,1)],b=lambda:[mk('watch',HOST['p'],math.pi,1.15,2)])[z]();put(st2['h'])
    return st2['h']
def shot2(t,first):
    s=sat_(t);eye=at(s);Y=eye[1];h=who(zone(Y,t))
    for x in h:x.pose(2+t)
    la=np.mean([at(min(s+d,LEN)) for d in(120,170,230,280)],0);e2=sm(crossing(2690),crossing(2900),t);d=la-eye;d/=max(np.linalg.norm(d),1e-6);aim=np.array([0,3230,24+118.])-eye;aim/=np.linalg.norm(aim);d=d*(1-e2)+aim*e2
    yaw=-.98*sm(960,1080,Y)*(1-sm(1170,1330,Y))+.86*sm(1790,1890,Y)*(1-sm(1975,2130,Y));d=np.array([d[0]*math.cos(yaw)-d[1]*math.sin(yaw),d[0]*math.sin(yaw)+d[1]*math.cos(yaw),d[2]*(1-.6*abs(yaw))])
    a=at(min(s+60,LEN))-at(max(s-1,0));b=at(min(s+200,LEN))-at(min(s+139,LEN-1));roll=np.clip(math.atan2(a[0]*b[1]-a[1]*b[0],a[0]*b[0]+a[1]*b[1]),-.6,.6)*.28*(1-e2)+.05*yaw
    v=flick(t,(GONE,));LAMP[0]=v
    x=over(cap(t,.4,2.5,["Welcome to the","Quiet Night Study."],y=1420),cap(t,.3,3.2,NOTE,y=330,size=36,w=400,col=(214,206,186)),cap(t,crossing(840),crossing(1040),["The nurse counted","ten children."],y=1420),cap(t,crossing(1050),crossing(1260),["Then she counted","again."],y=1420),cap(t,crossing(1800),crossing(2060),["They all drew","the same man."],y=1420),cap(t,crossing(2745),T2+1,["Your bed is","still made."],y=1420))
    return frame(eye,eye+d*200,mix([78],[60],e2)[0],WORLD,h,time=t,roll=roll,text=x,cut=first,lightscale=max(v,.02)*.8,amb=tuple(np.array((.017,.021,.021))*(.1+.9*v)),cand=1.,ex=1.25+.1*e2,skin=1.8,sat=1.08)
# ---------- 3. bedtime
CU=(1.5,2.25,3.0);T3=4.9;st3=[None]
def shot3(t,first):
    k=sum(t>=c for c in CU);c=np.array(HOST['p'],float)
    if st3[0] is None or st3[0][0]!=k:
        kd=('watch','tilt','reach','loom')[k];h=mk(kd,(c,c-[0,8,0],c-[34,40,0],c-[0,100,-12])[k],math.pi,1.15,2);put([h]);st3[0]=(k,h);st2['z']=None
        if k:
            if 'key' in CUBE:CUBE.pop('key').release()
            st3.append(1)
    h=st3[0][1];h.pose(2+t);q=t-(CU[k-1] if k else 0);j=math.exp(-q*6)*(k>0);sh=np.array([math.sin(t*97),0,math.sin(t*113)])*3*j
    e=(h.parts['eyes'].lo+h.parts['eyes'].hi)/2;LAMP[0]=1
    if k==0:
        h.eyes=1+1.2*sm(.5,1.4,t);eye=mix((30,2985,104),(12,3000,108),sm(0,1.5,t));tg=np.array([0,3230,150.]);fv=58;x=cap(t,.05,1.46,["You were","Number Nineteen."],y=1420);ex=[]
    else:
        h.eyes=(1.4,1.4,.75)[k-1];dist=(150,104,58)[k-1]-(20,16,9)[k-1]*q;eye=e+np.array([(-34,30,0)[k-1],-dist,(-26,-16,-3)[k-1]])+sh;tg=e+np.array([0,0,(-8,-6,-7)[k-1]]);fv=56+9*j
        if t<CU[2]+.7:x=caption([("HE","REMEMBERS","YOU.")[k-1]],1.,y=1400,size=(250,150,250)[k-1],w=700,col=(255,240,228))
        else:x=cap(t,CU[2]+.7,T3+.3,["Time for bed."],y=1400,size=96)
        lp=np.array([(-58,54,-26)[k-1],e[1]-120,e[2]-34.]);
        if len(st3[0])==2:shadow('key',lp,320,al([],[h]));st3[0]=(k,h,1)
        ex=[(lp,np.array([1,.76,.64])*((1.5,1.6,2.6)[k-1]+3*j),320,'key')]
    return frame(eye,tg,fv,WORLD,[h],time=t,extra=ex,text=x,lightscale=(1+1.4*j)*(.45 if k else 1),skin=(6.,6.,9.)[k-1] if k else 2.,roll=(0,.09,-.09,0)[k],ab=.018+.22*j,cut=first or (q<1/FPS+.001 and k>0),ex=1.35,amb=(.017,.021,.021),fade=1-sm(T3-.12,T3,t))
# ---------- 4. the end card, back at the desk so the reel loops
T4=4.8
def shot4(t,first):
    desk(0);a=sm(.15,.5,t)*(1-sm(T4-.35,T4-.08,t))
    x=over(caption(["The Hat Man"],a,y=330,size=176,w='L'),caption(["Quiet Night"],a,y=462,size=78,w='L',col=(255,150,178)),caption(["A free mod for Fallout 4"],a,y=562,size=56),caption(["rossgoodwin.com/hatman-fo4"],a,y=655,size=62,w=700,col=(255,212,120)),caption(["Idea by my brother Graham"],a,y=728,size=42,w=400,col=(226,218,198)))
    LAMP[0]=sm(0,.2,t)*mix([.5],[1],sm(T4-.35,T4-.03,t))[0]
    return frame((-104,1407,70),(-93,1200,60),52,S1,[],time=t,text=x,lightscale=LAMP[0]*.8,cut=first,cand=0,flame=False,ex=1.25,shut=.2,amb=(.016,.021,.020))
SHOTS=dict(a=(shot1,T1),b=(shot2,T2),c=(shot3,T3),d=(shot4,T4))
if __name__=='__main__':
    if sys.argv[1]=='p':
        im=[]
        for s in sys.argv[3:]:k,t=s.split(':');t0=tm.time();im.append(Image.fromarray(SHOTS[k][0](float(t),True)).resize((432,768)));print(s,round(tm.time()-t0,2))
        c=min(6,len(im));o=Image.new('RGB',(432*c,768*((len(im)+c-1)//c)));[o.paste(x,(432*(i%c),768*(i//c))) for i,x in enumerate(im)];o.save(sys.argv[2])
    else:
        for k in sys.argv[2:]:
            fn,T=SHOTS[k];n=round(T*FPS);p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 17 -preset veryfast -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv tmp_{k}.mp4'.split(),stdin=subprocess.PIPE);t0=tm.time()
            for i in range(n):p.stdin.write(fn(i/FPS,i==0).tobytes())
            p.stdin.close()
            if p.wait()==0:os.rename(f'tmp_{k}.mp4',f's_{k}.mp4');print(k,n,round(tm.time()-t0),flush=True)
