import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys,random,math,re,glob;sys.path.insert(0,ROOT+'/tools');from pexvm import *
SIG={}
for f in glob.glob(ROOT+'/tools/papyrus-headers/*.psc'):
    t=open(f).read();c=re.search(r'(?i)scriptname (\w+)(?: extends (\w+))?',t);SIG[c[1].lower()]=((c[2] or '').lower(),{m[1].lower():len([x for x in m[2].split(',') if x.strip()]) for m in re.finditer(r'Function (\w+)\(([^)]*)\)',t)})
NATS={}
for c,(p,fs) in SIG.items():
    for k,n in fs.items():NATS.setdefault(k,set()).add(n)
class Cel:
    def __init__(s,n,i):s.n=n;s.i=i
class Form:
    def __init__(s,n,**k):s.n=n;s.__dict__.update(k)
    def __repr__(s):return s.n
class Ref(Form):
    def __init__(s,n,cell,on=True,p=(0,0,0),**k):super().__init__(n,**k);s.p=list(map(float,p));s.a=0.;s.cell=cell;s.on=on;s.tr=None
class World:
    def __init__(W,wall=None,log=True,nav=None):
        W.t=0.;W.day=10.5;W.scale=20/86400.;W.q=[];W.n=0;W.ops=0;W.log=log;W.lines=[];W.out=Cel('Wasteland',False);W.ws=Form('Commonwealth');W.other=Form('OtherWorld');W.P=Ref('Player',W.out);W.base=dict(Health=200.,ActionPoints=100.);W.av=dict(W.base);W.hold=0;W.items=[];W.tm={};W.tmg={};W.answer=1;W.snd={};W.sid=0;W.lists={};W.refs=[];W.wall=wall;W.fx=[];W.maxhold=0;W.held_at=None;W.combat=False;W.forms={};W.obj={};W.nav=nav;W.world=W.ws;W.roll=None;W.shown=[]
    def say(W,*a):
        m=' '.join(map(str,a));W.lines.append((round(W.t,1),m))
        if W.log:print(f'{W.t:7.1f}s  {m}')
    def go(W,gen,d=0.):W.n+=1;heapq.heappush(W.q,(W.t+d,W.n,gen))
    def run(W,secs,step=None):
        end=W.t+secs
        while True:
            nx=W.q[0][0] if W.q else 1e18;nt=min(end,nx,W.t+.1);dt=nt-W.t;W.t=nt;W.day+=dt*W.scale
            if W.held_at is not None:W.maxhold=max(W.maxhold,W.t-W.held_at)
            for r in W.refs:
                if r.tr:
                    x=[b-a for a,b in zip(r.p,r.tr[0])];d=math.dist(r.p,r.tr[0]);m=r.tr[2]*dt
                    if d<=m or d==0:r.p=list(r.tr[0]);r.a=r.tr[1];r.tr=None
                    else:r.p=[a+b/d*m for a,b in zip(r.p,x)]
            if step and not W.hold:step(W,dt)
            for k,due in list(W.tm.items()):
                if W.t>=due:del W.tm[k];W.go(k[0].call('OnTimer',[k[1]]))
            for k,due in list(W.tmg.items()):
                if W.day>=due:del W.tmg[k];W.go(k[0].call('OnTimerGameTime',[k[1]]))
            while W.q and W.q[0][0]<=W.t+1e-9:
                _,_,g=heapq.heappop(W.q)
                try:d=next(g);W.go(g,d)
                except StopIteration:pass
            if W.t>=end-1e-9:return
    def method(W,o,f,a):
        l=f.lower()
        if isinstance(o,Script) and o.has(f):return (yield from o.call(f,a))
        assert len(a) in NATS[l],('arity',l,len(a),NATS[l]);return (yield from W.nat(o,l,a))
    def static(W,c,f,a):
        l=(c+'.'+f).lower();assert SIG[c.lower()][1][f.lower()]==len(a),('arity',l,a)
        if l=='utility.wait':yield a[0];return None
        if l=='utility.getcurrentgametime':return W.day
        if l=='utility.randomfloat':return random.uniform(*a)
        if l=='utility.randomint':return W.roll if W.roll is not None else random.randint(*a)
        if l=='math.sin':return math.sin(math.radians(a[0]))
        if l=='math.cos':return math.cos(math.radians(a[0]))
        if l=='game.getform':return W.forms.get(a[0])
        if l=='inputenablelayer.create':return Form('Layer',held=False)
        if l in('game.forcefirstperson','game.shakecamera','game.shakecontroller'):return
        if l=='imagespacemodifier.removecrossfade':W.fx.append(('clear',W.t));return
        if l=='sound.setinstancevolume':assert a[0] in W.snd;return
        if l=='sound.stopinstance':W.snd.pop(a[0]);return
        raise NotImplementedError(l,a)
    def nat(W,o,l,a):
        if False:yield
        P=W.P
        if l=='starttimer':W.tm[(o,a[1])]=W.t+a[0];return
        if l=='starttimergametime':W.tmg[(o,a[1])]=W.day+a[0]/24;return
        if l=='registerforplayersleep':return
        if l in('setobjectivedisplayed','setobjectivecompleted'):
            k=(l[12:],a[0]);
            if k not in W.obj:W.obj[k]=W.t;W.say('   (objective',a[0],l[12:]+')')
            return
        if l=='isobjectivecompleted':return ('completed',a[0]) in W.obj
        if l=='disableplayercontrols':assert not o.held;o.held=True;W.hold+=1;W.held_at=W.t;return
        if l=='delete':W.hold-=o.held;o.held=False;W.held_at=None;return
        if l=='hasform':return a[0] in o.forms
        if l=='addform':W.lists.setdefault(o.n,[]).append(a);return
        if l=='getvalue' and isinstance(o,Ref):return W.av[a[0].n] if o is P else o.hp
        if l=='getvalue':return o.v if o is not W.gh else (W.day%1)*24
        if l=='setvalue':
            assert isinstance(a[0],float)
            if o is W.gh:W.day=math.floor(W.day)+a[0]/24
            else:o.v=a[0]
            return
        if l=='damagevalue':
            if o is P:W.av[a[0].n]-=a[1]
            else:o.hp-=a[1]
            return
        if l=='restorevalue':W.av[a[0].n]=min(W.base[a[0].n],W.av[a[0].n]+a[1]);return
        if l=='show':
            txt=o.text%tuple(a[:o.text.count('%.0f')]) if '%.0f' in o.text else o.text;W.shown.append(o.n);W.say(('[BOX] ' if o.box else '[note] ')+txt.replace('\n',' / '))
            if o.box:yield 2.0
            return W.answer if o.buttons>1 else 0
        if l in('apply','applycrossfade','popto'):W.fx.append((l,o.n,W.t));return
        if l=='play':
            assert a[0] is not None;W.sid+=1;W.say('   (sound)',o.n)
            if 'Haunt' in o.n:W.snd[W.sid]=o
            return W.sid
        if l=='isinterior':return o.i
        assert isinstance(o,Ref),(o,l)
        if l=='getworldspace':return None if o.cell.i else getattr(o,'ws',W.world if o is P else W.ws)
        if l=='getpositionx':return o.p[0]
        if l=='getpositiony':return o.p[1]
        if l=='getpositionz':return o.p[2]
        if l=='getanglez':return float(o.a)
        if l=='getdistance':return math.dist(o.p,a[0].p) if o.cell is a[0].cell or not(o.cell.i or a[0].cell.i) else 1e9
        if l=='getheadingangle':h=math.degrees(math.atan2(a[0].p[0]-o.p[0],a[0].p[1]-o.p[1]))-o.a;return (h+180)%360-180
        if l=='getparentcell':return o.cell
        if l=='isinterior':return o.i
        if l=='is3dloaded':return o.on and math.dist(o.p,P.p)<9000 and not(o.cell.i!=P.cell.i or(P.cell.i and o.cell is not P.cell))
        if l=='isdisabled':return not o.on
        if l=='isenabled':return o.on
        if l=='enablenowait':
            if not o.on and 'Light' not in o.n:W.say(f'   {o.n} appears, {math.dist(o.p,P.p):.0f} units away')
            o.on=True;return
        if l in('disable','disablenowait'):o.on=False;return
        if l=='moveto':
            o.p=[P1+d for P1,d in zip(a[0].p,a[1:4])];o.cell=a[0].cell
            if a[4]:o.a=a[0].a
            yield 1.5 if o is P else .02;return
        if l=='movetonearestnavmeshlocation':
            if W.nav and o.cell.i:o.p=W.nav(o.p)
            yield .02;return
        if l=='setangle':o.a=a[2]%360;yield .02;return
        if l=='stoptranslation':o.tr=None;return
        if l=='translateto':o.tr=(a[:3],a[5],a[6]);return
        if l=='placeatme':r=Ref(a[0].n,o.cell,not a[3],o.p);W.refs.append(r);return r
        if l=='additem':W.items.append((a[0].n,a[1]));return
        if l=='isdead':return W.av['Health']<=0 if o is P else o.hp<=0
        if l=='kill':o.hp=0;W.say('   ',o.n,'is killed by him');return
        if l=='isessential':return getattr(o,'ess',False)
        if l=='ischild':return getattr(o,'child',False)
        if l=='ishostiletoactor':return getattr(o,'hostile',True)
        if l=='isincombat':return W.combat
        if l=='findallreferenceswithkeyword':
            ks=a[0].forms if hasattr(a[0],'forms') else [a[0]];return [r for r in W.refs+[P] if getattr(r,'kw',None) in ks and r.on and r.cell is P.cell and math.dist(r.p,P.p)<a[1]]
        if l=='findallreferencesoftype':return [r for r in W.refs if getattr(r,'base',0) is a[0] and r.on and r.cell is P.cell and math.dist(r.p,P.p)<a[1]]
        if l=='hasdirectlos':
            if W.wall is None:return True
            h=math.degrees(math.atan2(a[0].p[0]-P.p[0],a[0].p[1]-P.p[1]))%360;return not(W.wall[0]<=h<=W.wall[1])
        raise NotImplementedError(o,l,a)
