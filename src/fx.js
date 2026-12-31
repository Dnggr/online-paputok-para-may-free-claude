/* particles sa GPU: isusulat lang minsan, shader na ang bahala sa lipad */
import * as THREE from 'three';
export const TAU=Math.PI*2,rnd=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t;
export const hex=h=>{const c=new THREE.Color(h);return[c.r,c.g,c.b]};
export const C={white:hex('#ffffff'),cream:hex('#ffe9a8'),gold:hex('#ffbe3c'),orange:hex('#ff8a2a'),red:hex('#ff3a28'),crim:hex('#ff2456'),pink:hex('#ff5cae'),vio:hex('#b45cff'),blue:hex('#5470ff'),sky:hex('#3fb8ff'),teal:hex('#2fe6c0'),green:hex('#62f050'),silver:hex('#cfe0ff')};
export const FEST=[[C.gold,C.cream],[C.pink,C.vio],[C.sky,C.white],[C.red,C.gold],[C.teal,C.sky],[C.green,C.gold],[C.vio,C.blue],[C.orange,C.crim],[C.pink,C.silver],[C.blue,C.red],[C.crim,C.white]];
export const U={uT:{value:0},uRes:{value:new THREE.Vector2(1,1)},uFlash:{value:new THREE.Color(0,0,0)},uAmb:{value:new THREE.Color(.16,.13,.24)},uFloor:{value:-.13},uPx:{value:1},uGain:{value:1},uLow:{value:0}};
const ST=20;
export class Sparks{
 constructor(n){this.n=n;this.i=0;this.lo=1e9;this.hi=-1;this.wrap=false;const a=this.a=new Float32Array(n*ST);for(let i=0;i<n;i++)a[i*ST+3]=-99;
  const b=this.b=new THREE.InstancedInterleavedBuffer(a,ST,1);b.setUsage(THREE.DynamicDrawUsage);const g=this.g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,0,0,1,0,0,-1,1,0,1,1,0]),3));g.setIndex([0,1,2,2,1,3]);
  ['aP','aV','aC','aD','aE'].forEach((k,j)=>g.setAttribute(k,new THREE.InterleavedBufferAttribute(b,4,j*4)));g.instanceCount=n;
  const mat=m=>new THREE.ShaderMaterial({uniforms:{uT:U.uT,uRes:U.uRes,uFloor:U.uFloor,uPx:U.uPx,uGain:U.uGain,uM:{value:m}},transparent:true,depthWrite:false,depthTest:!m,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,vertexShader:`
attribute vec4 aP,aV,aC,aD,aE;uniform float uT,uFloor,uPx,uM;uniform vec2 uRes;varying vec4 vC;varying vec2 vQ;varying float vG;
vec3 at(float t){float k=aD.x,e=1.-exp(-k*t);vec3 p=aP.xyz+aV.xyz*e/k-vec3(0.,aD.y*(t-e/k)/k,0.);if(aD.w<4.5&&p.y<uFloor){float q=uFloor-p.y;p.y=uFloor+.28*abs(sin(q*2.6))*exp(-q*.8);}
 if(uM>.5){p.y=2.*uFloor-p.y;p.x+=sin(p.y*3.+aP.x*9.+uT*2.)*.12;}return p;}
void main(){float t=uT-aP.w,L=aV.w;vG=0.;if(t<0.||t>L||aP.w<-50.){gl_Position=vec4(2.,2.,2.,1.);return;}
 float l=1.-t/L;vec4 h=projectionMatrix*viewMatrix*vec4(at(t),1.);float id=fract(sin(dot(aV.xyz,vec3(12.98,78.2,37.7)))*43758.5);
 float m=aD.w;vec3 col=mix(aE.rgb,aC.rgb,smoothstep(.35,.6,l));float a=smoothstep(0.,.28,l);
 if(m>.5&&m<1.5)a*=step(.5,fract(id*7.+uT*(9.+id*9.)))*1.7;
 if(m>1.5&&m<2.5){float z=step(l,.24);a=mix(a*.5,step(.45,fract(id*3.+uT*17.))*3.2,z);col=mix(col,vec3(1.,.9,.7),z);}
 if(h.w<.12){gl_Position=vec4(2.,2.,2.,1.);return;}
 float s=aC.w*uPx/h.w;
 if(aD.z<=0.){vG=1.;float gr=m>3.5&&m<4.5?1.:(.75+.25*smoothstep(1.,.8,l));vec2 q=vec2(position.x,position.y*2.-1.);vQ=q;a=l*l;h.xy+=q*s*gr/uRes*2.*h.w;gl_Position=h;vC=vec4(aC.rgb*aE.w,a);if(uM>.5)vC.a*=.5;return;}
 vec4 b=projectionMatrix*viewMatrix*vec4(at(max(0.,t-aD.z)),1.);if(b.w<.12)b=h;
 vec2 A=h.xy/h.w*uRes,B=b.xy/b.w*uRes,d=A-B;float ln=length(d);d=ln<1.?vec2(0.,1.):d/ln;float w=max(s,1.15);a*=min(1.,s/1.15+.25);
 vec2 n=vec2(-d.y,d.x);vec4 o=mix(b,h,position.y);vec2 px=n*position.x*w+d*(position.y*2.-1.)*w;o.xy+=px/uRes*o.w;gl_Position=o;vQ=position.xy;vC=vec4(mix(col,vec3(1.,.96,.88),smoothstep(.72,1.,l)*.65)*aE.w,a);}`,
 fragmentShader:`uniform float uM,uGain;varying vec4 vC;varying vec2 vQ;varying float vG;void main(){float a;vec3 c=vC.rgb;
 if(vG>.5){float r=length(vQ);if(r>1.)discard;a=(exp(-r*r*5.)-.0067)*vC.a;}else{a=max(0.,1.-vQ.x*vQ.x)*pow(clamp(vQ.y,0.,1.),1.5)*vC.a;c=mix(c,vec3(1.,.97,.9)*max(c.r,max(c.g,c.b)),smoothstep(.86,1.,vQ.y)*.6);}
 gl_FragColor=vec4(c*a*uGain*(uM>.5?.2:1.),1.);}`,...(m?{stencilWrite:true,stencilRef:1,stencilFunc:THREE.EqualStencilFunc}:{})});
  this.mesh=new THREE.Mesh(g,mat(0));this.mirror=new THREE.Mesh(g,mat(1));for(const m of[this.mesh,this.mirror])m.frustumCulled=false;this.mesh.renderOrder=20;this.mirror.renderOrder=4}
 // drag, gravity, haba ng buntot, mode(0 plain 1 kindat 2 crackle 3 glow)
 add(x,y,z,vx,vy,vz,life,c,o={}){const i=this.i++*ST,a=this.a;if(this.i>=this.n){this.i=0;this.wrap=true}
  a[i]=x;a[i+1]=y;a[i+2]=z;a[i+3]=U.uT.value+(o.d||0);a[i+4]=vx;a[i+5]=vy;a[i+6]=vz;a[i+7]=life;a[i+8]=c[0];a[i+9]=c[1];a[i+10]=c[2];a[i+11]=o.s||.05;a[i+12]=o.k||1.2;a[i+13]=o.g??3;a[i+14]=o.tr??.12;a[i+15]=o.m||0;const e=o.c2||c;a[i+16]=e[0];a[i+17]=e[1];a[i+18]=e[2];a[i+19]=o.b||1.6;
  const q=i/ST;if(q<this.lo)this.lo=q;if(q>this.hi)this.hi=q}
 glow(x,y,z,r,life,c,b=1,o={}){this.add(x,y,z,o.vx||0,o.vy||0,o.vz||0,life,c,{s:r,tr:0,m:3,k:1,g:0,b,d:o.d})}
 flush(){this.b.clearUpdateRanges();if(this.wrap){this.b.needsUpdate=true}else if(this.hi>=0){this.b.addUpdateRange(this.lo*ST,(this.hi-this.lo+1)*ST);this.b.needsUpdate=true}this.lo=1e9;this.hi=-1;this.wrap=false}
 cap(n){n=Math.min(n,this.a.length/ST);this.n=n;this.g.instanceCount=n;if(this.i>=n){this.i=0;this.wrap=true}}
 clear(){for(let i=0;i<this.n;i++)this.a[i*ST+3]=-99;this.lo=0;this.hi=this.n-1}}
function puffTex(){const n=128,c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d');for(let i=0;i<46;i++){const a=rnd(TAU),d=rnd(1)**.6*34,x=64+Math.cos(a)*d,y=64+Math.sin(a)*d,R=rnd(10,27),q=rnd()<.5?255:150,r=g.createRadialGradient(x,y,0,x,y,R);r.addColorStop(0,`rgba(${q},${q},${q},.2)`);r.addColorStop(1,`rgba(${q},${q},${q},0)`);g.fillStyle=r;g.fillRect(0,0,n,n)}const t=new THREE.CanvasTexture(c);return t}
export class Smoke{
 constructor(n){this.n=n;this.i=0;const a=this.a=new Float32Array(n*16);for(let i=0;i<n;i++)a[i*16+3]=-99;const b=this.b=new THREE.InstancedInterleavedBuffer(a,16,1);b.setUsage(THREE.DynamicDrawUsage);const g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,-1,1,0,1,1,0]),3));g.setIndex([0,1,2,2,1,3]);
  ['aP','aV','aC','aD'].forEach((k,j)=>g.setAttribute(k,new THREE.InterleavedBufferAttribute(b,4,j*4)));g.instanceCount=n;
  const m=new THREE.ShaderMaterial({uniforms:{uT:U.uT,uFlash:U.uFlash,uAmb:U.uAmb,uX:{value:puffTex()}},transparent:true,depthWrite:false,vertexShader:`attribute vec4 aP,aV,aC,aD;uniform float uT;varying vec2 vU;varying vec4 vC;varying float vE;void main(){float t=uT-aP.w,L=aV.w;if(t<0.||t>L||aP.w<-50.){gl_Position=vec4(2.,2.,2.,1.);return;}
 float l=t/L,e=(1.-exp(-1.4*t))/1.4;vec3 p=aP.xyz+aV.xyz*e+vec3(.12,.10,0.)*t;float s=aC.w+aD.x*(1.-exp(-1.1*t)),r=aD.y*6.28+t*(aD.y-.5)*.7;vec4 v=viewMatrix*vec4(p,1.);mat2 R=mat2(cos(r),sin(r),-sin(r),cos(r));v.xy+=R*position.xy*s;gl_Position=projectionMatrix*v;vU=position.xy*.5+.5;vE=aD.w*exp(-t*aD.w*.55);vC=vec4(aC.rgb,aD.z*smoothstep(0.,.05,l)*pow(1.-l,1.3)*smoothstep(.4,2.5,-v.z));}`,
  fragmentShader:`uniform sampler2D uX;uniform vec3 uFlash,uAmb;varying vec2 vU;varying vec4 vC;varying float vE;void main(){vec4 t=texture2D(uX,vU);float a=t.a*vC.a;if(a<.004)discard;vec3 c=vC.rgb*(t.rgb*.7+.3)*(uAmb+uFlash*.8);c+=vE*mix(vec3(1.4,.16,.02),vec3(3.2,1.5,.35),smoothstep(.3,.9,t.a*min(vE,1.4)))*t.a;gl_FragColor=vec4(c,a);}`});
  this.mesh=new THREE.Mesh(g,m);this.mesh.frustumCulled=false;this.mesh.renderOrder=15}
 // e: apoy sa loob ng usok
 add(x,y,z,o={}){const i=this.i++*16,a=this.a;if(this.i>=this.n)this.i=0;const c=o.c||[.75,.7,.8];a[i]=x;a[i+1]=y;a[i+2]=z;a[i+3]=U.uT.value+(o.d||0);a[i+4]=o.vx??rnd(-.4,.4);a[i+5]=o.vy??rnd(.2,.8);a[i+6]=o.vz??rnd(-.4,.4);a[i+7]=o.life||rnd(2,3.4);a[i+8]=c[0];a[i+9]=c[1];a[i+10]=c[2];a[i+11]=o.r||.3;a[i+12]=o.gr||1;a[i+13]=rnd();a[i+14]=o.a||.4;a[i+15]=o.e||0;this.dirty=1}
 flush(){if(this.dirty){this.b.needsUpdate=true;this.dirty=0}}
 clear(){for(let i=0;i<this.n;i++)this.a[i*16+3]=-99;this.dirty=1}}
/* papel, tsinelas, pera, takip ng kaldero: may bigat at talbog */
const _m=new THREE.Matrix4(),_q=new THREE.Quaternion(),_e=new THREE.Euler(),_p=new THREE.Vector3(),_s=new THREE.Vector3(),_c=new THREE.Color();
export class Bits{constructor(n,mat){this.n=n;this.L=[];this.m=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),mat,n);this.m.frustumCulled=false;this.m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);this.m.count=0;this.m.setColorAt(0,_c)}
 add(x,y,z,vx,vy,vz,s,c,life=5,o={}){if(this.L.length>=this.n)this.L.shift();this.L.push({x,y,z,vx,vy,vz,rx:rnd(TAU),ry:rnd(TAU),rz:rnd(TAU),w:rnd(4,14),s,c,life,flat:o.flat??1,ph:rnd(9)})}
 step(dt){let j=0;const L=this.L;for(let i=0;i<L.length;i++){const p=L[i];p.life-=dt;if(p.life<=0)continue;L[j++]=p;if(p.y>-.11||p.vy>0){const k=p.flat?2.2:.25;p.vx*=1-k*dt;p.vz*=1-k*dt;p.vy+=(-9.8-(p.flat?p.vy*3.2:0))*dt;if(p.flat)p.vx+=Math.sin(p.life*7+p.ph)*dt*3;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;p.rx+=p.w*dt;p.rz+=p.w*.6*dt;if(p.y<-.11){p.y=-.11;if(!p.flat&&p.vy<-1.5){p.vy*=-.4;p.vx*=.7;p.vz*=.7}else{p.vy=0;p.rx=0;p.rz=0}}}}
  L.length=j;for(let i=0;i<j;i++){const p=L[i];_m.compose(_p.set(p.x,p.y,p.z),_q.setFromEuler(_e.set(p.rx,p.ry,p.rz)),_s.set(p.s[0],p.s[1],p.s[2]).multiplyScalar(Math.min(1,p.life*2)));this.m.setMatrixAt(i,_m);this.m.setColorAt(i,_c.set(p.c))}this.m.count=j;this.m.instanceMatrix.needsUpdate=true;if(this.m.instanceColor)this.m.instanceColor.needsUpdate=true}}
