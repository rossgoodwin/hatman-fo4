import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys;sys.path.insert(0,ROOT+'/tools');from world import *;import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):from content import MSG
D=ROOT+'/mod/Scripts/'
def new(hold=False,**k):
    random.seed(3);W=World(**k);M={n:Form(n,text=t,box=b,buttons=len(bt)) for n,(t,b,bt,_) in MSG.items()};G=lambda n,v:Form(n,v=float(v))
    W.pot=Form('Syrup');W.gh=Form('GameHour');W.ward=Cel('Ward',True);W.mus=Cel('Museum',True);W.dun=Cel('Dunwich',True);W.claw=Form('kwDeathclaw');W.kwn=Form('kwNPC');W.clawbase=Form('clawbase');W.st=[Form('Station%d'%i) for i in range(1,5)]
    host=Ref('Host',W.ward,False,(0,3230,24));W.refs.append(host);W.mark=Ref('SanctuaryMarker',W.out,True,(60000,0,0));past=Ref('Past',W.dun,False,(0,9000,-600));W.past=past;W.refs+=[W.mark,past];W.forms={0x72A48:W.mark,0x4924E:past}
    P=dict(PlayerRef=W.P,HatMan_Watch=Form('Watch'),HatMan_Tilt=Form('Tilt'),HatMan_Reach=Form('Reach'),HatMan_Loom=Form('LOOM'),HatMan_Tip=Form('Tip'),HatMan_ClinicDoor=Form('ClinicDoor'),HatMan_ColdLight=Form('Light'),HatMan_Syrup=W.pot,HatMan_TapeAppt=Form('Tape'),HatMan_HisHat=Form('HisHat'),XMarker=Form('XM'),LootLists=[Form('L%d'%i) for i in range(6)],
     Commonwealth=W.ws,HatMan_WardCell=W.ward,MuseumOfWitchcraft01=W.mus,DunwichBorers01=W.dun,WakeMarker=Ref('Wake',W.ward,True,(-160,1104,2)),EntryMarker=Ref('Entry',W.ward,True,(0,74,2)),HostRef=host,DunwichStations=W.st,ActorTypeDeathclaw=W.claw,MuseumTenant=W.clawbase,HatMan_Enemies=Form('enemies',forms=[W.kwn]),
     HatMan_Threshold=G('thr',5),HatMan_HoursPerDose=G('hpd',6),HatMan_HauntHours=G('hh',12),HatMan_AllyChance=G('ally',12),HatMan_Doses=G('doses',0),GameHour=W.gh,Health=Form('Health'),ActionPoints=Form('ActionPoints'),
     MsgDose=[M['Dose1']]+[M[f'Dose{i}'] for i in(1,2,3,4)],MsgStalk=[M[f'Stalk{i}'] for i in range(6)],MsgReply=[M[f'Reply{i}'] for i in range(4)],MsgHostReply=[M[f'HostReply{i}'] for i in range(4)],MsgAlly=[M[f'Ally{i}'] for i in range(3)],MsgDunwich=[M[f'Dunwich{i}'] for i in range(4)],
     **{'Msg'+n:M[n] for n in 'Welcome Arrive Caught CaughtAgain Admitted Appointment NotNow DoorHome Bedside Leaves SleptItOff Another Host Friend DunwichChamber DunwichFollow Museum MuseumSeen MuseumLeave'.split()},
     **{n:Form(n) for n in 'HatMan_ImodUneasy HatMan_ImodHaunt HatMan_ImodFlash FadeToBlackImod HoldAtBlackImod FadeFromBlackImod HatMan_SndArrive HatMan_SndCatch HatMan_SndWhisper HatMan_SndHaunt HatMan_SndStep HatMan_SndLeave HatMan_SndHum'.split()})
    W.PR=P;Q=Script(D+'HatMan_Quest.pex',W,None,P);W.Q=Q;W.D=P['HatMan_Doses'];W.A=Script(D+'HatMan_PlayerAlias.pex',W,None,dict(HatMan=Q,HatMan_DoseList=Form('dl',forms=[W.pot])))
    W.T=Script(D+'HatMan_ApptTerminal.pex',W,None,dict(HatMan=Q,HatMan_Threshold=P['HatMan_Threshold']));W.F=Script(D+'HatMan_FollowTerminal.pex',W,None,dict(HatMan=Q));W.touch=[Script(D+'HatMan_Touch.pex',W,None,dict(HatMan=Q,iWhat=i)) for i in range(3)]
    W.go(Q.call('OnQuestInit'));W.run(14);return W
drink=lambda W:W.go(W.A.call('OnItemEquipped',[W.pot,None]));him=lambda W:W.Q.v['rhim'];H=lambda W:W.Q.v['bhaunting'];vis=lambda W:[r.n for r in W.refs if r.on and r.n in('Watch','Tilt','Reach','LOOM','Tip')]
menu=lambda W,i:W.go(W.T.call('OnMenuItemRun',[i,None]));use=lambda W,i:W.go(W.touch[i].call('OnActivate',[W.P]));clean=lambda W:not H(W) and not vis(W) and not W.hold and not W.snd
def T(s):print('---',s)
T('1. five doses, stare, turn away, wake in the ward');W=new();print('given',W.items,{len(v) for v in W.lists.values()})
for i in range(4):drink(W);W.run(6);assert not H(W)
drink(W);W.run(16);assert H(W) and not W.hold;d0=math.dist(him(W).p,W.P.p);W.run(3);d1=math.dist(him(W).p,W.P.p);print('  watched 3 s: %.0f -> %.0f'%(d0,d1));assert 5<d0-d1<30
at=list(W.P.p);W.P.a=(W.P.a+180)%360;W.run(24);assert W.P.cell is W.ward and clean(W),(W.P.cell.n,vis(W),W.hold,W.snd);assert W.P.p==[-160,1104,2];print('  longest control lock %.1f s'%W.maxhold)
T('2. read the file, take the last spoonful, go home, find the door')
W.go(W.F.call('OnMenuItemRun',[4,None]));use(W,2);W.run(22);assert W.Q.v['bfriend'] and ('HisHat',1) in W.items and clean(W);assert all(('completed',i) in W.obj for i in(10,20,30,40)),W.obj
use(W,2);W.run(6);assert clean(W);use(W,0);W.run(8);assert W.P.cell is W.out and W.P.p==at and not W.hold;assert W.Q.v['rdoor'] is None;W.P.p=[59000.,0.,0.];W.run(6);assert W.Q.v['rdoor'];use(W,1);W.run(8);assert W.P.cell is W.ward;use(W,0);W.run(8);assert W.P.p==[59000.,0.,0.]
T('3. he repays the debt');W.combat=True;W.roll=1
for i,(n,k) in enumerate([('Raider',{}),('Settler',dict(hostile=False)),('Kid',dict(child=True)),('BigOne',dict(hp=1500.))]):
    r=Ref(n,W.out,True,(59000+60*i,400+i*100,0));r.hp=100.;r.kw=W.kwn;r.__dict__.update(k);r.a=180.;W.refs.append(r)
W.P.a=0;W.run(12);R={r.n:r.hp for r in W.refs if hasattr(r,'hp')};print('  ',R);assert R['Raider']==0 and R['Settler']==100 and R['Kid']==100 and R['BigOne']==1500;W.run(60);R={r.n:r.hp for r in W.refs if hasattr(r,'hp')};assert R['BigOne']<1500 and R['Settler']==100 and R['Kid']==100;W.combat=False;W.run(5);assert clean(W)
T('4. Museum of Witchcraft');claw=Ref('Deathclaw',W.mus,True,(900,900,300));claw.hp=900.;claw.kw=W.claw;W.refs.append(claw);W.P.cell=W.mus;W.P.p=[0.,0.,0.];W.P.a=200;W.run(6);assert not claw.on and claw.hp==900 and H(W);h=him(W);print('  he stands',h.p);assert math.dist(h.p,(900,900,300))<5
W.P.p=[700.,700.,300.];W.P.a=45;W.run(8);assert 'MuseumSeen' in W.shown;W.P.a=225;W.run(30);assert W.P.cell is W.mus and W.av['Health']>0 and not W.hold;n=W.day;W.P.cell=W.out;W.P.p=[1.,1.,1.];W.run(6);assert clean(W) and 'MuseumLeave' in W.shown;W.P.cell=W.mus;W.run(40);assert clean(W)
T('5. museum with the tenant switched on late');W=new(log=False);claw=Ref('Deathclaw',W.mus,False,(900,900,300));claw.hp=900.;claw.base=W.clawbase;W.refs.append(claw);W.P.cell=W.mus;W.run(45);assert H(W);claw.on=True;W.run(8);assert not claw.on
T('6. Dunwich Borers');W=new();W.P.cell=W.dun;W.P.p=[0.,0.,0.]
for i in range(4):
    r=Ref('T%d'%i,W.dun,True,(0,2000*(i+1),-150*i));r.base=W.st[i];W.refs.append(r)
def walk(W,dt):W.P.a=0;W.P.p[1]+=180*dt;W.P.p[2]=-.075*W.P.p[1]
W.run(48,walk);assert H(W) and W.Q.v['bdunwichfollow'] and all(W.Q.v['bstation']),(W.Q.v['bstation'],W.P.p);W.past.on=True;W.run(6);assert 'DunwichChamber' in W.shown and 'Tip' in vis(W);W.past.on=False;W.run(4);assert 'Tip' not in vis(W);W.P.cell=W.out;W.run(5);assert clean(W)
T('7. ten bottles in the Pip-Boy, then more');W=new(log=False);[drink(W) for _ in range(10)];W.run(25);assert H(W);[drink(W) for _ in range(6)];W.run(2);print('  ',vis(W));assert len(vis(W))==5
T('8. facing a wall');W=new(log=False,wall=(320,360));W.P.a=340;[drink(W) for _ in range(5)];W.run(9);h=math.degrees(math.atan2(him(W).p[0]-W.P.p[0],him(W).p[1]-W.P.p[1]))%360;assert not 320<=h<=360
T('9. run, use a door, be caught for an hour');W=new(log=False);W.answer=0;W.Q.v['bvisited']=True;[drink(W) for _ in range(5)];W.run(20)
def flee(W,dt):a=math.radians(W.P.a);W.P.p[0]+=math.sin(a)*370*dt;W.P.p[1]+=math.cos(a)*370*dt;W.P.p[2]=40*math.sin(W.P.p[1]/900)
W.run(40,flee);inn=Cel('House',True);W.P.cell=inn;W.P.p=[50000.,0.,0.];W.run(6);print('  followed in, %.0f away'%math.dist(him(W).p,W.P.p));assert him(W).cell is inn
W.run(3600,lambda W,dt:setattr(W.P,'a',(W.P.a+40*dt)%360));print('  health %.0f, longest lock %.1f s, cell %s'%(W.av['Health'],W.maxhold,W.P.cell.n));assert clean(W) and W.maxhold<25 and W.av['Health']>0
T('10. sleep');W=new();[drink(W) for _ in range(5)];W.run(20);W.go(W.Q.call('OnPlayerSleepStop',[False,None]));W.run(20);assert clean(W) and W.D.v==0
T('11. one a day is safe');W=new(log=False)
for i in range(12):drink(W);W.run(5);W.day+=.6;W.run(5)
assert not H(W)
T('12. reload mid-haunt, then the holotape way out');W=new(log=False);[drink(W) for _ in range(5)];W.run(20);W.tm.clear();W.tmg.clear();W.snd.clear();W.go(W.A.call('OnPlayerLoadGame'));W.run(4);assert W.snd and W.tm;menu(W,6);W.run(6);assert clean(W);menu(W,3);W.run(1);assert W.PR['HatMan_Threshold'].v==3;menu(W,2);W.run(9);assert W.P.cell is W.ward
T('13. killed by something else');W=new(log=False);[drink(W) for _ in range(5)];W.run(20);W.av['Health']=-5;W.run(5);assert clean(W)
T('14. appointment refused in combat');W=new(log=False);W.combat=True;menu(W,2);W.run(5);assert W.P.cell is W.out and 'NotNow' in W.shown
T('15. new game: silent until the Commonwealth');W=new(log=False);W.Q.v['bstarted']=False;W.shown.clear();W.obj.clear();W.world=W.other;W.run(300);assert not W.shown and not W.obj;W.world=W.ws;W.run(12);assert W.shown==['Welcome']
print('ALL PASS',W.ops)
