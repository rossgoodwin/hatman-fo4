import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys;sys.path.insert(0,ROOT+'/art');from scene import *;from scene import R as Rz;import subprocess,pickle,os
T=ROOT+'/art/tex/';ME=ROOT+'/mod/Meshes/HatMan/';D=pickle.load(open(ROOT+'/build/ward_ao.pkl','rb'));_c={}
EM=dict(syrup=((.42,.03,.12),.9),lamp=((.75,.95,.85),7),wax=((.3,.18,.07),.6),smoke=0)
def loadn(n):
    t=f'/tmp/v_{n}.txt';subprocess.run(['w/n2t',ME+n+'.nif',t],stderr=subprocess.DEVNULL,check=True,cwd=ROOT+'');L=open(t).read().split('\n');i=0;out=[]
    while i<len(L):
        l=L[i];i+=1
        if l.startswith('S|'):
            _,nm,p,nv,nt,b,tx=l.split('|');nv,nt=int(nv),int(nt);V=np.array([x.split() for x in L[i:i+nv]],float);i+=nv;F=np.array([x.split() for x in L[i:i+nt]],int);i+=nt;out.append((nm,V[:,:3],V[:,3:6],V[:,6:8],F,tx))
    return out
def mat(k,vc=False,gain=.8):
    if (k,vc) in _c:return _c[(k,vc)]
    M=bpy.data.materials.new(k);M.use_nodes=True;N=M.node_tree.nodes;L=M.node_tree.links;b=N['Principled BSDF'];src={'lamp':'linen'}.get(k,k)
    def im(f,nc):
        i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(T+f,check_existing=True);i.image.alpha_mode='CHANNEL_PACKED'
        if nc:i.image.colorspace_settings.name='Non-Color'
        return i
    d=im(src+'_d.png',0);n=im(src+'_n.png',1);g=N.new('ShaderNodeMix');g.data_type='RGBA';g.blend_type='MULTIPLY';g.inputs[0].default_value=1;q=gain if k not in('atlas','bottle','syrup','skin','cloth','hat') else 1;g.inputs[7].default_value=(q,q,q,1);L.new(d.outputs[0],g.inputs[6]);o=g.outputs[2]
    if vc:c=N.new('ShaderNodeVertexColor');c.layer_name='C';h=N.new('ShaderNodeMix');h.data_type='RGBA';h.blend_type='MULTIPLY';h.inputs[0].default_value=1;L.new(o,h.inputs[6]);L.new(c.outputs[0],h.inputs[7]);o=h.outputs[2]
    L.new(o,b.inputs['Base Color']);sp=N.new('ShaderNodeSeparateColor');cb=N.new('ShaderNodeCombineColor');iv=N.new('ShaderNodeMath');iv.operation='SUBTRACT';iv.inputs[0].default_value=1;L.new(n.outputs[0],sp.inputs[0]);L.new(sp.outputs[0],cb.inputs[0]);L.new(sp.outputs[1],iv.inputs[1]);L.new(iv.outputs[0],cb.inputs[1]);L.new(sp.outputs[2],cb.inputs[2]);nm=N.new('ShaderNodeNormalMap');L.new(cb.outputs[0],nm.inputs[1]);L.new(nm.outputs[0],b.inputs['Normal'])
    if os.path.exists(T+src+'_s.png'):s=im(src+'_s.png',1);z=N.new('ShaderNodeSeparateColor');L.new(s.outputs[0],z.inputs[0]);r=N.new('ShaderNodeMath');r.operation='SUBTRACT';r.inputs[0].default_value=1.;L.new(z.outputs[1],r.inputs[1]);L.new(r.outputs[0],b.inputs['Roughness'])
    else:b.inputs['Roughness'].default_value=.7
    if k in('cloth','atlas'):a=N.new('ShaderNodeMath');a.operation='GREATER_THAN';a.inputs[1].default_value=.4;L.new(d.outputs[1],a.inputs[0]);L.new(a.outputs[0],b.inputs['Alpha'])
    if EM.get(k):b.inputs['Emission Color'].default_value=(*EM[k][0],1);b.inputs['Emission Strength'].default_value=EM[k][1]
    _c[(k,vc)]=M;return M
def fx(img,col,s,add):
    m=bpy.data.materials.new('fx');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();o=N.new('ShaderNodeOutputMaterial');t=N.new('ShaderNodeBsdfTransparent');i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(T+img,check_existing=True);a=N.new('ShaderNodeVertexColor');a.layer_name='C';mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(i.outputs[1],mu.inputs[0]);L.new(a.outputs[1],mu.inputs[1]);e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1)
    if add:k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=s;L.new(mu.outputs[0],k.inputs[0]);L.new(k.outputs[0],e.inputs[1]);x=N.new('ShaderNodeAddShader');L.new(t.outputs[0],x.inputs[0]);L.new(e.outputs[0],x.inputs[1])
    else:e.inputs[1].default_value=s;x=N.new('ShaderNodeMixShader');L.new(mu.outputs[0],x.inputs[0]);L.new(t.outputs[0],x.inputs[1]);L.new(e.outputs[0],x.inputs[2])
    L.new(x.outputs[0],o.inputs[0]);return m
def put(n,p=(0,0,0),rot=0.,sc=1.,room=None,smoke=True,eye=18):
    X=np.eye(4);X[:3,:3]=Rz('z',rot)*sc;X[:3,3]=p
    for nm,P,Nn,U,F,tx in loadn(n):
        k=tx.split('\\')[-1].replace('_d.dds','').lower() if tx else ''
        if nm=='HM eyes':addmesh(nm,P,F,emat((1,.96,.88),eye),X=X);continue
        if nm in('HM eyeshine',) or 'smoke' in nm or nm in('Flame','Halo'):
            if 'smoke' in nm and not smoke:continue
            m=fx('smoke.png',(.012,.012,.015),1,False) if 'smoke' in nm else fx('glow.png',(1,.95,.86) if 'eye' in nm else (1,.6,.3),eye*.12 if 'eye' in nm else 2.5,True);o=addmesh(nm,P,F,m,U,None,X);z=P[:,2];a=np.sin(np.pi*(z-z.min())/(np.ptp(z)+1e-6))**1.3*(.22 if nm.endswith('C') else .9) if 'smoke' in nm else np.tile(np.repeat([.95,.3],4),2) if 'eye' in nm else np.full(len(P),.9 if nm=='Flame' else .2);c=o.data.color_attributes.new('C','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.stack([a*0+1,a*0+1,a*0+1,a],1).astype(np.float32).ravel());o.visible_shadow=False;continue
        if nm.endswith(':lamp'):k='lamp'
        ao=room['ao'].get(nm.split(':')[1]) if room else None;o=addmesh(nm,P,F,mat(k,ao is not None),U,Nn,X)
        if ao is not None:v=np.clip(.26+.80*ao**.7,0,1);c=o.data.color_attributes.new('C','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.stack([v,v,v,v*0+1],1).astype(np.float32).ravel())
COL=dict(warm=(1,.62,.32),pink=(1,.22,.46),cold=(.72,.95,.86))
def ward(rooms,pw=1.):
    for r in D['rooms']:
        if r['name'] in rooms:put('ward_'+r['name'],room=r)
    ys=[(0,440) if n=='reception' else (440,764) if n=='hall1' else (764,1440) if n in('ward','observation') else (1440,1776) if n=='hall2' else (1776,2272) if n in('playroom','dispensary') else (2272,2668) if n=='hall3' else (2668,3500) for n in rooms];ok=lambda p:any(a<=p[1]<b for a,b in ys)
    for l in D['lights']:
        if ok(l['p']):light('POINT',l['p'],(0,0,0),l['radius']**2*.55*pw*(1.0 if l['kind']=='cold' else .7),6,COL[l['kind']])
    for q in D['refs']:
        if ok(q['p']) and q['base'] in('Syrup','Flame','Spoonful') :put({'Syrup':'syrup','Flame':'flame','Spoonful':'spoonful'}[q['base']],q['p'],q['rot'])
        if ok(q['p']) and q['base'].startswith('Note'):put('clipboard',q['p'],q['rot'])
S=sys.argv[1:]
def go(n,w=1280,h=720,s=48,exp=.2,world=(.004,.005,.006)):start(w,h,s,world,exp=exp);_c.clear()
if 'reception' in S:go(0);ward(['reception','hall1']);cam((-150,40,92),(60,330,62),21);shoot('r_reception.png')
if 'ward' in S:go(0);ward(['ward','observation','hall2']);put('hatman_watch',(150,1270,0),2.6);cam((-60,800,84),(20,1330,62),21);shoot('r_ward.png')
if 'playroom' in S:go(0);ward(['playroom','hall3']);put('hatman_tilt',(-236,2150,0),-2.2);cam((190,1815,96),(-110,2120,58),21);shoot('r_playroom.png')
if 'dispensary' in S:go(0);ward(['dispensary']);cam((345,1830,92),(600,2130,60),20);shoot('r_dispensary.png')
if 'bedtime' in S:go(0,exp=.5);ward(['bedtime']);put('hatman_watch',(0,3230,24),np.pi,1.15);cam((60,2700,84),(0,3150,120),20);shoot('r_bedtime.png')
if 'poses' in S:
    go(0,1500,800,40,.2,(.02,.022,.026))
    for i,n in enumerate(('watch','tilt','reach','loom','tip')):put('hatman_'+n,((2-i)*118,0,0),0,1,smoke=False)
    light('AREA',(160,420,300),(0,0,80),7e6,130,(1,.93,.85));light('AREA',(-340,-260,300),(0,0,90),7e6,120,(.6,.75,1));light('AREA',(340,-260,240),(0,0,90),5e6,120,(.6,.75,1));cam((0,640,110),(0,0,82),40);shoot('r_poses.png')
if 'props' in S:
    go(0,1300,700,56,.3,(.05,.05,.055));put('syrup',(-16,0,6.8),.2);put('syrup',(-28,9,6.8),-.5);put('spoonful',(-3,-4,0),.6);put('clipboard',(-22,-15,0),.5);put('hishat_go',(24,6,0),.4);light('AREA',(-60,-60,80),(0,0,5),1.6e5,24,(1,.82,.6));light('AREA',(80,30,60),(0,0,6),1e5,24,(.6,.75,1));cam((4,-74,30),(0,2,6),44);shoot('r_props.png')
    go(0,600,800,48,.2,(.02,.02,.025));put('clinicdoor',(0,0,0));light('AREA',(120,260,200),(0,0,80),2e6,60);light('AREA',(-200,-60,160),(0,0,80),2e6,60,(.6,.75,1));cam((70,290,100),(0,0,72),45);shoot('r_door.png')
