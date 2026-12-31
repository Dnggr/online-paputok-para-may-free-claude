import sys,json
S='./'
src=open(S+'blender/model.py').read();exec(src[:src.index('WIN=[]')])
META={}
def empty(n):o=bpy.data.objects.new(n,None);sc.collection.objects.link(o);return o
LM=bpy.data.materials.new('label');LM.use_nodes=True
def patch(name,par,f,nu=20,nv=2):  # f(u,v)->xyz
    m=bpy.data.meshes.new(name);V=[f(i/nu,j/nv)for j in range(nv+1)for i in range(nu+1)];F=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i)for j in range(nv)for i in range(nu)];m.from_pydata(V,[],F);uv=m.uv_layers.new(name='UVMap')
    for l in m.loops:i=l.vertex_index;uv.data[l.index].uv=((i%(nu+1))/nu,(i//(nu+1))/nv)
    for p in m.polygons:p.use_smooth=True
    m.materials.append(LM);o=bpy.data.objects.new(name,m);sc.collection.objects.link(o);o.parent=par
def wrap(name,par,r0,r1,z0,z1,A=1.15,cx=0,cy=0):patch(name,par,lambda u,v:(cx+(r0+(r1-r0)*v)*math.sin(-A+2*A*u),cy-(r0+(r1-r0)*v)*math.cos(-A+2*A*u),z0+(z1-z0)*v))
def flat(name,par,x0,x1,z0,z1,y,M=None):
    def f(u,v):
        p=Vector((x0+(x1-x0)*u,y,z0+(z1-z0)*v));return tuple((M@p) if M else p)
    patch(name,par,f,1,1)
def meta(n,at,w,fuse,ar):META[n]=dict(at=at,w=w,fuse=fuse,ar=ar)
R_='#d3222f';GO='#f7b733';CR='#f7eede';INK='#1a0b1e';W='#ffffff'
# KWITIS sa bote ng gin
r=empty('pk_kwitis');g=G('kw_a')
cyl(g,0,0,.2,.13,.4,'#3f8a5a',18,bev=.02);cyl(g,0,0,.46,.13,.12,'#3f8a5a',18,r2=.05);cyl(g,0,0,.58,.05,.14,'#4c9c69',14);cyl(g,0,0,.2,.133,.2,CR,18);text(g,'GINEBRO',0,-.136,.2,.055,R_,ex=.003);g.obj(parent=r)
g=G('kw_fly');box(g,-.018,.018,.03,.066,.08,1.95,'#c79a5b');cyl(g,0,0,1.4,.15,.72,W,28,bev=.012);cyl(g,0,0,1.86,.17,.3,GO,28,r2=.005);cyl(g,0,0,1.06,.156,.05,GO,28);cyl(g,0,0,1.72,.156,.05,GO,28)
for i in range(3):a=i*2.094+.5;box(g,.14,.3,-.008,.008,1.0,1.28,R_,M=T(rz=a))
g.obj(parent=r);wrap('kw_label',r,.156,.156,1.1,1.68,1.3);meta('kwitis',[0,-.15,1.4],.62,[[0,0,1.02],[.05,-.04,.9],[.16,-.1,.84],[.26,-.14,.92],[.36,-.16,.82]],.7)
# FOUNTAIN
r=empty('pk_fountain');g=G('fo_a');cyl(g,0,0,.05,.5,.1,GO,32,bev=.02);cyl(g,0,0,.55,.44,.9,W,36,r2=.17);cyl(g,0,0,1.02,.18,.06,GO,28);cyl(g,0,0,1.07,.1,.06,INK,20)
for i in range(16):a=i*math.tau/16;sph(g,.47*math.cos(a),.47*math.sin(a),.11,.035,R_,u=8,v=6)
g.obj(parent=r);wrap('fo_label',r,.425,.265,.17,.72,1.05);meta('fountain',[0,-.4,.46],.8,[[0,0,1.08],[.04,-.03,1.2],[.14,-.06,1.27],[.24,-.1,1.2],[.32,-.12,1.08]],1.2)
# TRIANGULO: balot ng dyaryo, may packaging tape
r=empty('pk_tri');g=G('tr_a');b=bmesh.new();h=1.15
rg=[]
for y,k in((-.2,.78),(-.24,.95),(-.16,1),(.16,1),(.24,.95),(.2,.78)):
    P=[]
    C=[(-.72,0),(.72,0),(0,h)];cz=.42
    for i,c in enumerate(C):
        p,q=Vector(C[i-1]),Vector(C[(i+1)%3]);c=Vector(c);a=c+(p-c).normalized()*.14;e=c+(q-c).normalized()*.14
        for j in range(5):t=j/4;v=(1-t)**2*a+2*t*(1-t)*c+t*t*e;P.append((v.x*k,y,cz+(v.y-cz)*k))
    rg.append([b.verts.new(p)for p in P])
for a,c in zip(rg,rg[1:]):[b.faces.new((a[i],a[(i+1)%15],c[(i+1)%15],c[i]))for i in range(15)]
b.faces.new(rg[0]);b.faces.new(rg[-1][::-1]);bmesh.ops.recalc_face_normals(b,faces=b.faces);g.put(b,'#d9cfb8',smooth=True)
for x,z,a,l in((-.36,.5,-1.0,.55),(.37,.5,1.0,.55),(0,.07,0,1.1)):box(g,-l/2,l/2,-.245,.235,-.05,.05,'#b98a4a',.004,M=T(x,0,z,ry=a))
g.obj(parent=r);flat('tr_label',r,-.42,.42,.16,.52,-.252);meta('tri',[0,-.25,.36],.9,[[0,0,1.12],[.03,0,1.26],[.12,-.04,1.34],[.24,-.1,1.28],[.32,-.14,1.14]],2.3)
# JUDAS BELT sa poste
r=empty('pk_belt');g=G('be_a');limb(g,[(-.5,.1,0),(-.5,.1,2.75)],.045,'#b58a4a',10);limb(g,[(-.55,.1,2.65),(.45,.0,2.7)],.035,'#b58a4a',8);box(g,-.62,.72,-.08,-.03,1.98,2.5,'#8d6a3a',.01);g.obj(parent=r)
g=G('be_str');limb(g,[(.3,-.02,2.0),(.3,-.02,.12)],.014,CR,6)
for i in range(30):
    z=1.94-i*.062
    for s in(-1,1):M=T(.3+s*.075,-.04,z,ry=s*(1.05+.12*math.sin(i*2.3)),rz=.2*math.sin(i*1.7));cyl(g,0,0,0,.034,.17,R_,10,M=M);cyl(g,0,0,.07,.036,.02,GO,10,M=M)
g.obj(parent=r);flat('be_label',r,-.58,.68,2.02,2.46,-.085);meta('belt',[.05,-.08,2.22],1.4,[[.3,-.04,.12],[.33,-.1,.02],[.45,-.2,.02],[.6,-.3,.02]],2.86)
# CAKE: isang kahon ng siyam na putok
r=empty('pk_cake');g=G('ca_a');box(g,-.55,.55,-.4,.4,0,.62,W,.015);box(g,-.56,.56,-.41,.41,.0,.06,GO,.005);box(g,-.56,.56,-.41,.41,.56,.63,GO,.005)
for i in range(5):
    for j in range(3):x,y=-.42+i*.21,-.24+j*.24;cyl(g,x,y,.66,.085,.12,R_ if(i+j)%2 else'#2b4aa8',16);cyl(g,x,y,.725,.06,.01,INK,14)
g.obj(parent=r);flat('ca_label',r,-.52,.52,.08,.54,-.412);meta('cake',[0,-.41,.32],1.15,[[.42,-.24,.74],[.5,-.34,.86],[.62,-.42,.76],[.68,-.46,.55],[.72,-.5,.4]],2.26)
# BOGA: PVC na kanyon
r=empty('pk_boga');g=G('bo_a');M=T(0,0,.72,ry=-.62)
cyl(g,0,0,0,.14,1.7,'#e8742a',26,M=M@T(ry=math.pi/2));cyl(g,.7,0,0,.17,.22,'#c95a17',26,ax='x',M=M);cyl(g,-.72,0,0,.19,.36,'#c95a17',26,ax='x',M=M);cyl(g,.86,0,0,.12,.02,INK,20,ax='x',M=M)
for s in(-1,1):limb(g,[(.1,0,.78),(.28,s*.32,0)],.035,'#8d6a3a',8);limb(g,[(-.45,0,.38),(-.5,s*.26,0)],.035,'#8d6a3a',8)
g.obj(parent=r);A=1.0;patch('bo_label',r,lambda u,v:tuple(M@Vector((-.5+1.06*u,-.148*math.cos(-A+2*A*v),.148*math.sin(-A+2*A*v)))),2,16)
meta('boga',[0,-.16,.72],1.15,[[-.6,0,.5],[-.62,-.1,.68],[-.72,-.16,.76],[-.86,-.2,.7],[-.95,-.22,.56]],4.2)
# BILOG na bomba
r=empty('pk_ball');g=G('ba_a');sph(g,0,0,.62,.6,'#26222e',u=40,v=24);cyl(g,.0,0,1.23,.15,.14,GO,24,bev=.015);cyl(g,0,0,.05,.32,.1,'#8d6a3a',20);g.obj(parent=r)
patch('ba_label',r,lambda u,v:(.606*math.cos((v-.5)*.62)*math.sin((u-.5)*1.75),-.606*math.cos((v-.5)*.62)*math.cos((u-.5)*1.75),.62+.606*math.sin((v-.5)*.62)),22,8)
meta('ball',[0,-.6,.62],1.05,[[0,0,1.28],[.03,0,1.44],[.14,-.05,1.52],[.27,-.12,1.46],[.36,-.16,1.3]],2.6)
# DRAM
r=empty('pk_drum');g=G('dr_a');cyl(g,0,0,.68,.5,1.36,W,40,bev=.012)
for z in(.03,.45,.9,1.34):cyl(g,0,0,z,.515,.045,W,40)
cyl(g,.2,-.15,1.37,.07,.03,GO,14);cyl(g,-.2,.1,1.37,.04,.03,GO,12)
g.obj(parent=r);wrap('dr_label',r,.506,.506,.49,.86,1.15);meta('drum',[0,-.5,.68],1.1,[[.2,-.15,1.38],[.22,-.17,1.54],[.32,-.22,1.6],[.44,-.28,1.52],[.52,-.32,1.36]],3.1)
# TRUMPILYO
r=empty('pk_wheel');g=G('wh_a');limb(g,[(0,.12,0),(0,.12,2.0)],.05,'#b58a4a',10);box(g,-.6,.6,-.06,-.01,.42,.86,'#8d6a3a',.01);g.obj(parent=r)
g=G('wh_spin')
for t in range(3):
    pts=[((.16+.125*t+.125*i/20)*math.cos(i*math.tau/20),0,(.16+.125*t+.125*i/20)*math.sin(i*math.tau/20))for i in range(21)];limb(g,pts,.05,[R_,GO,'#2b9a8c'][t],8)
for i in range(4):cyl(g,.56*math.cos(i*math.pi/2),0,.56*math.sin(i*math.pi/2),.06,.26,R_,12,M=None)
cyl(g,0,0,0,.1,.14,GO,20,ax='y');o=g.obj((0,0,1.62),r)
flat('wh_label',r,-.57,.57,.45,.83,-.065);meta('wheel',[0,-.06,.64],1.3,[[.56,0,1.75],[.64,-.03,1.9],[.76,-.06,1.86],[.84,-.1,1.7]],3.0)
# SUPER LOLO: matabang tubo
r=empty('pk_lolo');g=G('sl_a');cyl(g,0,0,.7,.36,1.4,W,40,bev=.02)
for z in(.1,1.3):cyl(g,0,0,z,.37,.16,GO,40)
for z in(.21,1.19):cyl(g,0,0,z,.366,.025,GO,40)
g.obj(parent=r);wrap('sl_label',r,.366,.366,.3,1.1,1.2);meta('lolo',[0,-.36,.7],.95,[[0,0,1.4],[.03,0,1.56],[.13,-.05,1.63],[.26,-.1,1.56],[.36,-.14,1.4]],1.1)
# TANGKE
r=empty('pk_tank');g=G('ta_a');cyl(g,0,0,.5,.4,.62,W,40);sph(g,0,0,.81,.4,W,(1,1,.55),36,14);sph(g,0,0,.2,.4,W,(1,1,.4),36,14);cyl(g,0,0,.05,.32,.1,W,30);cyl(g,0,0,.5,.404,.02,'#c9c9d6',36)
for a in range(3):limb(g,[(.26*math.cos(a*2.1),.26*math.sin(a*2.1),.95),(.26*math.cos(a*2.1),.26*math.sin(a*2.1),1.24)],.03,W,8)
limb(g,[(.26*math.cos(i*math.tau/20),.26*math.sin(i*math.tau/20),1.24)for i in range(21)],.03,W,8);cyl(g,0,0,1.06,.07,.14,GO,14);g.obj(parent=r)
wrap('ta_label',r,.408,.408,.26,.76,1.15);meta('tank',[0,-.4,.52],.95,[[0,0,1.12],[.02,-.03,1.36],[.14,-.1,1.46],[.3,-.2,1.42],[.44,-.28,1.26]],1.88)
# KALDERO ni Nanay
r=empty('pk_pot');g=G('po_a')
for i in range(5):a=i*math.tau/5+.3;limb(g,[(.5*math.cos(a),.5*math.sin(a),.05),(.1*math.cos(a+.4),.1*math.sin(a+.4),.12)],.05,'#5b3b22',8)
for i in range(3):a=i*2.1+.5;sph(g,.42*math.cos(a),.42*math.sin(a),.12,.13,'#7b7788',(1,1,.9),10,7)
cyl(g,0,0,.55,.5,.62,'#c4cad6',40,r2=.55,bev=.02);cyl(g,0,0,.86,.58,.045,'#e6eaf2',40);[box(g,s*.56-.12,s*.56+.12,-.05,.05,.72,.78,'#2a2638',.012)for s in(-1,1)];g.obj(parent=r)
g=G('po_lid');sph(g,0,0,.0,.54,'#d7dce6',(1,1,.32),36,12);cyl(g,0,0,.2,.07,.1,'#2a2638',14);g.obj((0,0,.88),r)
wrap('po_label',r,.522,.545,.36,.74,1.0);meta('pot',[0,-.53,.55],1.15,[[.5,-.1,.88],[.6,-.16,1.02],[.72,-.22,.98],[.8,-.26,.82]],2.8)
json.dump(META,open(S+'blender/pap.json','w'));bpy.ops.wm.save_as_mainfile(filepath=S+'blender/pap.blend')
# preview
from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(512,256),CR);d=ImageDraw.Draw(im);f=ImageFont.truetype(S+'lilita.ttf',88);d.text((256,128),'PANGALAN',font=f,fill=R_,anchor='mm');im.save(S+'blender/lb.png')
n=LM.node_tree;t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(S+'blender/lb.png');n.links.new(t.outputs[0],n.nodes['Principled BSDF'].inputs['Base Color'])
for i,k in enumerate(META):bpy.data.objects['pk_'+k].location=((i%6-2.5)*1.75,(i//6)*2.2,(i//6)*2.4)
b=bmesh.new();bmesh.ops.create_grid(b,size=20);me=bpy.data.meshes.new('fl');b.to_mesh(me);fo=bpy.data.objects.new('fl',me);sc.collection.objects.link(fo)
c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);sc.camera=o;o.location=(0,-12,3.2);o.rotation_euler=(1.5,0,0);c.angle=.88
l=bpy.data.lights.new('s','SUN');l.energy=3;o=bpy.data.objects.new('s',l);o.rotation_euler=(.8,.2,-.5);sc.collection.objects.link(o)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.4,.4,.5,1)
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.render.resolution_x=1400;sc.render.resolution_y=760;sc.render.filepath=S+'blender/pap.png';sc.view_settings.view_transform='Standard';bpy.ops.render.render(write_still=True)
