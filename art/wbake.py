import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import bpy,numpy as np,pickle
D=pickle.load(open(ROOT+'/build/ward.pkl','rb'));bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=28;sc.world=bpy.data.worlds.new('w');sc.world.light_settings.distance=62
M=bpy.data.materials.new('m');M.use_nodes=True;obs=[]
for i,r in enumerate(D['rooms']):
    for m,(P,N,U,F) in r['mesh'].items():
        me=bpy.data.meshes.new(m);me.from_pydata(P.tolist(),[],F.tolist());me.materials.append(M);me.shade_smooth();me.normals_split_custom_set_from_vertices(N.tolist());me.color_attributes.new('C','FLOAT_COLOR','POINT');o=bpy.data.objects.new(m,me);bpy.context.collection.objects.link(o);obs.append((i,m,o))
sc.render.bake.target='VERTEX_COLORS'
for i,m,o in obs:
    if m in('lamp','atlas'):D['rooms'][i].setdefault('ao',{})[m]=np.ones(len(o.data.vertices));continue
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;o.data.color_attributes.active_color_index=0;bpy.ops.object.bake(type='AO');a=np.empty(len(o.data.vertices)*4,np.float32);o.data.color_attributes['C'].data.foreach_get('color',a);D['rooms'][i].setdefault('ao',{})[m]=a.reshape(-1,4)[:,0]
pickle.dump(D,open(ROOT+'/build/ward_ao.pkl','wb'));print('baked',len(obs))
