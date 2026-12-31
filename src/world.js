import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import worldB from './world.glb';import peopleB from './people.glb';
import lmS from './lm_street.webp';import lmR from './lm_road.webp';
import t1 from './tex_tatay.webp';import t2 from './tex_nanay.webp';import t3 from './tex_lolo.webp';import t4 from './tex_tita.webp';import t5 from './tex_bata.webp';import t6 from './tex_bata2.webp';
import {U,rnd,TAU,pick,clamp} from './fx.js';import {PK,META,PH,CITY} from './data.js';
export const G={pow:{value:1},key:{value:1},red:{value:0}};
const buf=u8=>u8.buffer.slice(u8.byteOffset,u8.byteOffset+u8.byteLength);
const load=b=>new Promise((r,j)=>{const l=new GLTFLoader();l.setMeshoptDecoder(MeshoptDecoder);l.parse(buf(b),'',r,j)});
const tex=(u,srgb=true,flip=false)=>new Promise(r=>new THREE.TextureLoader().load(u,t=>{t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;t.flipY=flip;t.anisotropy=4;r(t)}));
function noiseTex(){const n=256,c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d'),im=g.createImageData(n,n),P=[];for(const f of[4,8,16,32,64,128]){const a=new Float32Array(f*f).map(Math.random);P.push([f,a])}
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const o=(s)=>{let v=0,w=.5,t=0;for(const[f,a]of P.slice(s)){const u=x/n*f,q=y/n*f,i=u|0,j=q|0,h=u-i,k=q-j,S=h*h*(3-2*h),R=k*k*(3-2*k),A=(X,Y)=>a[(Y%f)*f+X%f];v+=w*((A(i,j)*(1-S)+A(i+1,j)*S)*(1-R)+(A(i,j+1)*(1-S)+A(i+1,j+1)*S)*R);t+=w;w*=.6}return v/t};const i=(y*n+x)*4;im.data[i]=o(0)*255;im.data[i+1]=o(2)*255;im.data[i+2]=o(4)*255;im.data[i+3]=255}
 g.putImageData(im,0,0);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;return t}
let NT;
// dumi, gasgas, at lapok: para hindi mukhang plastik
const FUR='\nfloat fu=texture2D(uN,vL.xy*vec2(5.,2.2)+vL.z*3.).b,fv=texture2D(uN,vL.xy*.9+vL.z).g;diffuseColor.rgb*=mix(.45,1.25,smoothstep(.3,.7,fu))*mix(.7,1.12,fv);';
const SW='\nvec3 sq=(modelMatrix*vec4(transformed,1.)).xyz;transformed.y+=(sin(uT*2.1+sq.x*.8)*.05+sin(uT*3.7+sq.x*2.3)*.02)/length(modelMatrix[1].xyz);transformed.z+=sin(uT*3.1+sq.x*1.3)*.05/length(modelMatrix[1].xyz);';
const grime=(m,o={})=>{m.onBeforeCompile=s=>{s.uniforms.uN={value:NT};s.uniforms.uPow=G.pow;s.uniforms.uT=U.uT;s.uniforms.uLow=U.uLow;
 s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW,vWn;uniform float uT;').replace('#include <begin_vertex>','#include <begin_vertex>'+(o.sway?'\nvec3 wq=(modelMatrix*vec4(transformed,1.)).xyz;transformed.y+=(sin(uT*2.1+wq.x*.8)*.05+sin(uT*3.7+wq.x*2.3)*.02)/length(modelMatrix[1].xyz);':'')).replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;vWn=normalize(mat3(modelMatrix)*objectNormal);');
 s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vW,vWn;uniform sampler2D uN;uniform float uPow,uLow;float gW;
vec3 tri3(vec3 p){vec3 b=abs(vWn);b=pow(b,vec3(4.));b/=b.x+b.y+b.z+1e-5;if(uLow>.5)return b.z>.5?texture2D(uN,p.xy).rgb:b.y>.5?texture2D(uN,p.xz).rgb:texture2D(uN,p.zy).rgb;return texture2D(uN,p.zy).rgb*b.x+texture2D(uN,p.xz).rgb*b.y+texture2D(uN,p.xy).rgb*b.z;}`)
 .replace('#include <color_fragment>',`#include <color_fragment>
vec3 n1=tri3(vW*.17),n2=tri3(vW*.73);float gr=n1.r*.6+n2.g*.4;gW=0.;
${o.road?`diffuseColor.rgb*=mix(.35,1.,smoothstep(.25,.75,gr))*(.72+.56*texture2D(uN,vW.xz*2.1).b);gW=smoothstep(.5,.62,texture2D(uN,vW.xz*.06+.3).r*.7+n1.g*.3)*step(.5,vWn.y);diffuseColor.rgb*=1.-gW*.6;`
 :`float up=abs(vWn.y);float dr=texture2D(uN,vec2(vW.x*.9+vW.z*.7,vW.y*.045)).g;diffuseColor.rgb*=mix(.76,1.1,smoothstep(.28,.68,gr));diffuseColor.rgb*=mix(1.,mix(.66,1.05,smoothstep(.35,.6,dr)),(1.-up)*.7);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.5,.44,.4),smoothstep(.9,.0,vW.y)*.55*(1.-up));`}`)
 .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
roughnessFactor=clamp(roughnessFactor+(n2.g-.5)*.5,.06,1.);roughnessFactor=mix(roughnessFactor,.07,gW);`)
 .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
if(uLow<.5){float hh=(n2.g+n1.g*.5+tri3(vW*3.1).b*.35)*${o.bump||'.035'}*(1.-gW);vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);vec3 r1=cross(dy,normal),r2=cross(normal,dx);float dt=dot(dx,r1);vec3 gg=sign(dt)*(dFdx(hh)*r1+dFdy(hh)*r2);vec3 nn=abs(dt)*normal-gg;float nl=dot(nn,nn);if(nl>1e-24)normal=nn/sqrt(nl);}`)
 .replace('#include <lights_fragment_maps>',`#ifdef USE_LIGHTMAP
irradiance+=texture2D(lightMap,vLightMapUv).rgb*lightMapIntensity*uPow;
#endif`)};m.customProgramCacheKey=()=>'g'+JSON.stringify(o);return m};
// ilaw ng kalye para sa mga gumagalaw (tao, paputok)
const lit=(m,o={})=>{m.onBeforeCompile=s=>{s.uniforms.uPow=G.pow;s.uniforms.uKey=G.key;s.uniforms.uRed=G.red;s.uniforms.uT=U.uT;s.uniforms.uN={value:NT};
 s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW,vWn,vL;uniform float uT;').replace('#include <begin_vertex>','#include <begin_vertex>'+(o.sway?SW:'')).replace('#include <project_vertex>','#include <project_vertex>\nvec4 wq=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nwq=instanceMatrix*wq;\n#endif\nvW=(modelMatrix*wq).xyz;vL=position*length(modelMatrix[1].xyz);vWn=normalize(mat3(modelMatrix)*'+(o.skin?'objectNormal':'mat3(1.)*objectNormal')+');');
 s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vW,vWn,vL;uniform sampler2D uN;uniform float uPow,uKey,uRed;').replace('#include <color_fragment>','#include <color_fragment>'+(o.fur?FUR:'')).replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
{vec3 N=normalize(vWn);float lx=.55+.45*cos((vW.x+1.)*.52);float k=max(dot(N,normalize(vec3(-.45,.75,.6)))*.8+.2,0.),b=max(dot(N,normalize(vec3(.6,.3,-.75))),0.),v=1.-max(dot(normalize(vViewPosition),normal),0.);
vec3 A=vec3(1.,.66,.40)*k*(.55+.5*lx)*uPow+vec3(.24,.22,.52)*(N.y*.4+.6)*.75+vec3(1.,.55,.3)*b*.5*uPow;A+=vec3(1.4,.1,.05)*uRed*k;
reflectedLight.indirectDiffuse+=diffuseColor.rgb*A*uKey;reflectedLight.indirectSpecular+=(vec3(.5,.5,1.)*.22+vec3(1.,.6,.3)*uPow*.18*b)*pow(clamp(v,0.,1.),3.)*uKey;}`)};m.customProgramCacheKey=()=>'l'+JSON.stringify(o);return m};
export {lit};
/* para sa walang GPU: ilaw kada vertex, isang texture. Baked na ilaw at kislap ng putok, naroon pa rin */
export const CL={p:{value:[0,1,2].map(()=>new THREE.Vector3())},c:{value:[0,1,2].map(()=>new THREE.Color(0,0,0))},h:{value:new THREE.Color(0,0,0)},s:{value:new THREE.Color(0,0,0)},d:{value:new THREE.Vector3(0,1,0)}};
const CM_=new WeakMap();export function cheap(m){let c=CM_.get(m);if(c)return c;c=new THREE.MeshBasicMaterial({vertexColors:m.vertexColors,map:m.map,side:m.side,lightMap:m.lightMap,lightMapIntensity:m.lightMapIntensity,transparent:m.transparent,opacity:m.opacity,stencilWrite:m.stencilWrite,stencilRef:m.stencilRef,stencilFunc:m.stencilFunc,stencilZPass:m.stencilZPass});c.color=m.color;
 const e=m.emissive?m.emissive.clone().multiplyScalar(m.emissiveIntensity):new THREE.Color(0,0,0),bk=!!m.lightMap;
 c.onBeforeCompile=s=>{Object.assign(s.uniforms,{uPow:G.pow,uKey:G.key,uRed:G.red,lp:CL.p,lc:CL.c,lh:CL.h,ls:CL.s,ld:CL.d,uE:{value:e}});
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vLi;uniform vec3 lp[3],lc[3],lh,ls,ld;uniform float uPow,uKey,uRed;').replace('#include <project_vertex>',`#include <project_vertex>
{vec4 q=vec4(transformed,1.);vec3 n=normal;
#ifdef USE_SKINNING
n=objectNormal;
#endif
#ifdef USE_INSTANCING
q=instanceMatrix*q;n=mat3(instanceMatrix)*n;
#endif
vec3 w=(modelMatrix*q).xyz;n=normalize(mat3(modelMatrix)*n+vec3(0.,1e-5,0.));vLi=(lh*(.62+.38*n.y)+ls*max(dot(n,ld),0.))*.318;
for(int i=0;i<3;i++){vec3 D=lp[i]-w;float r=length(D)+.01;vLi+=lc[i]*(.318*max(dot(n,D/r),0.)*pow(r,-1.6)*max(0.,1.-r/60.));}
${bk?'':`float lx=.55+.45*cos((w.x+1.)*.52),k=max(dot(n,vec3(-.424,.707,.566))*.8+.2,0.),b=max(dot(n,vec3(.608,.304,-.76)),0.);vLi+=(vec3(1.,.66,.40)*k*(.55+.5*lx)*uPow+vec3(.24,.22,.52)*(n.y*.4+.6)*.75+vec3(1.,.55,.3)*b*.5*uPow+vec3(1.4,.1,.05)*uRed*k)*uKey;`}}`);
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vLi;uniform float uPow;uniform vec3 uE;').replace('vec3 outgoingLight = reflectedLight.indirectDiffuse;',`vec3 outgoingLight=diffuseColor.rgb*(vLi${bk?'+texture2D(lightMap,vLightMapUv).rgb*lightMapIntensity*uPow*.318*.86':''})+uE;`)};
 c.customProgramCacheKey=()=>'c'+(bk?1:0);CM_.set(m,c);return c}
export const std=(o)=>lit(new THREE.MeshStandardMaterial(o));
export async function build(scene,hi){
 NT=noiseTex();const[w,p,ls,lr,...tx]=await Promise.all([load(worldB),load(peopleB),tex(lmS),tex(lmR),tex(t1),tex(t2),tex(t3),tex(t4),tex(t5),tex(t6)]);
 for(const t of[ls,lr]){t.channel=0;t.anisotropy=1}
 const N={};w.scene.updateMatrixWorld(true);w.scene.traverse(o=>N[o.name]=o);const R={N,win:[],scene};
 const st=N.street,rd=N.road;
 st.material=grime(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.82,lightMap:ls,lightMapIntensity:Math.PI*4*.9}));
 rd.material=grime(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.55,lightMap:lr,lightMapIntensity:Math.PI*4*.75}),{road:1,bump:'.05'});
 Object.assign(rd.material,{stencilWrite:true,stencilRef:1,stencilZPass:THREE.ReplaceStencilOp});rd.renderOrder=1;st.renderOrder=0;st.receiveShadow=rd.receiveShadow=true;st.castShadow=hi;
 N.flags.material=lit(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.9,side:THREE.DoubleSide}),{sway:1});
 N.city.material=new THREE.MeshBasicMaterial({vertexColors:true,color:new THREE.Color(.16,.12,.24)});N.citywin.material=new THREE.MeshBasicMaterial({vertexColors:true,color:new THREE.Color(.75,.62,.42)});
 for(const k in N)if(/^W\d\d_/.test(k)){const[,h,on]=k.split('_');const o=N[k],c=new THREE.Color('#'+h);o.material=new THREE.MeshBasicMaterial();o.userData={c,on:+on[0],win:1};R.win.push(o)}else if(/^rose/.test(k)){N[k].material=new THREE.MeshBasicMaterial({vertexColors:true,color:new THREE.Color(1.5,1.5,1.5)})}
 const vc=std({vertexColors:true,roughness:.55}),met=std({vertexColors:true,roughness:.28,metalness:.35}),gold=std({vertexColors:true,roughness:.3,metalness:.55});R.vc=vc;
 for(const k in N){const o=N[k];if(!o.isMesh||o.material.lightMap||/^(city|citywin|flags|W\d|rose)/.test(k))continue;o.castShadow=true;o.material=/L_metal|L_wheel|kaldero|yero|po_|ta_|bell/.test(k)?met:/T_gold|B_trim/.test(k)?gold:vc;if(/_label$/.test(k))o.material=std({color:'#fff',roughness:.6})}
 N.parol_b&&(N.parol_b.material=new THREE.MeshBasicMaterial({vertexColors:true,color:new THREE.Color(1.6,1.6,1.6)}));
 R.root=new THREE.Group();scene.add(R.root);for(const k of['street','road','flags','city','citywin','trike'])R.root.add(N[k]);for(const o of R.win)R.root.add(o);for(let i=0;i<8;i++)R.root.add(N['rose'+i]);
 for(const k of['city','citywin']){N[k].position.z-=26;N[k].position.y-=1}
 R.parol=[];const PC=['#ff5ca8','#ffb52e','#45c8ff','#5dff8a','#ff4a3c','#c07bff'];META.parol.forEach(([x,y,z,s],i)=>{const g=N.parol.clone();g.position.set(x,z,-y);g.scale.setScalar(s);g.traverse(o=>{if(o.isMesh){o.material=new THREE.MeshBasicMaterial({vertexColors:true});o.userData.parol=i}});R.root.add(g);R.parol.push({g,c:PC.map(c=>new THREE.Color(c)),i:i,ph:rnd(6)})});
 R.bells=META.bell.map(([x,y,z],i)=>{const b=new THREE.Group(),m=N.bell.clone();b.position.set(x,z,-y);b.add(m);m.userData.bell=i;b.userData.v=0;R.root.add(b);return b});
 N.trike.position.add(new THREE.Vector3(-20.6,-.14,3.7));N.trike.userData.trike=1;
 // tao
 const names=['tatay','nanay','lolo','tita','bata','bata2'];R.people={};const PN={};p.scene.updateMatrixWorld(true);p.scene.traverse(o=>PN[o.name]=o);
 names.forEach((n,i)=>{const r=PN['P_'+n],g=new THREE.Group();let m;r.traverse(o=>{if(o.isSkinnedMesh)m=o});const mm=m;mm.material=lit(new THREE.MeshStandardMaterial({map:tx[i],roughness:.62,alphaTest:.45,side:THREE.DoubleSide}),{skin:1});mm.castShadow=true;mm.frustumCulled=false;g.add(r);r.position.set(0,0,0);g.updateMatrixWorld(true);
  const B={};r.traverse(o=>{if(o.isBone){const k=o.name.replace(/(_[LR])_\d+$|_\d+$/,'$1');B[k]={b:o,q:o.quaternion.clone(),pw:o.parent.getWorldQuaternion(new THREE.Quaternion()),p:o.position.clone()}}});mm.userData.person=n;R.people[n]={n,g,B,m:mm};scene.add(g)});
 const furM=lit(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.95}),{fur:1});const as=new THREE.Group();as.add(N.P_aspin);N.P_aspin.position.set(0,0,0);as.traverse(o=>{if(o.isMesh){o.userData.person='aspin';o.castShadow=true;o.material=furM}});scene.add(as);R.aspin={n:'aspin',g:as,head:N.aspin_head,tail:N.aspin_tail,legs:[0,1,2,3].map(i=>N['aspin_leg'+i])};
 // anino sa paa
 const bc=document.createElement('canvas');bc.width=bc.height=64;const bg=bc.getContext('2d'),gr=bg.createRadialGradient(32,32,2,32,32,32);gr.addColorStop(0,'rgba(0,0,0,.75)');gr.addColorStop(1,'rgba(0,0,0,0)');bg.fillStyle=gr;bg.fillRect(0,0,64,64);R.blobM=new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(bc),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2});
 R.blob=(s)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(1,1),R.blobM);m.rotation.x=-Math.PI/2;m.scale.set(s,s*.7,1);m.position.y=.012;m.renderOrder=2;return m};
 for(const n of names){const b=R.blob(1.1);R.people[n].g.add(b);R.people[n].blob=b}{const b=R.blob(1.2);as.add(b)}
 // langit
 R.sky=new THREE.Mesh(new THREE.SphereGeometry(900,48,24),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:{uT:U.uT,uFlash:U.uFlash,uRed:G.red},vertexShader:'varying vec3 v;void main(){v=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec3 v;uniform float uT,uRed;uniform vec3 uFlash;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){vec3 d=normalize(v);float y=max(d.y,0.);vec3 c=mix(vec3(.17,.045,.16),vec3(.028,.022,.13),smoothstep(0.,.32,y));c=mix(c,vec3(.006,.008,.05),smoothstep(.25,.9,y));c+=vec3(.34,.13,.05)*exp(-y*13.);
float a=atan(d.x,-d.z);vec2 q=vec2(a*3.,y*7.);float cl=ns(q+uT*.01)*.55+ns(q*2.3-uT*.013)*.3+ns(q*5.)*.15;cl=smoothstep(.45,.85,cl)*exp(-y*2.2);c+=cl*(vec3(.07,.035,.09)+uFlash*.05);
vec2 s=vec2(a*70.,d.y*75.),i=floor(s),f=fract(s)-.5;float r=h(i);f+=vec2(h(i+3.),h(i+7.))*.6-.3;float tw=.6+.4*sin(uT*(1.+r*4.)+r*60.);c+=step(.93,r)*smoothstep(.09,.0,length(f))*tw*vec3(1.,.93,.85)*1.3*smoothstep(.03,.25,y)*(1.-cl);
vec3 M=normalize(vec3(-.62,.62,-.72));float md=dot(d,M);c+=vec3(1.,.93,.78)*smoothstep(.99885,.9991,md)*(1.1+.3*ns(d.xy*90.))+vec3(.3,.25,.4)*pow(max(md,0.),240.)*.5;
float mx=(a-.52)*3.1,mt=.215*exp(-abs(mx)*2.1)-.03*smoothstep(.04,.0,abs(mx));if(d.y>-.02&&d.y<mt)c=mix(vec3(.035,.02,.085),c*.55,.35)+uFlash*.03;
c+=uFlash*.045*exp(-y*2.5);c=mix(c,c*vec3(1.6,.3,.25)+vec3(.05,0.,0.),uRed);gl_FragColor=vec4(c,1.);}`}));R.sky.renderOrder=-10;R.sky.frustumCulled=false;scene.add(R.sky);
 // mapa ng Pilipinas
 const M=R.map=new THREE.Group();M.visible=false;scene.add(M);const sh=PH.map(r=>{const s=new THREE.Shape();for(let i=0;i<r.length;i+=2)(i?s.lineTo:s.moveTo).call(s,(r[i]-480)/100,(850-r[i+1])/100);return s});
 const ge=new THREE.ExtrudeGeometry(sh,{depth:.22,bevelEnabled:true,bevelSize:.025,bevelThickness:.03,bevelSegments:1,curveSegments:1});const lm=R.landM=std({color:'#3d5a4a',roughness:.75});const land=new THREE.Mesh(ge,[lm,std({color:'#f0a63a',emissive:'#ff8a2a',emissiveIntensity:1.1,roughness:.5})]);M.add(land);
 M.add(R.sea=new THREE.Mesh(new THREE.PlaneGeometry(120,120),new THREE.ShaderMaterial({uniforms:{uT:U.uT,uFlash:U.uFlash},vertexShader:'varying vec2 p;void main(){p=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 p;uniform float uT;uniform vec3 uFlash;void main(){float w=sin(p.x*3.+sin(p.y*2.+uT*.7)*1.5+uT)*sin(p.y*4.-uT*.6+sin(p.x*1.7)*2.);float r=length(p*vec2(1.,.7));vec3 c=mix(vec3(.018,.045,.17),vec3(.003,.006,.03),smoothstep(2.,16.,r));c+=smoothstep(.75,1.,w)*(vec3(.012,.03,.075)+uFlash*.12)*exp(-r*.12);gl_FragColor=vec4(c+uFlash*.03*exp(-r*.15),1.);}'})));R.sea.position.z=-.1;
 R.city=CITY.map(([n,la,lo,al])=>{const x=((lo-116.5)*97.63-480)/100,y=(850-(21.4-la)*100)/100,c=document.createElement('canvas');c.width=512;c.height=96;const g=c.getContext('2d');g.font='56px "Lilita One"';g.textAlign=al<0?'right':al>0?'left':'center';g.textBaseline='middle';g.lineJoin='round';g.lineWidth=13;g.strokeStyle='#0a0b2e';const X=al<0?500:al>0?12:256;g.strokeText(n,X,48);g.fillStyle='#fff1cf';g.fillText(n,X,48);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;const s=new THREE.Sprite(new THREE.SpriteMaterial({map:t,transparent:true,opacity:.0,depthTest:false}));s.scale.set(3.4,.6375,1);s.center.set(al<0?1.03:al>0?-.03:.5,al===0?-.15:.5);s.position.set(x,y,.35);s.renderOrder=30;M.add(s);
  const d=new THREE.Mesh(new THREE.SphereGeometry(.05,10,8),new THREE.MeshBasicMaterial({color:'#8a80d8'}));d.position.set(x,y,.3);M.add(d);return{n,x,y,s,d,on:0}});
 return R}
/* mitsa na nauubos */
export function fuseMesh(pts,r=.016){const c=new THREE.CatmullRomCurve3(pts.map(p=>new THREE.Vector3(p[0],p[2],-p[1])));const g=new THREE.TubeGeometry(c,36,r,6);const m=new THREE.Mesh(g,fuseM());m.userData.c=c;m.castShadow=false;m.burn=t=>{g.setDrawRange(0,Math.ceil((1-t)*36)*36);return c.getPoint(1-clamp(t,0,1))};return m}
let FM;const fuseM=()=>FM||(FM=std({color:'#6fae6a',roughness:.9}));
/* papel na nakadikit sa paputok */
export function label(ar,t,col,k=1){const W=512,H=Math.round(W/ar),c=document.createElement('canvas');c.width=W;c.height=clamp(H,120,760);paint(c,t,col,k);const x=new THREE.CanvasTexture(c);x.colorSpace=THREE.SRGBColorSpace;x.flipY=false;x.anisotropy=8;return x}
export function paint(c,t,col,k=1){const g=c.getContext('2d'),W=c.width,H=c.height;g.fillStyle='#f7eede';g.fillRect(0,0,W,H);for(let i=0;i<260;i++){g.fillStyle=`rgba(${rnd()<.5?'120,80,40':'255,255,255'},${rnd(.05)})`;g.fillRect(rnd(W),rnd(H),rnd(40),rnd(1,3))}
 const b=Math.min(W,H)*.05;g.strokeStyle=col;g.lineWidth=b;g.strokeRect(b*.9,b*.9,W-b*1.8,H-b*1.8);g.textAlign='center';g.textBaseline='middle';
 if(!t){g.fillStyle=col;g.font=`${Math.min(W*.5,H*.72)}px "Lilita One"`;g.fillText('???',W/2,H*.53);return}
 const iw=(W-b*5)*k,ih=H-b*5;let best=null;const ws=t.split(' ');for(let n=1;n<=Math.min(6,ws.length);n++){let L=[],bw=1e9;const go=(i,k,ac)=>{if(k===1){const l=[...ac,ws.slice(i).join(' ')],m=Math.max(...l.map(s=>s.length));if(m<bw){bw=m;L=l}return}for(let j=i+1;j<=ws.length-k+1;j++)go(j,k-1,[...ac,ws.slice(i,j).join(' ')])};go(0,n,[]);g.font='100px "Lilita One"';const mw=Math.max(...L.map(s=>g.measureText(s).width)),z=Math.min(iw/mw*100,ih/n/.98);if(!best||z>best.z)best={z,L}}
 g.font=`${best.z}px "Lilita One"`;const lh=best.z*.98;best.L.forEach((s,i)=>{g.fillStyle=i%2?col:'#1a0b1e';if(best.L.length===1)g.fillStyle=col;g.fillText(s,W/2,H/2+(i-(best.L.length-1)/2)*lh+best.z*.03)})}
