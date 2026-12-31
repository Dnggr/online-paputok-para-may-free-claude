import bpy,bmesh,math,random,sys
from mathutils import Matrix,Vector,Euler
S='./'
random.seed(27);R=random.random
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;FONT=bpy.data.fonts.load(S+'lilita.ttf')
def lin(h):
    if len(h)==4:h='#'+''.join(c*2 for c in h[1:])
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return[(v/12.92 if v<=.04045 else((v+.055)/1.055)**2.4)for v in c]+[1]
def sh(h,k):
    return '#'+''.join('%02x'%max(0,min(255,int(int(h[i:i+2],16)*k)))for i in(1,3,5))
class G:
    def __init__(s,name):s.n=name;s.bm=bmesh.new();s.c=s.bm.loops.layers.float_color.new('Col')
    def put(s,b,col,M=None,smooth=False):
        if M:b.transform(M)
        l=b.loops.layers.float_color.get('Col') or b.loops.layers.float_color.new('Col');q=lin(col)
        for f in b.faces:
            if smooth is not None:f.smooth=smooth
            for lo in f.loops:lo[l]=q
        m=bpy.data.meshes.new('t');b.to_mesh(m);b.free();s.bm.from_mesh(m);bpy.data.meshes.remove(m)
    def obj(s,loc=(0,0,0),parent=None,mat=None):
        m=bpy.data.meshes.new(s.n);s.bm.to_mesh(m);s.bm.free();o=bpy.data.objects.new(s.n,m);sc.collection.objects.link(o);o.location=loc
        if parent:o.parent=parent
        m.materials.append(mat or MAT);m.color_attributes.active_color=m.color_attributes['Col'];return o
MAT=bpy.data.materials.new('toy');MAT.use_nodes=True;nt=MAT.node_tree;bs=nt.nodes['Principled BSDF'];at=nt.nodes.new('ShaderNodeVertexColor');at.layer_name='Col';nt.links.new(at.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.75
def T(x=0,y=0,z=0,rx=0,ry=0,rz=0,s=(1,1,1)):return Matrix.Translation((x,y,z))@Euler((rx,ry,rz)).to_matrix().to_4x4()@Matrix.Diagonal((*s,1))
def box(g,x0,x1,y0,y1,z0,z1,col,bev=0,M=None,seg=1):
    b=bmesh.new();bmesh.ops.create_cube(b,size=1);b.transform(T((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,s=(abs(x1-x0),abs(y1-y0),abs(z1-z0))))
    if bev:bmesh.ops.bevel(b,geom=b.edges[:],offset=bev,segments=seg,affect='EDGES',profile=.6)
    g.put(b,col,M,smooth=False)
def cyl(g,x,y,z,r,h,col,seg=14,r2=None,M=None,ax='z',bev=0,smooth=True):
    b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if bev:bmesh.ops.bevel(b,geom=[e for e in b.edges if len(e.link_faces)==2 and any(len(f.verts)>4 for f in e.link_faces)],offset=bev,segments=3,affect='EDGES',profile=.5)
    m=T(x,y,z)@{'z':Matrix.Identity(4),'x':T(ry=math.pi/2),'y':T(rx=math.pi/2)}[ax];b.transform(m)
    for f in b.faces:f.smooth=smooth and len(f.verts)<=4 and bev>=0
    g.put(b,col,M,smooth=None)
def sph(g,x,y,z,r,col,s=(1,1,1),u=14,v=9,M=None,rot=(0,0,0)):
    b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=u,v_segments=v,radius=r);b.transform(T(x,y,z,*rot,s=s));g.put(b,col,M,smooth=True)
def poly(g,pts,y0,y1,col,M=None,bev=0):  # xz outline, extruded sa y
    b=bmesh.new();vs=[b.verts.new((p[0],y0,p[1]))for p in pts];f=b.faces.new(vs);r=bmesh.ops.extrude_face_region(b,geom=[f]);bmesh.ops.translate(b,vec=(0,y1-y0,0),verts=[v for v in r['geom']if isinstance(v,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(b,faces=b.faces)
    if bev:bmesh.ops.bevel(b,geom=b.edges[:],offset=bev,segments=2,affect='EDGES',profile=.6)
    g.put(b,col,M)
def limb(g,pts,r,col,seg=9,M=None,r2=None):  # tubo sa path
    r2=r if r2 is None else r2;b=bmesh.new();rings=[];n=len(pts);P=[Vector(p)for p in pts]
    for i,p in enumerate(P):
        d=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized();a=d.orthogonal().normalized() if i==0 else(prev-d*prev.dot(d)).normalized();prev=a;c=d.cross(a);q=r+(r2-r)*i/(n-1)
        rings.append([b.verts.new(p+(a*math.cos(t*2*math.pi/seg)+c*math.sin(t*2*math.pi/seg))*q)for t in range(seg)])
    for i in range(n-1):
        for t in range(seg):b.faces.new((rings[i][t],rings[i][(t+1)%seg],rings[i+1][(t+1)%seg],rings[i+1][t]))
    b.faces.new(rings[0][::-1]);b.faces.new(rings[-1]);bmesh.ops.recalc_face_normals(b,faces=b.faces);g.put(b,col,M,smooth=True)
def text(g,t,x,y,z,size,col,M=None,ex=.02,al='CENTER',rot=(math.pi/2,0,0)):
    cu=bpy.data.curves.new('t','FONT');cu.body=t;cu.font=FONT;cu.size=size;cu.align_x=al;cu.align_y='CENTER';cu.extrude=ex;cu.resolution_u=2;o=bpy.data.objects.new('t',cu);sc.collection.objects.link(o);bpy.context.view_layer.update()
    m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));b=bmesh.new();b.from_mesh(m);b.transform(T(x,y,z,*rot));bpy.data.objects.remove(o);g.put(b,col,M);
WIN=[];
def emat(name,col,st):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=lin(col);b.inputs['Emission Strength'].default_value=st;b.inputs['Base Color'].default_value=lin('#1a1430');return m
def window(g,x,y,z,w,h,col='#ffc56a',on=True,slats=True,fr='#e8dcc6'):
    t=.09;box(g,x-t,x+w+t,y-.1,y+.02,z-t,z,fr);box(g,x-t,x+w+t,y-.1,y+.02,z+h,z+h+t,fr);box(g,x-t,x,y-.1,y+.02,z,z+h,fr);box(g,x+w,x+w+t,y-.1,y+.02,z,z+h,fr)
    box(g,x-t-.06,x+w+t+.06,y-.2,y,z-t-.07,z-t,fr)
    if slats:
        for i in range(1,5):box(g,x,x+w,y-.07,y-.045,z+h*i/5-.025,z+h*i/5+.025,'#4a3a5a')
        box(g,x+w/2-.03,x+w/2+.03,y-.08,y-.04,z,z+h,fr)
    WIN.append((x,y-.03,z,w,h,col,on))
def yero(g,x0,x1,y0,y1,z,h,col):  # corrugated, palusong sa harap
    n=int((x1-x0)/.22);b=bmesh.new();a=[];c=[]
    for i in range(n+1):
        x=x0+(x1-x0)*i/n;o=.055*(1 if i%2 else -1);a.append(b.verts.new((x,y0,z+o)));c.append(b.verts.new((x,y1,z+h+o)))
    for i in range(n):b.faces.new((a[i],a[i+1],c[i+1],c[i]))
    bmesh.ops.solidify(b,geom=b.faces[:],thickness=.06);bmesh.ops.recalc_face_normals(b,faces=b.faces);g.put(b,col);
    for k in range(5):
        x=x0+R()*(x1-x0-.8);u=R()*.6;box(g,x,x+.5+R()*.5,0,.7,-.0,.05,random.choice([sh(col,.7),'#a5673c','#8d9bb0']),M=T(0,y0+(y1-y0)*u,z+h*u+.085,rx=math.atan2(h,y1-y0)))
def door(g,x,y,w,h,col):box(g,x,x+w,y-.06,y+.02,0,h,sh(col,.75));box(g,x+.08,x+w-.08,y-.1,y,.08,h-.08,col,.02);box(g,x+.2,x+w-.2,y-.13,y-.08,h*.54,h*.9,sh(col,.7));box(g,x+.2,x+w-.2,y-.13,y-.08,h*.1,h*.46,sh(col,.7));sph(g,x+w-.2,y-.16,h*.5,.06,'#f7c34b',u=8,v=6);box(g,x-.15,x+w+.15,y-.5,y,0,.12,'#a79fae',.02)
st=G('street')
def aircon(x,y,z):
    box(st,x,x+.85,y-.45,y,z,z+.5,'#ece8dc',.03);box(st,x+.08,x+.6,y-.48,y-.44,z+.08,z+.42,'#8d8a94')
    for i in range(4):box(st,x+.08,x+.6,y-.5,y-.47,z+.12+i*.08,z+.15+i*.08,'#c9c5b8')
def paso(x,y,z=0,c='#4fae52'):cyl(st,x,y,z+.15,.13,.3,'#b5562f',9,.18);[sph(st,x+math.cos(a)*.11,y+math.sin(a)*.09,z+.42+R()*.12,.15,sh(c,.8+R()*.4),u=7,v=5)for a in(0,2,4)]
PAR=[]
# ---------- sari-sari ni Aling Nena  x -4.3..0.5
def sari(x,w,vul=False):
    h=3.6;wall='#8a94a6' if vul else '#e8a83c';box(st,x,x+w,0,4,0,h,wall,.05)
    box(st,x+.15,x+w-.15,-.18,0,h-1.0,h-.12,'#c8202c',.04);text(st,'VULCANIZING' if vul else 'ALING NENA',x+w/2,-.2,h-.57,.62 if vul else .72,'#fff6e0',ex=.03)
    # awning
    n=9;aw=w*.7
    for i in range(n):
        c='#f7eede' if i%2 else('#3a5ba8' if vul else '#d3222f');x0=x+.12+i*aw/n;poly(st,[(0,0),(.95,-.42),(.95,-.62),(0,-.1)],x0,x0+aw/n,c,M=Matrix(((0,1,0,0),(-1,0,0,-.02),(0,0,1,h-1.02),(0,0,0,1))))
    ox0,ox1,z0,z1=x+.35,x+w*.68,1.15,h-1.15
    box(st,ox0-.1,ox1+.1,-.1,.02,z0-.1,z1+.1,'#3a2450');WIN.append((ox0,-.11,z0,ox1-ox0,z1-z0,'#ffd98a',True))
    if not vul:
        for r in range(2):
            for i in range(11):
                X=ox0+.12+i*(ox1-ox0-.24)/10;c=random.choice(['#e8413c','#3fae5a','#f7c34b','#3a7bd0','#ff8ac0','#f4f4fa']);box(st,X-.09,X+.09,-.2,-.16,z1-.42-r*.36,z1-.12-r*.36,c,.015)
        for i in range(6):cyl(st,ox0+.25+i*.42,-.33,z0+.2,.11,.32,random.choice(['#c9402f','#dcb04a','#8fc7d8']),10);[cyl(st,ox0+.25+i*.42,-.33,z0+.39,.115,.06,'#f7eede',10)]
    for i in range(9):X=ox0+i*(ox1-ox0)/8;box(st,X-.022,X+.022,-.26,-.225,z0,z1,'#d8d2c4')
    box(st,x+.1,x+w*.72,-.75,0,z0-.14,z0,'#9a6438',.03);box(st,x+.18,x+w*.7,-.6,0,0,z0-.14,'#5f6878' if vul else '#c9862f',.02)
    text(st,'24 HRS. KATOK LANG' if vul else 'BAWAL ANG UTANG NGAYON',x+w*.44,-.62,.55,.27 if vul else .25,'#fff6e0',ex=.012)
    door(st,x+w*.76,0,w*.19,2.25,'#6b46a0');yero(st,x-.3,x+w+.3,-.7,4,h+.12,.7,'#9aa6b4')
    if vul:
        for i in range(4):bpy_t(x+w+.25,-.5-.02*i,.2+i*.36)
    else:
        box(st,x+w*.78,x+w*.98,-.9,-.35,0,.42,'#d3222f',.03);[cyl(st,x+w*.8+i*.2,-.63,.55,.07,.3,'#6b3d1f',8)for i in range(4)]
def bpy_t(x,y,z):
    b=bmesh.new();n,m=16,7
    V=[[b.verts.new(((.42+.17*math.cos(q*2*math.pi/m))*math.cos(p*2*math.pi/n),(.42+.17*math.cos(q*2*math.pi/m))*math.sin(p*2*math.pi/n),.17*math.sin(q*2*math.pi/m)))for q in range(m)]for p in range(n)]
    for p in range(n):
        for q in range(m):b.faces.new((V[p][q],V[(p+1)%n][q],V[(p+1)%n][(q+1)%m],V[p][(q+1)%m]))
    st.put(b,'#2f2b3d',T(x,y,z),True)
sari(-4.35,4.9)
# ---------- simbahan  x 1.0..6.8
def church(x):
    w=5.8;cx=x+w/2;wl='#ecdcb8';tr='#fff3da'
    poly(st,[(x+1.1,0),(x+w-1.1,0),(x+w-1.1,4.7),(cx+.9,5.5),(cx+.55,6.3),(cx-.55,6.3),(cx-.9,5.5),(x+1.1,4.7)],0,5,wl,bev=.04)
    for s in(x,x+w-1.35):
        box(st,s,s+1.35,-.3,1.2,0,6.1,sh(wl,.95),.05)
        for z in(2.6,4.3,6.05):box(st,s-.1,s+1.45,-.4,1.3,z,z+.18,tr,.03)
        poly(st,[(s+.32,4.6)]+[(s+.675-.355*math.cos(a),5.35+.42*math.sin(a))for a in[i*math.pi/8 for i in range(9)]]+[(s+1.03,4.6)],-.36,-.29,'#2a1f45')
        b=bmesh.new();bmesh.ops.create_cone(b,segments=4,radius1=1.12,radius2=.02,depth=1.9);b.transform(T(s+.675,.45,7.17,rz=math.pi/4));st.put(b,'#c0443c')
        box(st,s+.64,s+.71,.42,.48,8,8.75,'#f7c34b');box(st,s+.5,s+.85,.42,.48,8.4,8.47,'#f7c34b')
        for z in(1.1,3.2):window(st,s+.47,-.3,z,.4,1.0,'#8fd0ff',True,False,tr)
    box(st,cx-.06,cx+.06,-.05,.05,6.3,7.3,'#f7c34b');box(st,cx-.33,cx+.33,-.05,.05,6.85,6.97,'#f7c34b')
    ar=[(cx-.8,0)]+[(cx-.8*math.cos(a),1.7+.75*math.sin(a))for a in[i*math.pi/10 for i in range(11)]]+[(cx+.8,0)]
    poly(st,[(cx+(p[0]-cx)*1.22,p[1]*1.09)for p in ar],-.14,0,tr);poly(st,ar,-.2,-.1,'#7a4526');box(st,cx-.02,cx+.02,-.24,-.18,0,2.4,'#3a2014');[sph(st,cx+s*.13,-.25,1.05,.06,'#f7c34b',u=8,v=6)for s in(-1,1)]
    for i in range(3):box(st,cx-1.5-i*.25,cx+1.5+i*.25,-.5-i*.35,0,0,.36-i*.12,'#cfc4b0',.03)
    # rosas na bintana
    n=8;zz=4.05
    for i in range(n):
        a0,a1=i*2*math.pi/n+.05,(i+1)*2*math.pi/n-.05;g=G('rose%d'%i);poly(g,[(cx+.14*math.cos((a0+a1)/2),zz+.14*math.sin((a0+a1)/2)),(cx+.62*math.cos(a0),zz+.62*math.sin(a0)),(cx+.66*math.cos((a0+a1)/2),zz+.66*math.sin((a0+a1)/2)),(cx+.62*math.cos(a1),zz+.62*math.sin(a1))],-.08,-.02,'#ffffff');c=['#ff6fb5','#53c7ff','#f7c34b','#3fe0c5'][i%4];g.obj(mat=emat('E_rose%d'%(i%4),c,3))
    b=bmesh.new();bmesh.ops.create_circle(b,segments=24,radius=.76,cap_ends=False);b.free()
    for i in range(24):a=i*math.pi/12;box(st,-.11,.11,-.12,0,-.05,.05,tr,M=T(cx+.74*math.cos(a),0,zz+.74*math.sin(a),ry=-a-math.pi/2))
    PAR.append((cx,-.35,5.55,.6))
church(1.0)
# ---------- dalawang palapag  x -9.9..-4.8
def house2(x,w,wall,roof):
    box(st,x,x+w,0,4,0,5.6,wall,.05);box(st,x-.05,x+w+.05,-.06,4.05,2.75,2.95,sh(wall,.65))
    for i in(0,1):window(st,x+.55+i*2.3,0,3.75,1.35,1.2,on=i==0 or R()<.6)
    # balkonahe
    box(st,x-.1,x+w+.1,-1.0,0,2.86,3.0,'#efe2ca',.02);box(st,x-.1,x+w+.1,-1.02,-.92,3.62,3.74,'#efe2ca',.02)
    for i in range(15):X=x+i*w/14;cyl(st,X,-.97,3.3,.05,.65,'#efe2ca',7)
    # sampay
    for i,(c,k)in enumerate([('#f4f4fa',0),('#e6375a',1),('#3a7bd0',0),('#f7c34b',1),('#f4f4fa',1)]):
        X=x+.4+i*.88;(poly(st,[(X,3.1),(X+.56,3.1),(X+.56,3.62),(X+.72,3.6),(X+.68,3.86),(X-.12,3.86),(X-.16,3.6),(X,3.62)],-1.12,-1.07,c)if k else poly(st,[(X,3.86),(X+.55,3.86),(X+.6,3.2),(X+.32,3.2),(X+.275,3.55),(X+.23,3.2),(X-.05,3.2)],-1.12,-1.07,c))
    box(st,x-.1,x+w+.1,-1.1,-1.08,3.86,3.88,'#ddd')
    window(st,x+.5,0,1.0,1.7,1.15,on=True);door(st,x+w*.6,0,1.05,2.2,'#a5583a');yero(st,x-.4,x+w+.4,-.9,4.2,5.65,1.25,roof);PAR.append((x+w*.5,-.55,5.15,.48))
    for i in range(3):paso(x+.6+i*.45,-.35)
house2(-9.9,4.9,'#4fb8aa','#cf4534')
# ---------- bungalow
def house1(x,w,wall,roof):
    box(st,x,x+w,0,4,0,3.2,wall,.05)
    for i in range(6):box(st,x-.01,x+w+.01,-.03,0,.16+i*.2,.2+i*.2,sh(wall,.75))
    window(st,x+.6,0,1.35,1.7,1.25);door(st,x+w*.58,0,1.1,2.25,'#2f7a9a');yero(st,x-.45,x+w+.45,-1.0,4.2,3.2,1.5,roof);PAR.append((x+w-.6,-.4,2.6,.36));aircon(x+.8,0,2.75)
    for i in range(4):paso(x+.5+i*.5,-.4,c=['#4fae52','#e6559a'][i%2])
house1(-15.2,5.0,'#f09ab2','#5089c4')
# ---------- barong-barong
def barong(x,w):
    box(st,x,x+w,0,3.5,0,2.9,'#a8743f',.02)
    for i in range(int(w/.28)):box(st,x+i*.28,x+i*.28+.24,-.05,0,0,2.9,sh('#b8824a',.8+R()*.35))
    window(st,x+.5,-.05,1.2,1.1,1.0);door(st,x+w*.58,-.05,1.0,2.05,'#8d9aa8');yero(st,x-.4,x+w+.4,-.9,3.7,2.95,.9,'#b0703f')
    for i in range(3):bpy_t(x+.7+i*1.1,.6+R(),3.55+R()*.1)
    PAR.append((x+w*.5,-.35,2.45,.34))
barong(7.1,3.7)
# ---------- apartment
def apt(x,w):
    H=8.4;box(st,x,x+w,0,4,0,H,'#a98ae0',.05);box(st,x-.12,x+w+.12,-.12,4.1,H,H+.22,'#dccbf7',.03)
    for r in range(3):
        for i in(0,1):
            on=R()<.75;window(st,x+.45+i*2.0,0,2.75+r*1.95,1.25,1.05,random.choice(['#ffc56a','#ffc56a','#9fd4ff']),on)
            if R()<.7:aircon(x+.65+i*2.0,0,2.02+r*1.95)
    window(st,x+.4,0,1.0,1.4,1.0);door(st,x+w*.6,0,1.1,2.1,'#36507a')
    cyl(st,x+w-1.1,1.5,H+1.35,.75,1.5,'#3a86d0',16);cyl(st,x+w-1.1,1.5,H+2.15,.78,.12,'#2a5f98',16,.3);[box(st,x+w-1.1+a-.05,x+w-1.05+a,1.5+b-.05,1.55+b,H+.2,H+.65,'#99a')for a in(-.5,.5)for b in(-.5,.5)]
    box(st,x+.8,x+.86,1,1.06,H+.2,H+2.6,'#ccd');[box(st,x+.83-.62+i*.1,x+.83+.62-i*.1,1,1.05,H+2.4-i*.3,H+2.45-i*.3,'#ccd')for i in range(4)]
apt(11.2,4.2)
sari(15.9,4.7,True)
# ---------- hollow blocks na walang katapusan
def hollow(x,w):
    H=6.4;box(st,x,x+w,0,4,0,H,'#a5a1ae');r=0;z=0
    while z<H-.01:
        off=.25 if r%2 else 0;X=x+off-.5
        while X<x+w-.02:
            a,b=max(x,X)+.015,min(x+w,X+.5)-.015
            if b-a>.05:box(st,a,b,-.035,0,z+.015,min(H,z+.32)-.015,sh('#b4b0bd',.86+R()*.22))
            X+=.5
        z+=.32;r+=1
    box(st,x-.12,x+w+.12,-.14,4,3.1,3.35,'#cfcbd6',.03);[cyl(st,x+.35+i*.95,.3,H+.5,.03,1.0,'#b5562f',6)for i in range(5)]
    window(st,x+.5,-.03,4.1,1.3,1.2);box(st,x+2.6,x+3.9,-.05,0,4.1,5.3,'#1d1636');text(st,'BAWAL UMIHI DITO',x+w/2,-.05,1.75,.5,'#d3222f',ex=.015);text(st,'(LALO NA SI JUN)',x+w/2,-.05,1.25,.32,'#d3222f',ex=.015)
hollow(-20.4,4.7);house2(-26,5.2,'#f0c05a','#5089c4');house1(21.2,5.0,'#7ed0a0','#c0443c');apt(26.8,4.2);hollow(-31.2,4.8);barong(31.6,4)
# ---------- syudad sa likod
cw=G('citywin');city=G('city');x=-46
while x<46:
    w=3+R()*4;h=9+R()*11;y=10+R()*8;box(city,x,x+w,y,y+4,0,h,random.choice(['#5a4f94','#4c4384','#6a5aa2','#54508e']))
    if R()<.4:box(city,x+w*.4,x+w*.4+.12,y+1,y+1.1,h,h+2.4,'#5a4f94')
    zz=1.5
    while zz<h-.7:
        X=x+.4
        while X<x+w-.6:
            if R()<.36:
                b=bmesh.new();v=[b.verts.new(p)for p in((X,y-.03,zz),(X+.42,y-.03,zz),(X+.42,y-.03,zz+.5),(X,y-.03,zz+.5))];b.faces.new(v);cw.put(b,random.choice(['#ffb45a','#ffc87a','#9aa8ff','#ff9a5a']))
            X+=.78
        zz+=.95
    x+=w+R()*1.2
# ---------- niyog
def niyog(x,y,h,l):
    P=[(x+l*(t/8)**1.7,y,h*t/8)for t in range(9)];limb(st,P,.2,'#8a6a45',8,r2=.13);tx,_,tz=P[-1]
    for i in range(6):cyl(st,x+l*((i+1)/8)**1.7,y,h*(i+1)/8,.2,.05,'#6e5236',8)
    for i in range(10):
        a=i*2*math.pi/10+.2;b=bmesh.new();prev=None;L=2.5+R()*.5
        for k in range(7):
            u=k/6;r=L*u;z=.75*math.sin(u*2.1)-1.35*u*u;wd=.34*math.sin(min(1,u*1.05)*math.pi*.92+.12);c=[(r,-wd,z-.1),(r,0,z+.06),(r,wd,z-.1)];vs=[b.verts.new(p)for p in c]
            if prev:[b.faces.new((prev[j],vs[j],vs[j+1],prev[j+1]))for j in(0,1)]
            prev=vs
        bmesh.ops.solidify(b,geom=b.faces[:],thickness=.03);bmesh.ops.recalc_face_normals(b,faces=b.faces);st.put(b,sh('#4fa858',.75+R()*.4),T(tx,y,tz,rz=a),True)
    [sph(st,tx+math.cos(a)*.24,y+math.sin(a)*.24,tz-.2,.17,'#8a7a34',u=8,v=6)for a in(0,2.1,4.2)]
niyog(.72,.9,7.4,-.5);niyog(-10.3,-.9,8,.9);niyog(11.0,-.9,8.4,-.7);niyog(20.9,-.7,7.6,.8)
# ---------- poste, kawad, banderitas
PX=[-32,-21,-10.6,-4.55,6.95,15.6,26.2,37];py=-1.35;ph=8.0;PX=[-33,-20.7,-10.45,6.95,15.65,26.4,37];LAMP=[]
for x in PX:
    cyl(st,x,py,ph/2,.15,ph,'#a89d8c',9,.11);box(st,x-.95,x+.95,py-.06,py+.06,ph-.5,ph-.34,'#7e7466');box(st,x-.7,x+.7,py-.06,py+.06,ph-1.1,ph-.96,'#7e7466')
    cyl(st,x+.42,py-.05,ph-1.7,.28,.85,'#9aa3b4',12);cyl(st,x+.42,py-.05,ph-1.25,.3,.07,'#7d8698',12)
    for s in(-.85,-.45,.45,.85):cyl(st,x+s,py,ph-.24,.055,.2,'#d8c4a8',7)
    for k in range(3):
        n=14;pts=[(x-.3+(.24+k*.06)*math.cos(i*2*math.pi/n),py-.2-k*.03,ph-2.6+(.36+k*.07)*math.sin(i*2*math.pi/n))for i in range(n+1)];limb(st,pts,.022,'#2c2638',4)
    limb(st,[(x,py,ph-2.1),(x-.4,py-.5,ph-1.85),(x-.9,py-1.1,ph-1.95)],.05,'#a89d8c',6);box(st,x-1.35,x-.8,py-1.3,py-1.0,ph-2.08,ph-1.95,'#dcd6ca',.03);LAMP.append((x-1.07,py-1.15,ph-2.14))
for a,b in zip(PX,PX[1:]):
    for j in range(9):
        s=.35+R()*1.0;z=ph-.3-j*.17;yy=py+(R()-.5)*.5;limb(st,[(a+(b-a)*t/10,yy,z-s*4*(t/10)*(1-t/10))for t in range(11)],.02,'#231d33',3)
fl=G('flags')
for k,(yy,z0)in enumerate([(-1.45,5.5),(-1.6,4.95)]):
    for a,b in zip(PX,PX[1:]):
        n=int((b-a)/.52);S_=.9+R()*.3;f=lambda t:(a+(b-a)*t,yy,z0-S_*4*t*(1-t));limb(st,[f(t/12)for t in range(13)],.013,'#efe7d6',3)
        for i in range(n):
            t=(i+.5)/n;p=f(t);b_=bmesh.new();v=[b_.verts.new(q)for q in((p[0]-.17,yy,p[2]),(p[0]+.17,yy,p[2]),(p[0]+(R()-.5)*.1,yy-.06+R()*.12,p[2]-.46))];b_.faces.new(v);fl.put(b_,['#f7c34b','#e6375a','#3fe0c5','#7d8bff','#ff9a3c','#f7eede'][(i+k*2)%6])
# ---------- kalsada
rd=G('road');box(rd,-60,60,-1.9,30,-.3,0,'#a79fb5')  # bangketa
for i in range(110):
    X=-55+i;box(rd,X+.02,X+.98,-2.05,-1.9,-.3,.02,'#f7c34b' if i%2 else '#e8e2ee')
box(rd,-60,60,-26,-2.05,-.3,-.14,'#5d5670')
for i in range(14):box(rd,-52+i*7.6,-49+i*7.6,-8.3,-8.05,-.14,-.13,'#e6dcc0')
def chalk(ax,ay,bx,by):
    n=max(2,int(math.dist((ax,ay),(bx,by))/.12))
    for i in range(n):
        if R()<.86:
            x=ax+(bx-ax)*i/n;y=ay+(by-ay)*i/n;q=.05;box(rd,x-q-R()*.02,x+q+R()*.02,y-q,y+q,-.14,-.128,'#d8d2e6')
# piko sa kalsada
px,pyy=-7.4,-6.4
for k,c in enumerate([1,1,2,1,2,1]):
    for j in range(c):
        x0=px+k*.95;y0=pyy+(j-(c-1)/2)*.95;x1,y1=x0+.95,y0+.95;[chalk(*q)for q in((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0))];text(rd,str(k+1),x0+.47,y0+.47,-.13,.5,'#d8d2e6',ex=.004,rot=(0,0,0))
for i in range(260):
    x=-26+R()*52;y=-2.3-R()*15;q=.05+R()*.09;box(rd,-q,q,-.03,.03,0,.012,random.choice(['#d3222f','#e6375a','#f7eede','#f7c34b']),M=T(x,y,-.14,rz=R()*3))
cyl(rd,8.6,-5.2,-.135,.75,.03,'#3c364c',20);[box(rd,8.6-.5,8.6+.5,-5.2+i*.2-.03,-5.2+i*.2+.03,-.12,-.11,'#5d5670')for i in(-2,-1,0,1,2)]
# ================= hiwalay na bagay =================
def empty(n,loc=(0,0,0)):o=bpy.data.objects.new(n,None);sc.collection.objects.link(o);o.location=loc;return o
# parol: bituin
def parol():
    r=empty('parol');
    def stpts(R0,k):return[((R0 if i%2==0 else R0*k)*math.sin(i*math.pi/5),(R0 if i%2==0 else R0*k)*math.cos(i*math.pi/5))for i in range(10)]
    def star(g,R0,k,dz,col):
        b=bmesh.new();v=[b.verts.new((p[0],0,p[1]))for p in stpts(R0,k)];f=b.verts.new((0,-dz,0));bb=b.verts.new((0,dz,0))
        for i in range(10):b.faces.new((v[i],v[(i+1)%10],f));b.faces.new((v[(i+1)%10],v[i],bb))
        bmesh.ops.recalc_face_normals(b,faces=b.faces);g.put(b,col)
    g=G('parol_a');star(g,1,.46,.3,'#ffffff');g.obj(parent=r)
    g=G('parol_b');star(g,.52,.46,.36,'#ffffff')
    for i in range(20):a=i*math.pi/10;sph(g,1.08*math.cos(a),0,1.08*math.sin(a),.07,'#ffffff',u=6,v=4)
    for s in(-1,1):
        for k in range(5):limb(g,[(s*.45+(k-2)*.02,0,-.7),(s*.5+(k-2)*.09,0,-1.25),(s*.52+(k-2)*.13,0,-1.8)],.028,'#ffffff',4)
    g.obj(parent=r)
parol()
# kampana
g=G('bell');cyl(g,0,0,-.28,.3,.5,'#f0b83c',14,.15);cyl(g,0,0,-.55,.33,.08,'#d69a26',14);sph(g,0,0,-.62,.08,'#7a5418',u=8,v=6);g.obj()
# ---------- lighter (taas 1.0, nozzle sa itaas)
r=empty('lighter');g=G('L_body');b=bmesh.new();bmesh.ops.create_cube(b,size=1);b.transform(T(0,0,-.62,s=(.38,.2,.76)));bmesh.ops.bevel(b,geom=b.edges[:],offset=.07,segments=4,affect='EDGES',profile=.5);g.put(b,'#f07a4a',smooth=True)
o=g.obj(parent=r)
g=G('L_fix');box(g,-.155,.155,-.108,-.1,-.88,-.52,'#f7eede',.004);text(g,'SINDI',0,-.112,-.635,.125,'#d3222f',ex=.004);text(g,'2027',0,-.112,-.765,.125,'#1a0b1e',ex=.004)
box(g,-.02,.02,-.098,.098,-.99,-.3,'#d9603a');g.obj(parent=r)
g=G('L_metal');b=bmesh.new();bmesh.ops.create_cube(b,size=1);b.transform(T(-.055,0,-.145,s=(.235,.185,.25)));bmesh.ops.bevel(b,geom=b.edges[:],offset=.03,segments=3,affect='EDGES');g.put(b,'#e9ecf6',smooth=True);[cyl(g,-.115+i*.055,-.092,-.13,.016,.01,'#2a2c3a',8,ax='y')for i in range(3)];cyl(g,0,0,-.015,.035,.05,'#b9bfd2',10);[box(g,.06,.17,s*.075-.012,s*.075+.012,-.26,-.06,'#cfd4e4',.006)for s in(-1,1)];g.obj(parent=r)
g=G('L_wheel');cyl(g,0,0,0,.085,.1,'#aab0c6',24,ax='y');[box(g,-.008,.008,-.052,.052,.078,.095,'#6b7088',M=T(ry=i*math.pi/12))for i in range(24)];g.obj((.11,0,-.09),r)
g=G('L_fork');box(g,-.02,.17,-.055,.055,-.02,.025,'#d3222f',.012,seg=2);box(g,.08,.18,-.07,.07,-.01,.04,'#e84a4a',.014,seg=2);g.obj((.06,0,-.22),r)
# ---------- tubo (haba 2 sa x, r .3)
r=empty('tube');g=G('T_body')
b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=True,segments=40,radius1=.3,radius2=.3,depth=2);bmesh.ops.bevel(b,geom=[e for e in b.edges if any(len(f.verts)>4 for f in e.link_faces)],offset=.035,segments=3,affect='EDGES');b.transform(T(ry=math.pi/2));g.put(b,'#ffffff',smooth=True);g.obj(parent=r)
g=G('T_gold')
for s in(-1,1):
    b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=False,segments=40,radius1=.308,radius2=.308,depth=.17);b.transform(T(s*.84,ry=math.pi/2));g.put(b,'#f7b733',smooth=True)
    b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=False,segments=40,radius1=.306,radius2=.306,depth=.03);b.transform(T(s*.71,ry=math.pi/2));g.put(b,'#f7b733',smooth=True)
cyl(g,1.0,0,0,.09,.04,'#f7b733',14,ax='x');g.obj(parent=r)
m=bpy.data.meshes.new('T_label');n=24;hw=.66;A=1.22;V=[];F=[];U=[]
for i in range(n+1):
    a=-A+2*A*i/n
    for s in(-1,1):V.append((s*hw,-.312*math.cos(a),.312*math.sin(a)));U.append(((s+1)/2,i/n))
for i in range(n):F.append((2*i,2*i+1,2*i+3,2*i+2))
m.from_pydata(V,[],F);uv=m.uv_layers.new(name='UVMap')
for l in m.loops:uv.data[l.index].uv=U[l.vertex_index]
for p in m.polygons:p.use_smooth=True
lm=bpy.data.materials.new('label');lm.use_nodes=True;m.materials.append(lm);o=bpy.data.objects.new('T_label',m);sc.collection.objects.link(o);o.parent=r
# ---------- GOODBYE SARAH (lapad 2, taas 1.72, base z=0)
r=empty('bomb');g=G('B_body');h=1.72
def tri(k,dy,col,z0=0,bev=.0,rd=.13):
    pts=[];C=[(-k,z0),(k,z0),(0,h)]
    for i,c in enumerate(C):
        p,q=Vector(C[i-1]),Vector(C[(i+1)%3]);c=Vector(c);d1=(p-c).normalized();d2=(q-c).normalized();r0=rd*(1.7 if i==2 else 1.4)
        for j in range(7):
            t=j/6;a=c+d1*r0;b_=c+d2*r0;pts.append(tuple((1-t)**2*a+2*t*(1-t)*c+t*t*b_))
    return pts
P=tri(1,.0,'');b=bmesh.new()
# unan na tatsulok: mataba sa gitna
rings=[];cz=.62
for y,k in((-.42,.62),(-.47,.8),(-.42,.93),(-.26,1),(.26,1),(.42,.93),(.47,.8),(.42,.62)):rings.append([b.verts.new((p[0]*k,y*(1),cz+(p[1]-cz)*k))for p in P])
N=len(P)
for a,c in zip(rings,rings[1:]):
    for i in range(N):b.faces.new((a[i],a[(i+1)%N],c[(i+1)%N],c[i]))
b.faces.new(rings[0]);b.faces.new(rings[-1][::-1]);bmesh.ops.recalc_face_normals(b,faces=b.faces);g.put(b,'#d81f2e',smooth=True);g.obj(parent=r)
g=G('B_trim')
def xw(z):return(1-z/h)*1.0
def band(z0,z1,y,col):
    a,c=xw(z0)*.93,xw(z1)*.93;poly(g,[(-a,z0),(a,z0),(c,z1),(-c,z1)],-y,y,col,bev=.008)
band(1.22,1.31,.475,'#f7b733');band(1.05,1.085,.482,'#f7b733')
text(g,'NET WT: 1 BANSA',0,-.485,1.265,.062,'#1a0b1e',ex=.004)
Mx=T(0,0,.63,ry=.03);poly(g,[(-.44,-.3),(.44,-.3),(.3,.3),(-.3,.3)],-.515,-.45,'#f7eede',M=Mx@T(s=(1.1,1,1)),bev=.014)
text(g,'GOODBYE',0,-.52,.155,.2,'#1a0b1e',M=Mx,ex=.012);text(g,'SARAH',0,-.52,-.12,.335,'#d3222f',M=Mx,ex=.02)
# hazard
a0,a1=.15,.27;hh=xw(.21)*.95;box(g,-hh,hh,-.5,-.44,a0,a1,'#f7b733',.006)
for i in range(11):x=-hh+.05+i*(2*hh-.1)/11;poly(g,[(x,a0+.004),(x+.07,a0+.004),(x+.13,a1-.004),(x+.06,a1-.004)],-.506,-.49,'#1a0b1e')
# duct tape
for x,z,rot in((-.55,.42,.5),(.6,.38,-.62)):box(g,-.2,.2,-.03,.0,-.055,.055,'#b9bcc8',.004,M=T(x,-.44,z,ry=rot))
g.obj(parent=r)
g=G('B_belt')
def stick(x,y,rz,t):
    M=T(x,y,.13,rz=rz)@T(ry=t);cyl(g,0,0,0,.055,.27,'#e02534',10,M=M,bev=.0);[cyl(g,0,0,z,.058,.03,'#f7b733',10,M=M)for z in(-.08,.09)]
for i in range(19):x=-1.05+i*2.1/18;stick(x,-.56,0,(x)*.16)
for s in(-1,1):
    for k in range(7):stick(s*1.12,-.45+k*.15,0,s*.2)
limb(g,[(-1.15,-.63,.13),(0,-.64,.12),(1.15,-.63,.13)],.012,'#f0e6d0',5);g.obj(parent=r)
# ================= MGA TAO =================
def person(n,skin,build,h=1):
    r=empty('P_'+n);p={k:G(n+'_'+k)for k in('body','head','armL','armR','legL','legR')};build(p,skin)
    loc={'body':(0,0,.86),'head':(0,0,1.5),'armL':(-.27,0,1.38),'armR':(.27,0,1.38),'legL':(-.12,0,.82),'legR':(.12,0,.82)}
    for k,g in p.items():g.obj(loc[k],r)
    r.scale=(h,h,h);return r
def arms(p,skin,slv=None,sl=.18):
    for k,s in(('armL',-1),('armR',1)):
        limb(p[k],[(0,0,0),(s*.03,0,-.28),(s*.03,-.04,-.55)],.078,skin,10,r2=.066);sph(p[k],s*.03,-.05,-.6,.092,skin,u=10,v=7)
        if slv:limb(p[k],[(0,0,.05),(s*.015,0,-sl)],.115,slv,10,r2=.125)
def legs(p,skin,sl='#2f7fe0',sh_=None,shl=.3):
    for k,s in(('legL',-1),('legR',1)):
        limb(p[k],[(0,0,0),(0,0,-.4),(0,0,-.76)],.1,skin,10,r2=.075);sph(p[k],0,-.07,-.77,.1,skin,(.85,1.5,.5),10,6);box(p[k],-.1,.1,-.27,.11,-.845,-.8,sl,.02)
        limb(p[k],[(-.08,-.08,-.79),(0,-.12,-.705),(.08,-.08,-.79)],.018,sh(sl,.6),5)
        if sh_:limb(p[k],[(0,0,.06),(0,0,-shl)],.135,sh_,10,r2=.155)
def face(g,skin,brow=None,mouth='#7a1a2a',lash=False,z=.14):
    sph(g,0,0,z,.285,skin,(1,.95,1.04),18,12)
    for s in(-1,1):
        sph(g,s*.1,-.262,z+.03,.036,'#1a0b1e',u=8,v=6);sph(g,s*.112,-.292,z+.045,.011,'#ffffff',u=6,v=4);sph(g,s*.285,.0,z,.065,skin,(.6,1,1),8,6);sph(g,s*.165,-.232,z-.055,.045,'#e8755f',(1,.35,.6),8,5)
        if brow:box(g,-.055,.055,-.01,.01,-.014,.014,brow,M=T(s*.1,-.272,z+.12,ry=-s*.2))
    sph(g,0,-.285,z-.02,.04,sh(skin,.9),u=8,v=6);sph(g,0,-.262,z-.115,.052,mouth,(1.25,.35,.5),10,6)
def cap_hair(g,col,z=.14,k=1.06,low=.02):
    b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=18,v_segments=12,radius=.285*k);b.transform(T(0,.02,z+.02,s=(1.02,1,1.05)));bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.z<z+low+max(0,-v.co.y)*.62 and not(v.co.y>.05 and v.co.z>z-.1)],context='VERTS');bmesh.ops.solidify(b,geom=b.faces[:],thickness=.03);bmesh.ops.recalc_face_normals(b,faces=b.faces);g.put(b,col,smooth=True)
def torso(g,col,w=.26,d=.19,h=.6,z=.27,tp=.8):
    b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=16,v_segments=10,radius=1)
    for v in b.verts:
        q=abs(v.co.z)**.55*(1 if v.co.z>0 else -1);k=1-(1-tp)*(v.co.z+1)/2;rr=(1-min(1,abs(v.co.z))**3.4)**.5 if abs(v.co.z)<1 else 0;ln_=math.hypot(v.co.x,v.co.y);u=(v.co.x/ln_,v.co.y/ln_)if ln_>1e-4 else(0,0);v.co=(u[0]*rr*w*k,u[1]*rr*d*k,z+v.co.z*h/2)
    g.put(b,col,smooth=True)
def tatay(p,s):
    torso(p['body'],s,.3,.24,.68,.26);sph(p['body'],0,-.1,.17,.3,s,(1.05,.95,.9),18,12);sph(p['body'],0,-.385,.13,.025,sh(s,.6),u=6,v=5);[sph(p['body'],q*.13,-.2,.4,.03,sh(s,.65),u=6,v=5)for q in(-1,1)]
    torso(p['body'],'#2a55b0',.3,.24,.26,-.03,1);cyl(p['body'],0,0,.07,.29,.045,'#f3c64a',18,M=T(s=(1,.82,1)))
    limb(p['body'],[(-.2,-.24,.18),(-.2,-.2,.5),(-.19,0,.6),(-.19,.2,.5),(-.19,.23,.2)],.07,'#f6f2e8',7);cyl(p['body'],-.2,-.245,.22,.085,.04,'#d3222f',8)
    arms(p,s);legs(p,s,sh_='#2a55b0',shl=.3);face(p['head'],s,'#17101c');cap_hair(p['head'],'#1d1524');box(p['head'],-.1,.1,-.315,-.27,.05,.085,'#17101c',.012)
    cyl(p['armR'],.04,-.1,-.6,.055,.24,'#8a4d1c',10);cyl(p['armR'],.04,-.1,-.42,.025,.14,'#8a4d1c',8);cyl(p['armR'],.04,-.1,-.6,.058,.09,'#f7eede',10)
def nanay(p,s):
    b=p['body'];cyl(b,0,0,.1,.36,.95,'#d2559c',18,.17,M=T(s=(1,.8,1)));torso(b,'#d2559c',.23,.18,.4,.42)
    for i in range(34):
        z=-.3+R()*.8;a=R()*6.28;q=.36-(z+.37)/.95*.19+.005;sph(b,q*math.cos(a),q*.8*math.sin(a),z,.035,random.choice(['#f7c34b','#ffe3ef','#8fe0d0']),(1,1,1),6,4)
    arms(p,s,'#d2559c',.12);legs(p,s,'#e6375a');face(p['head'],s,'#2a1a1a');cap_hair(p['head'],'#2e1c1c')
    for x,y,z in((0,-.1,.45),(-.15,-.05,.41),(.15,-.05,.41),(-.26,.02,.28),(.26,.02,.28),(0,.12,.44),(-.13,.17,.38),(.13,.17,.38)):cyl(p['head'],x,y,z,.062,.16,'#ff8ac0',10,ax='x')
    k=p['armL'];sph(k,-.04,-.08,-.68,.0001,s,u=4,v=3)
def lolo(p,s):
    torso(p['body'],'#f1ead8',.26,.19,.64,.27);[box(p['body'],-.012,.012,-.205,-.19,.02,.5,'#cfc6b0'),[sph(p['body'],0,-.2,z,.014,'#8a7a60',u=6,v=4)for z in(.1,.24,.38)]]
    torso(p['body'],'#6b5846',.25,.2,.24,-.03,1);arms(p,s,'#f1ead8',.2);legs(p,s,'#8a5a33','#6b5846',.42);face(p['head'],s,'#f0f0f8')
    for q in(-1,1):sph(p['head'],q*.25,.06,.17,.11,'#f0f0f8',(.6,1.2,1),8,6)
    for q in(-1,1):
        n=12;limb(p['head'],[(q*.1+.075*math.cos(i*6.283/n),-.305,.17+.07*math.sin(i*6.283/n))for i in range(n+1)],.011,'#3a3040',5)
    limb(p['armR'],[(.05,-.14,-.52),(.05,-.02,-.55),(.05,.02,-1.32)],.027,'#8a5a33',7)
def tita(p,s):
    b=p['body'];cyl(b,0,0,-.02,.37,.62,'#d81f36',18,.17,M=T(s=(1,.82,1)));torso(b,'#d81f36',.23,.18,.42,.42);cyl(b,0,0,.27,.185,.06,'#f7c34b',16,M=T(s=(1,.85,1)))
    for i in range(38):
        z=-.3+R()*.55;a=R()*6.28;q=.37-(z+.33)/.62*.2+.004;sph(b,q*math.cos(a),q*.82*math.sin(a),z,.033,'#ffffff',u=6,v=4)
    for i in range(9):a=math.pi+i*math.pi/8;sph(b,.15*math.cos(a),-.03+.15*math.sin(a),.56+.02*math.sin(a),.028,'#fff6e0',u=6,v=4)
    arms(p,s,'#d81f36',.1);legs(p,s,'#f7c34b');face(p['head'],s,'#5a2a16',mouth='#ff2a5a');cap_hair(p['head'],'#8a4420',k=1.12);sph(p['head'],0,.16,.06,.26,'#8a4420',(1.12,.75,1.25),14,9);sph(p['head'],0,.02,.47,.15,'#8a4420',(1.2,1,.8),12,8)
    for q in(-1,1):sph(p['head'],q*.3,-.03,.03,.035,'#f7c34b',u=8,v=6)
def bata(shirt,num,cap=None,horn=False):
    def f(p,s):
        torso(p['body'],shirt,.29,.23,.74,.2,.75);text(p['body'],num,0,-.235,.24,.24,'#1a0b1e',ex=.012);arms(p,s,shirt,.22);legs(p,s,'#3fae5a','#5a35a2',.36)
        face(p['head'],s,'#17101c',z=.17)
        if cap:cap_hair(p['head'],cap,z=.18,k=1.1,low=.06);sph(p['head'],0,-.3,.29,.17,cap,(1.15,.95,.16),12,6)
        else:
            cap_hair(p['head'],'#17101c',z=.17);[sph(p['head'],x,-.05,.47,.05,'#17101c',(1,1,1.6),6,5)for x in(-.1,0,.1)]
        if horn:cyl(p['armR'],.05,-.36,-.62,.14,.55,'#e6375a',12,.03,M=T(0,0,0),ax='y');cyl(p['armR'],.05,-.63,-.62,.15,.04,'#f7c34b',12,ax='y')
    return f
person('tatay','#b87848',tatay);person('nanay','#cf9566',nanay,.95);person('lolo','#b98559',lolo,.94);person('tita','#e3b083',tita,.97);person('bata','#bf7f4f',bata('#f7c34b','67',horn=True),.68);person('bata2','#ad7040',bata('#3fc0ae','23',cap='#d3222f'),.74)
g=G('phone');box(g,-.09,.09,-.02,.02,-.17,.17,'#1a0b1e',.015);box(g,-.075,.075,-.024,-.018,-.14,.14,'#bfe0ff');g.obj()
r=empty('P_aspin');c='#cf8b48';w='#f3e0bd'
g=G('aspin_body');sph(g,0,0,.42,.25,c,(1.75,.95,.92),16,10);sph(g,.05,0,.34,.2,w,(1.5,.9,.8),12,8);cyl(g,.36,0,.55,.17,.06,'#d3222f',12,M=T(.36,0,.55,ry=.6)@T(-.36,0,-.55));g.obj(parent=r)
g=G('aspin_head');sph(g,0,0,.1,.22,c,(1.05,1,.95),14,10);sph(g,.19,0,.04,.12,w,(1.2,.9,.8),10,8);sph(g,.33,0,.08,.045,'#1a0b1e',u=8,v=6);[sph(g,.155,s*.12,.15,.032,'#1a0b1e',u=8,v=6)for s in(-1,1)];[cyl(g,-.06,s*.13,.33,.085,.24,'#9a5d28',8,.01,M=T())for s in(-1,1)];g.obj((.42,0,.62),r)
g=G('aspin_tail');limb(g,[(0,0,0),(-.14,0,.1),(-.2,0,.26),(-.12,0,.38)],.05,c,8,r2=.035);g.obj((-.4,0,.5),r)
for i,(x,y)in enumerate(((-.28,-.12),(-.28,.12),(.26,-.12),(.26,.12))):g=G('aspin_leg%d'%i);limb(g,[(0,0,0),(0,0,-.3)],.065,c,8,r2=.05);sph(g,.03,0,-.3,.07,w,(1.3,1,.6),8,5);g.obj((x,y,.33),r)
# ---------- mga lumilipad
g=G('D_tsinelas');sph(g,0,0,0,.5,'#1c4f9a',(1,.42,.1),18,6);sph(g,0,0,.05,.49,'#f3f1ff',(1,.41,.07),18,6);limb(g,[(.28,0,.07),(.1,-.1,.2),(-.12,-.17,.06)],.04,'#2f7fe0',7);limb(g,[(.28,0,.07),(.1,.1,.2),(-.12,.17,.06)],.04,'#2f7fe0',7);g.obj()
def mono(n):
    g=G(n);W='#f6f6fc'
    box(g,-.3,.3,-.28,.28,.42,.47,W,.02,seg=2);[box(g,-.29+i*.105,-.23+i*.105,.26,.31,.5,1.0,W,.012)for i in range(6)];limb(g,[(-.3,.29,.48),(-.3,.32,.98),(-.18,.33,1.08),(.18,.33,1.08),(.3,.32,.98),(.3,.29,.48)],.035,W,7)
    for sx in(-1,1):
        limb(g,[(sx*.31,.3,.72),(sx*.34,-.05,.7),(sx*.33,-.26,.66),(sx*.31,-.27,.42)],.035,W,7)
        for sy in(-1,1):limb(g,[(sx*.27,sy*.25,.44),(sx*.33,sy*.31,0)],.042,W,7,r2=.032)
    return g
mono('D_upuan').obj()
g=G('D_kaldero');cyl(g,0,0,0,.36,.36,'#c9d0de',20,.38);cyl(g,0,0,.2,.4,.05,'#eef1f8',20);sph(g,0,0,.22,.36,'#dfe4ef',(1,1,.3),18,8);cyl(g,0,0,.36,.05,.08,'#2a2638',10);[box(g,s*.38-.09,s*.38+.09,-.07,.07,.06,.1,'#8892a8',.02)for s in(-1,1)];g.obj()
g=G('D_yero');n=9
b=bmesh.new();a=[];c_=[]
for i in range(n+1):x=-.8+1.6*i/n;o=.05*(1 if i%2 else -1);a.append(b.verts.new((x,-.45,o)));c_.append(b.verts.new((x,.45,o)))
for i in range(n):b.faces.new((a[i],a[i+1],c_[i+1],c_[i]))
bmesh.ops.solidify(b,geom=b.faces[:],thickness=.03);bmesh.ops.recalc_face_normals(b,faces=b.faces);g.put(b,'#9aa8bc');box(g,.3,.62,-.3,.1,.04,.07,'#a5562c');g.obj()
g=G('D_palanggana');b=bmesh.new();N=20;R_=[(.3,0),(.33,0),(.47,.24),(.52,.25),(.52,.28),(.44,.27),(.29,.03)];V=[[b.verts.new((q*math.cos(i*6.2832/N),q*math.sin(i*6.2832/N),z))for i in range(N)]for q,z in R_]
for a_,c2 in zip(V,V[1:]):[b.faces.new((a_[i],a_[(i+1)%N],c2[(i+1)%N],c2[i]))for i in range(N)]
b.faces.new(V[0][::-1]);b.faces.new(V[-1]);bmesh.ops.recalc_face_normals(b,faces=b.faces);g.put(b,'#f0406a',smooth=True);g.obj()
# ---------- tricycle
g=G('trike');box(g,-1.5,.2,-.55,.65,.45,1.05,'#2f86d8',.08,seg=2);box(g,-1.55,.25,-.6,.7,1.75,1.88,'#f7eede',.05,seg=2);[box(g,x-.03,x+.03,y-.03,y+.03,1,1.78,'#d8dbe6')for x in(-1.4,.1)for y in(-.5,.58)];box(g,-1.3,-.1,.3,.55,1.0,1.4,'#c8202c',.05);text(g,'GWAPO TODA',-.65,-.57,.76,.27,'#f7c34b',ex=.015);text(g,'027',-.65,-.62,1.815,.1,'#c8202c',ex=.01)
box(g,.55,1.35,-.0,.3,.7,.92,'#d3222f',.06,seg=2);box(g,.3,.72,.02,.28,.92,1.02,'#1f1a2c',.03);limb(g,[(1.35,.15,1.35),(1.5,.15,.4)],.05,'#c9cee0',7);limb(g,[(1.3,-.2,1.42),(1.36,.15,1.36),(1.3,.5,1.42)],.035,'#c9cee0',6);sph(g,1.5,.15,1.12,.13,'#fff2c0',u=10,v=8);limb(g,[(.15,.1,.4),(.8,.15,.42),(1.4,.15,.42)],.05,'#8d93a8',6)
for x,y in((-.75,-.6),(.35,.15),(1.48,.15)):cyl(g,x,y,.32,.32,.14,'#231e30',18,ax='y');cyl(g,x,y,.32,.17,.16,'#c9cee0',12,ax='y')
[limb(g,[(-1.5+i*.1,-.6,1.75),(-1.5+i*.1,-.6,1.62)],.012,['#f7c34b','#e6375a','#3fe0c5'][i%3],4)for i in range(18)];g.obj()
# ================= bintana =================
for i,(x,y,z,w,h,c,on)in enumerate(WIN):
    m=bpy.data.meshes.new('W%02d_%s_%d'%(i,c[1:],on));m.from_pydata([(0,0,0),(w,0,0),(w,0,h),(0,0,h)],[],[(0,1,2,3)]);m.materials.append(emat('W_'+c+str(on),c,5 if on else 0));o=bpy.data.objects.new(m.name,m);o.location=(x,y,z);sc.collection.objects.link(o)
for f in[f for f in st.bm.faces if f.normal.y>.55 or(f.normal.z<-.9 and f.calc_center_median().z<.05)]:st.bm.faces.remove(f)
for v in[v for v in st.bm.verts if not v.link_faces]:st.bm.verts.remove(v)
city.obj();STREET=st.obj();ROAD=rd.obj();FLAGS=fl.obj();CITYW=cw.obj()
cwm=emat('citywin','#ffffff',1.6);cwm.node_tree.links.new(cwm.node_tree.nodes.new('ShaderNodeVertexColor').outputs[0],cwm.node_tree.nodes['Principled BSDF'].inputs['Emission Color']);CITYW.data.materials.clear();CITYW.data.materials.append(cwm)
import json;json.dump({'parol':PAR,'lamp':LAMP,'bell':[(1.675,-.05,5.75),(6.125,-.05,5.75)],'win':len(WIN)},open(S+'blender/meta.json','w'))
print('verts',{o.name:len(o.data.vertices)for o in(STREET,ROAD,FLAGS,CITYW)},'win',len(WIN))
bpy.ops.wm.save_as_mainfile(filepath=S+'blender/barangay.blend')
