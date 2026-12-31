import bpy,json,math,sys,numpy as np
S='./';which,size,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
bpy.ops.wm.open_mainfile(filepath=S+'blender/barangay.blend');sc=bpy.context.scene;meta=json.load(open(S+'blender/meta.json'))
keep={'street','road','flags','city','citywin'}
for o in list(bpy.data.objects):
    if not(o.name in keep or o.name.startswith('W')or o.name.startswith('rose')):bpy.data.objects.remove(o)
def pt(loc,col,e,r=.15):
    l=bpy.data.lights.new('l','POINT');l.color=col;l.energy=e;l.shadow_soft_size=r;o=bpy.data.objects.new('l',l);o.location=loc;sc.collection.objects.link(o)
for x,y,z in meta['lamp']:
    l=bpy.data.lights.new('s','SPOT');l.color=(1,.66,.34);l.energy=900;l.spot_size=2.5;l.spot_blend=.8;l.shadow_soft_size=.25;o=bpy.data.objects.new('s',l);o.location=(x,y,z-.1);sc.collection.objects.link(o);pt((x,y,z-.35),(1,.66,.34),60)
for i,(x,y,z,s)in enumerate(meta['parol']):pt((x,y-.45,z),[(1,.55,.75),(1,.75,.3),(.4,.8,1),(.5,1,.6)][i%4],70*s+12,.3)
for o in bpy.data.objects:
    if o.name.startswith('W')and o.type=='MESH':
        x,y,z=o.location;w=o.data.vertices[1].co.x;h=o.data.vertices[2].co.z
        if o.name.split('.')[0].endswith('1'):
            l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.color=(1,.62,.3) if 'ff' in o.name[3:7] else(.5,.75,1);l.energy=22*w*h;a=bpy.data.objects.new('a',l);a.location=(x+w/2,y-.32,z+h/2);a.rotation_euler=(-math.pi/2+math.pi,0,0);sc.collection.objects.link(a)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.27,.2,.62,1);b.inputs[1].default_value=.34
l=bpy.data.lights.new('m','SUN');l.energy=.42;l.color=(.55,.6,1);l.angle=.1;o=bpy.data.objects.new('m',l);o.rotation_euler=(.85,.0,-.55);sc.collection.objects.link(o)
ob=bpy.data.objects[which];bpy.context.view_layer.objects.active=ob;[o.select_set(False)for o in bpy.data.objects];ob.select_set(True)
uv=ob.data.uv_layers.new(name='LM');ob.data.uv_layers.active=uv
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0012 if which=='street' else .003,area_weight=.0,correct_aspect=True,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT');uv=ob.data.uv_layers['LM']
if which=='road':  # patag lahat: diretsong planar para makinis
    m=ob.data
    for lo in m.loops:
        c=m.vertices[lo.vertex_index].co;uv.data[lo.index].uv=(min(1,max(0,(c.x+34)/68)),min(1,max(0,(c.y+19)/19.6)))
im=bpy.data.images.new('lm',size,size if which=='street' else size//2,float_buffer=True);im.colorspace_settings.name='Non-Color'
if which=='road':
    # i-bake sa malinis na plane, hindi sa mga kalat
    for o in[ob]:pass
for ms in ob.data.materials:
    n=ms.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;ms.node_tree.nodes.active=n
if which=='road':
    me=bpy.data.meshes.new('pl');me.from_pydata([(-34,-19,-.12),(34,-19,-.12),(34,.6,-.12),(-34,.6,-.12)],[],[(0,1,2,3)]);u=me.uv_layers.new(name='LM');[setattr(u.data[i],'uv',q)for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)])];mt=bpy.data.materials.new('wh');mt.use_nodes=True;n=mt.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;mt.node_tree.nodes.active=n;me.materials.append(mt);p=bpy.data.objects.new('pl',me);sc.collection.objects.link(p);p.location.z=.13;ob.select_set(False);p.select_set(True);bpy.context.view_layer.objects.active=p;ob.hide_render=True
UV=np.array([tuple(d.uv)for d in ob.data.uv_layers['LM'].data],dtype=np.float32);np.save(S+'blender/uv_%s.npy'%which,UV)
sc.render.engine='CYCLES';sc.cycles.samples=spp;sc.cycles.max_bounces=4;sc.render.threads_mode='FIXED';sc.render.threads=3 if which=='street' else 1
bk=sc.render.bake;bk.use_pass_direct=True;bk.use_pass_indirect=True;bk.use_pass_color=False;bk.margin=4
bpy.ops.object.bake(type='DIFFUSE')
a=np.empty(im.size[0]*im.size[1]*4,dtype=np.float32);im.pixels.foreach_get(a);a=a.reshape(im.size[1],im.size[0],4)[::-1,:,:3];np.save(S+'blender/lm_%s.npy'%which,a);print(which,'mean',a.mean((0,1)),'p99',np.percentile(a,99))
