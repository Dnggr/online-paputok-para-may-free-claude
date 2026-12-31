import bpy,bmesh,sys,math,json,random,numpy as np
sys.path.insert(0,'./blender')
from pack import *
from PIL import Image,ImageEnhance,ImageDraw,ImageFont,ImageFilter
from mathutils import Vector
S='./';TX=A+'textures/'
BM,B,_=pack('base.pack');TM,TG,_=pack('targets.pack')
base=B['positions'].reshape(-1,3).astype(np.float64);UV0=B['uvs'].reshape(-1,2);FV=B['faceVerts'].reshape(-1,4);FU=B['faceUVs'].reshape(-1,4)
W0=np.zeros((len(base),len(BM['bones'])));o=B['wOff']
for v in range(len(base)):
    s=slice(o[v],o[v+1]);W0[v,B['wBone'][s]]+=B['wVal'][s]
bn=[b['name']for b in BM['bones']];par={b['name']:b['parent']for b in BM['bones']}
KEEP=['root','spine05','spine03','spine01','neck01','head','jaw']+[a+'.'+s for s in'LR'for a in('clavicle','upperarm01','lowerarm01','wrist','finger2-1','upperleg01','lowerleg01','foot')]
def kept(n):
    if n.startswith('finger')and'1-'!=n[6:8]:return'finger2-1.'+n[-1]
    while n and n not in KEEP:n=par.get(n)
    return n or'root'
IX=[KEEP.index(kept(n))for n in bn];WK=np.zeros((len(base),len(KEEP)))
for i,k in enumerate(IX):WK[:,k]+=W0[:,i]
def tgt(n):
    a,l,s=TM['targets'][n];q=slice(a,a+l);f=lambda c:np.cumsum((TG[c+'lo'][q].astype(np.int64)|(TG[c+'hi'][q].astype(np.int64)<<8))).astype(np.uint16).view(np.int16)*s
    ix=TG['idx'][q].astype(np.int64)
    return ix,np.stack([f('x'),f('y'),f('z')],1)
# idx ay delta-coded; suriin kung cumsum
def apply(V,n,w):
    if abs(w)<1e-4:return
    ix,d=tgt(n);ix=np.cumsum(ix)&0xffff;V[ix]+=d*w
def macro(V,g,age,mus,wt,ht,race='asian'):
    # age: dict child/young/old -> weight; mus,wt,ht: 0..1 (.5 normal)
    tri=lambda v,n:{'min'+n:max(0,1-2*v),'average'+n:1-abs(2*v-1),'max'+n:max(0,2*v-1)}
    for a,aw in age.items():
        apply(V,f'macrodetails/{race}-{g}-{a}',aw)
        for m,mw in tri(mus,'muscle').items():
            for w,ww in tri(wt,'weight').items():
                apply(V,f'macrodetails/universal-{g}-{a}-{m}-{w}',aw*mw*ww);h='maxheight' if ht>.5 else'minheight';apply(V,f'macrodetails/height/{g}-{a}-{m}-{w}-{h}',aw*mw*ww*abs(2*ht-1))
AW,AH=1280,768
CELL={'skin':(0,0,768,768),'cloth':(768,0,512,512),'hair':(768,512,256,256),'shoe':(1024,512,128,128),'eye':(1152,512,128,128),'brow':(1024,640,128,128),'lash':(1152,640,128,128)}
class Man:
    def __init__(s,n):s.n=n;s.v=[];s.w=[];s.f=[];s.u=[];s.c=0;s.at=Image.new('RGBA',(AW,AH),(128,100,80,255))
    def img(s,cell,im,tint=None):
        x,y,w,h=CELL[cell];im=im.convert('RGBA').resize((w,h),Image.LANCZOS)
        if tint:
            a=np.asarray(im).astype(np.float32).copy();a[...,:3]=np.clip(a[...,:3]*np.array(tint),0,255);im=Image.fromarray(a.astype(np.uint8))
        s.at.paste(im,(x,y))
    def add(s,V,Wt,faces,uvs,cell):  # faces: list ng (vidx,uvidx)
        x,y,w,h=CELL[cell];e=1.5;b=s.c
        s.v.append(V);s.w.append(Wt);s.c+=len(V)
        for fv,fu in faces:s.f.append([b+int(i)for i in fv]);s.u.append([((x+e+np.clip(uvs[j][0],0,1)*(w-2*e))/AW,1-(y+e+(1-np.clip(uvs[j][1],0,1))*(h-2*e))/AH)for j in fu])
def proxy(V,f):
    m,a,_=pack('proxies/'+f+'.pack');sc_=np.array([abs(V[p][i]-V[q][i])/d for i,(p,q,d)in enumerate(m['scale'])]);R=a['refs'].reshape(-1,3);w=a['weights'].reshape(-1,3).astype(np.float64)
    P=(V[R]*w[...,None]).sum(1)+a['offsets'].reshape(-1,3)*sc_;Wt=(WK[R]*w[...,None]).sum(1);Wt=np.clip(Wt,0,None);Wt/=Wt.sum(1,keepdims=True)+1e-9
    fs=[];i=0
    for z in a['faceSizes']:
        z=int(z);q=list(range(i,i+z));i+=z;fv=[int(a['faceVerts'][k])for k in q];fu=[int(a['faceUVs'][k])for k in q]
        if len(set(fv))<len(fv):
            t=[(v,u)for j,(v,u)in enumerate(zip(fv,fu))if v not in fv[:j]];fv=[x[0]for x in t];fu=[x[1]for x in t]
        if len(fv)>2:fs.append((fv,fu))
    return P,Wt,fs,a['uvs'].reshape(-1,2),set(a['deleteVerts'].tolist()),m
def comps(n,fs):
    p=list(range(n))
    def f(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    for fv,_ in fs:
        for v in fv[1:]:p[f(v)]=f(fv[0])
    return[f(i)for i in range(n)]
def human(n,g,age,mus,wt,ht,tall,extra={},skin='middleage_asian_male',tone=(.80,.66,.55),outfit=None,ctex=None,ctint=None,mode=None,hair=None,htint=(1,1,1),shoes=None,brow='eyebrow001',slip=None,hat=None,decal=None):
    V=base.copy();macro(V,g,age,mus,wt,ht)
    for t,w in extra.items():apply(V,t,w)
    H=Man(n);sk=Image.open(TX+f'skin_{skin}.jpg');H.img('skin',sk,tone);dele=set();ymin=V[np.unique(FV)][:,1].min();ymax=V[np.unique(FV)][:,1].max();hgt=ymax-ymin;k=tall/hgt
    J=lambda j:V[BM['joints'][j]].mean(0)
    if outfit:
        P,Wt,fs,uv,dv,m=proxy(V,'outfit_'+outfit);im=Image.open(TX+(ctex or m['material']['diffuse']))
        if decal:decal(im:=im.convert('RGBA'))
        if mode=='shorts':
            hip=J('upperleg01.L____head')[1];knee=J('lowerleg01.L____head')[1];c=comps(len(P),fs);top={}
            for i,r in enumerate(c):top[r]=max(top.get(r,-99),P[i][1])
            fs=[f for f in fs if top[c[f[0][0]]]<hip+1.6 and P[f[0]][:,1].mean()>knee-.15];used=set(v for f in fs for v in f[0]);zz=[P[v][1]for v in used];lo,hi=min(zz),max(zz);dv={d for d in dv if lo+.35<V[d][1]<hi-.35};print(n,'shorts faces',len(fs),lo,hi)
        H.img('cloth',im,ctint);H.add(P,Wt,fs,uv,'cloth');dele|=dv
    if shoes:P,Wt,fs,uv,dv,m=proxy(V,'shoes_'+shoes);H.img('shoe',Image.open(TX+m['material']['diffuse']));H.add(P,Wt,fs,uv,'shoe');dele|=dv
    if hair:P,Wt,fs,uv,dv,m=proxy(V,'hair_'+hair);H.img('hair',Image.open(TX+m['material']['diffuse']),htint);H.add(P,Wt,fs,uv,'hair')
    if hat:P,Wt,fs,uv,dv,m=proxy(V,'hat_'+hat);H.img('shoe',Image.open(TX+m['material']['diffuse']),(1.25,1.1,.85));H.add(P,Wt,fs,uv,'shoe')
    P,Wt,fs,uv,dv,m=proxy(V,'eyes_low-poly');H.img('eye',Image.open(TX+'eyes_blackbrown.png'));H.add(P,Wt,fs,uv,'eye')
    P,Wt,fs,uv,dv,m=proxy(V,'eyebrows_'+brow);H.img('brow',Image.open(TX+f'eyebrows_{brow}.png'),htint if g=='male'else(1,1,1));H.add(P,Wt,fs,uv,'brow')
    P,Wt,fs,uv,dv,m=proxy(V,'eyelashes_eyelashes01');H.img('lash',Image.open(TX+'eyelashes_eyelashes01.png'));H.add(P,Wt,fs,uv,'lash')
    vis=[(fv,fu)for fv,fu in zip(FV,FU)if not all(int(v)in dele for v in fv)];us=sorted({int(v)for fv,_ in vis for v in fv});mp={v:i for i,v in enumerate(us)}
    H.add(V[us],WK[us],[([mp[int(v)]for v in fv],fu)for fv,fu in vis],UV0,'skin')
    allv=np.concatenate(H.v);W=np.concatenate(H.w)
    # y pataas sa MH -> z pataas; paa sa 0
    conv=lambda p:Vector((p[0]*k,-p[2]*k,(p[1]-ymin)*k))
    me=bpy.data.meshes.new(n);me.from_pydata([conv(p)for p in allv],[],H.f);uvl=me.uv_layers.new(name='UVMap');i=0
    for u in H.u:
        for q in u:uvl.data[i].uv=q;i+=1
    for p in me.polygons:p.use_smooth=True
    fn=S+f'blender/tex_{n}.png';H.at.save(fn);mt=bpy.data.materials.new('H_'+n);mt.use_nodes=True;nt=mt.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(fn);nt.links.new(t.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']);nt.links.new(t.outputs[1],nt.nodes['Principled BSDF'].inputs['Alpha']);nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.55;me.materials.append(mt)
    ar=bpy.data.armatures.new('A_'+n);ao=bpy.data.objects.new('P_'+n,ar);sc=bpy.context.scene;sc.collection.objects.link(ao);ob=bpy.data.objects.new(n+'_mesh',me);sc.collection.objects.link(ob);ob.parent=ao
    bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
    for b in KEEP:
        q=ar.edit_bones.new(b.replace('.','_'));q.head=conv(J(b+'____head'));q.tail=conv(J(b+'____tail'))
        if(q.tail-q.head).length<.01:q.tail=q.head+Vector((0,0,.03))
        p=par[b];p=kept(p)if p else None
        if p and p!=b:q.parent=ar.edit_bones[p.replace('.','_')]
    bpy.ops.object.mode_set(mode='OBJECT')
    # tsinelas
    if slip:
        bm=bmesh.new();bm.from_mesh(me);ul=bm.loops.layers.uv.active
        for sd in'LR':
            ft=conv(J(f'foot.{sd}____head'));L=[me.vertices[i].co for i in range(len(allv)-len(us),len(allv))if WK[us[i-(len(allv)-len(us))],KEEP.index('foot.'+sd)]>.6 and me.vertices[i].co.z<.05];xs=[p.x for p in L];ys=[p.y for p in L];cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2;rx,ry=(max(xs)-min(xs))/2+.012,(max(ys)-min(ys))/2+.015
            H.w.append(np.eye(len(KEEP))[[KEEP.index('foot.'+sd)]*44]);ring=[]
            for z in(-.018,.006):ring.append([bm.verts.new((cx+rx*math.cos(a)*(1 if math.sin(a)<0 else .84),cy+ry*math.sin(a),z))for a in[i*math.tau/16 for i in range(16)]])
            fc=[bm.faces.new(ring[1]),bm.faces.new(ring[0][::-1])]+[bm.faces.new((ring[0][i],ring[0][(i+1)%16],ring[1][(i+1)%16],ring[1][i]))for i in range(16)]
            for s in(-1,1):
                P=[(cx,cy-ry*.72,.012),(cx+s*rx*.45,cy-ry*.3,.062),(cx+s*rx*.95,cy+ry*.05,.012)];q=[[bm.verts.new((p[0]+dx*(1 if j!=1 else .8),p[1]+dy,p[2]+.004))for dx,dy in((-.008,-.008),(.008,.008))]for j,p in enumerate(P)]
                for a,b in zip(q,q[1:]):fc.append(bm.faces.new((a[0],a[1],b[1],b[0])))
            for f in fc:
                f.smooth=False
                for l in f.loops:l[ul].uv=slip
        nv=len(bm.verts);bm.to_mesh(me);bm.free();W=np.concatenate(H.w);W=W[:nv]
    for i,b in enumerate(KEEP):
        vg=ob.vertex_groups.new(name=b.replace('.','_'))
        for v in np.nonzero(W[:,i]>.02)[0]:vg.add([int(v)],float(W[v,i]),'REPLACE')
    md=ob.modifiers.new('a','ARMATURE');md.object=ao;print(n,'verts',len(me.vertices),'tris~',sum(len(p.vertices)-2 for p in me.polygons),'h',tall);return ao
def num(t,col='#fff'):
    def f(im):
        d=ImageDraw.Draw(im);w=im.size[0];F=ImageFont.truetype(S+'lilita.ttf',int(w*.12));d.ellipse((w*.495,w*.095,w*.62,w*.24),fill=im.getpixel((int(w*.47),int(w*.3))));d.text((w*.558,w*.175),t,font=F,fill=col,anchor='mm');d.text((w*.17,w*.2),t,font=F,fill=col,anchor='mm')
    return f
def kap(im):
    d=ImageDraw.Draw(im);w=im.size[0];g=(206,206,206);d.rectangle((w*.2,w*.11,w*.3,w*.17),fill=g);d.rectangle((w*.44,w*.12,w*.63,w*.21),fill=g);F=lambda z:ImageFont.truetype(S+'lilita.ttf',int(w*z))
    d.text((w*.19,w*.155),'KAP.',font=F(.045),fill='#1d3fa8',anchor='mm');d.text((w*.19,w*.2),'BALDO',font=F(.062),fill='#c3172b',anchor='mm');d.text((w*.19,w*.24),'ISANG BOTO, ISANG LECHON',font=F(.0125),fill='#222',anchor='mm')
    d.text((w*.54,w*.16),'SERBISYONG',font=F(.035),fill='#1d3fa8',anchor='mm');d.text((w*.54,w*.2),'BALDO!',font=F(.055),fill='#c3172b',anchor='mm')
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=S+'blender/barangay.blend')
    for o in list(bpy.data.objects):
        r=o
        while r.parent:r=r.parent
        if r.name in('P_tatay','P_nanay','P_lolo','P_tita','P_bata','P_bata2'):o['x']=1
    for o in[o for o in bpy.data.objects if o.get('x')]:bpy.data.objects.remove(o)
    us=lambda x,y:(x/AW,1-y/AH)
    human('tatay','male',{'young':.45,'old':.55},.45,.93,.42,1.66,{'stomach/stomach-pregnant-incr':.9},outfit='male_casualsuit04',mode='shorts',hair='short01',tone=(.74,.59,.48),slip=(.72,.52))
    human('nanay','female',{'young':.45,'old':.55},.4,.72,.36,1.54,{},skin='middleage_asian_female',outfit='toigo_dress_with_tiered_skirt',hair='rehmanpolanski_hair_bun_brown',htint=(.35,.3,.32),brow='eyebrow002',tone=(.82,.67,.56),slip=(.93,.18))
    human('lolo','male',{'old':1},.25,.4,.35,1.58,{},skin='old_asian_male',outfit='male_casualsuit06',hair='short01',htint=(4.2,4.2,4.4),hat='fedora01',tone=(.76,.62,.5),ctint=(1.08,1.06,1),decal=kap,slip=(.72,.52))
    human('tita','female',{'young':.72,'old':.28},.45,.66,.4,1.56,{},skin='middleage_asian_female',outfit='toigo_cut_out_dress',hair='toigo_inverted_bob_with_bangs',htint=(.9,.55,.4),brow='eyebrow006',tone=(.88,.73,.62),shoes='shoes04')
    human('bata','male',{'child':.85,'young':.15},.5,.45,.45,1.18,{},skin='young_asian_male',outfit='male_casualsuit02',hair='short01',tone=(.72,.57,.46),decal=num('67'),ctint=None,shoes='shoes06')
    human('bata2','male',{'child':.8,'young':.2},.5,.62,.5,1.27,{},skin='young_asian_male',outfit='male_casualsuit04',ctex='outfit_male_casualsuit04.jpg',hair='short04',tone=(.78,.63,.52),decal=num('23'),shoes='shoes05')
    bpy.ops.wm.save_as_mainfile(filepath=S+'blender/barangay2.blend')
