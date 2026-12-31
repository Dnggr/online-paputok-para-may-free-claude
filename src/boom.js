/* lahat ng klase ng putok */
import * as THREE from 'three';
import {Sparks,Smoke,Bits,C,FEST,U,TAU,rnd,pick,clamp,lerp,hex} from './fx.js';import {A} from './audio.js';import {textShape,dHeart,dTurtle,dOrange} from './data.js';import {std} from './world.js';
export const B={q:1,shake:0,white:0,L:new THREE.Color(0,0,0),lights:[],calm:matchMedia('(prefers-reduced-motion:reduce)').matches,after:null,map:0};
export function init(scene,hi){B.sp=new Sparks(hi?64000:30000);B.sm=new Smoke(hi?900:420);B.q=hi?1:.5;scene.add(B.sp.mesh,B.sp.mirror,B.sm.mesh);
 B.bits=new Bits(hi?700:320,std({color:'#fff',roughness:.7}));scene.add(B.bits.m);
 for(let i=0;i<3;i++){const l=new THREE.PointLight('#ffb060',0,60,1.6);l.userData={e:0,k:5};scene.add(l);B.lights.push(l)}
 B.rings=[];const rg=new THREE.PlaneGeometry(2,2);for(let i=0;i<6;i++){const m=new THREE.Mesh(rg,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,uniforms:{l:{value:1},c:{value:new THREE.Color()}},vertexShader:'varying vec2 v;void main(){v=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 v;uniform float l;uniform vec3 c;void main(){float r=length(v);float a=smoothstep(.62,.93,r)*smoothstep(1.,.95,r);gl_FragColor=vec4(c*a*pow(1.-l,1.5)*1.5,1.);}'}));m.visible=false;m.renderOrder=16;m.userData={t:9,d:1,R:1};scene.add(m);B.rings.push(m)}}
export const P=(x,y,z)=>({x,y,z});
export function light(p,c,e,k=5){const l=B.lights.reduce((a,b)=>a.userData.e<b.userData.e?a:b);if(l.userData.e>e)return;l.position.set(p.x,p.y,p.z);l.color.setRGB(c[0]*.7+.3,c[1]*.7+.2,c[2]*.7+.12);l.userData.e=e;l.userData.k=k}
export function sky(c,v){B.L.r=Math.min(1.35,B.L.r+c[0]*v);B.L.g=Math.min(1.35,B.L.g+c[1]*v);B.L.b=Math.min(1.35,B.L.b+c[2]*v)}
export const shake=v=>{B.shake=Math.max(B.shake,B.calm?v*.15:v)};
export function ring(p,R,c,d=.6,flat=true){const m=B.rings.find(r=>!r.visible);if(!m)return;m.visible=true;m.position.set(p.x,p.y,p.z);m.rotation.x=flat?-Math.PI/2:0;m.material.uniforms.c.value.setRGB(...c);Object.assign(m.userData,{t:0,d,R})}
export function step(dt){for(const l of B.lights){l.userData.e*=Math.exp(-dt*l.userData.k);l.intensity=l.userData.e*(1+rnd(-.12,.12))}B.L.multiplyScalar(Math.exp(-dt*3.2));B.shake*=Math.exp(-dt*3.6);B.white=Math.max(0,B.white-dt*4.2);
 for(const m of B.rings)if(m.visible){const u=m.userData;u.t+=dt/u.d;if(u.t>=1){m.visible=false;continue}m.scale.setScalar(u.R*(1-Math.pow(1-u.t,2.4))+.01);m.material.uniforms.l.value=u.t}
 B.bits.step(dt)}
const dir=()=>{const z=rnd(-1,1),a=rnd(TAU),r=Math.sqrt(1-z*z);return[r*Math.cos(a),z,r*Math.sin(a)]};
/* mga kislap mula sa isang punto */
export function spray(p,n,v,cols,o={}){n=Math.ceil(n*B.q);for(let i=0;i<n;i++){let d=o.d?null:dir(),s=v*rnd(.2,1);if(o.d){const q=dir(),w=o.w??.3;d=[o.d[0]+q[0]*w,o.d[1]+q[1]*w,o.d[2]+q[2]*w]}else if(o.up)d[1]=Math.abs(d[1])*o.up;B.sp.add(p.x+(o.j?rnd(-o.j,o.j):0),p.y+(o.j?rnd(-o.j,o.j):0),p.z,d[0]*s,d[1]*s,d[2]*s,rnd(.4,1)*(o.l||1),pick(cols),{s:o.s||.035,k:o.k||1.1,g:o.g??7,tr:o.tr??.07,m:o.m||0,b:o.b||2,c2:o.c2})}}
export function fire(p,s,n=10){for(let i=0;i<n;i++){const d=dir();B.sm.add(p.x+d[0]*s*.4,p.y+Math.abs(d[1])*s*.5,p.z+d[2]*s*.4,{vx:d[0]*s*2.2,vy:Math.abs(d[1])*s*2.4+.5*s,vz:d[2]*s*2.2,r:s*.45,gr:s*1.1,life:rnd(1,2.2),a:.7,e:rnd(1.2,2.6),c:[.3,.27,.3]})}}
export function dust(p,s,n=10,c=[.8,.74,.86],a=.35){for(let i=0;i<n;i++){const q=rnd(TAU);B.sm.add(p.x,p.y+.1,p.z,{vx:Math.cos(q)*s*rnd(1,3),vy:rnd(.1,.9)*s*.6,vz:Math.sin(q)*s*rnd(.6,2),r:s*.35,gr:s*1.2,life:rnd(2,4.5),a,c})}}
export function confetti(p,n,v,cols=['#d3222f','#f7eede','#f7c34b','#e6375a','#d9cfb8'],s=[.1,.012,.07]){for(let i=0;i<n*B.q;i++){const q=rnd(TAU);B.bits.add(p.x,p.y+.2,p.z,Math.cos(q)*rnd(v),rnd(.5,1.4)*v,Math.sin(q)*rnd(v),s.map(k=>k*rnd(.7,1.3)),pick(cols),rnd(4,8))}}
/* putok sa lupa: v = lakas */
export function bang(p,v=1,c=[C.gold,C.orange,C.white],o={}){B.sp.glow(p.x,p.y+.3,p.z,1.5*Math.sqrt(v),.16,C.white,3);B.sp.glow(p.x,p.y+.3,p.z,3.4*Math.sqrt(v),.5,c[1]||C.orange,.7);light(P(p.x,p.y+1.6,p.z+1.2),c[1]||c[0],62*Math.sqrt(v),4.2);sky(c[0],.22*v);
 spray(p,190*v+60,11*Math.sqrt(v)+3,c,{up:1,l:1.3,s:.04,tr:.09});spray(p,70*v,5,[C.white,C.cream],{up:1.2,l:.9,m:2,s:.05});fire(P(p.x,p.y+.3,p.z),.7*v+.2,(10*v+5)*lerp(.6,1,B.q));dust(p,.9*v,8*v+4);ring(P(p.x,p.y-.02,p.z),7*v,c[0],.55);if(!o.nc)confetti(p,46*v,5+v*2);shake(.32*v);if(!o.q)A.boom(clamp(v,.3,2.2))}
export function pop(p,v=.3,c=[C.gold,C.white]){B.sp.glow(p.x,p.y,p.z,v*3,.14,C.cream,3.5);spray(p,22,4,c,{l:.5,s:.028,tr:.05});if(rnd()<.35)B.sm.add(p.x,p.y,p.z,{r:.1,gr:.6,life:1.4,a:.3});light(P(p.x,p.y+.3,p.z+.5),C.gold,18*v+3,9);A.pop(rnd(.25,.5));shake(.035)}
/* putok sa langit */
export function burst(p,R=5,o={}){const c=o.c||pick(FEST),st=o.st||pick(['peony','peony','chrys','willow','crackle','strobe','ring','palm','pistil']),S=B.map?.42:1,n=Math.round((o.n||330)*B.q*clamp(R/6,.5,1.7)*(B.map?.4:1)),z=(B.map?.021:.075)*(o.s||1)*clamp(R/6,.7,1.6)*(B.map?2.2:1),g=B.map?.25:1.6,sp=B.sp;
 const em=(i,d,v,l,e)=>sp.add(p.x,p.y,p.z,d[0]*v,d[1]*v,d[2]*v,l,c[i%c.length],Object.assign({s:z,k:2.3,g,tr:.22,c2:c[(i+1)%c.length]},e));
 if(st==='ring'){const u=rnd(-.9,.9),w=rnd(-.9,.9),cu=Math.cos(u),su=Math.sin(u);for(let i=0;i<n*.5;i++){const a=i/(n*.5)*TAU,x=Math.cos(a),y=Math.sin(a);em(i,[x,y*cu+x*w*.3,y*su],R*2.3,rnd(1.3,1.7),{tr:.16,s:z*1.2})}for(let i=0;i<n*.3;i++)em(1,dir(),R*1.0,rnd(.9,1.3),{m:1})}
 else if(st==='palm'){const q=13+rnd(5)|0;for(let i=0;i<q;i++){const d=dir();d[1]=Math.abs(d[1])*.8+.1;for(let j=0;j<16*B.q+3;j++)em(0,d.map(v=>v+rnd(-.035,.035)),R*1.5*rnd(.78,1),rnd(1.7,2.5),{k:1.4,g:g*2.2,tr:.5,s:z*1.25,c2:C.orange})}}
 else for(let i=0;i<n;i++){const d=dir();
  if(st==='willow')em(i,d,R*1.35*rnd(.55,1),rnd(2.6,4),{k:1.15,g:g*1.5,tr:.75,s:z*.8,c2:C.orange});
  else if(st==='crackle')em(i,d,R*2.3*rnd(.4,1),rnd(1.1,2.1),{m:2});
  else if(st==='strobe')em(i,d,R*2.3*rnd(.45,1),rnd(1.8,3),{m:1,tr:.1,s:z*1.15});
  else if(st==='chrys')em(i,d,R*2.1*rnd(.93,1),rnd(1.5,2.2),{k:2,tr:.42});
  else if(st==='pistil')i%3?em(0,d,R*2.3*rnd(.93,1),rnd(1.3,1.9),{}):sp.add(p.x,p.y,p.z,d[0]*R*1.05,d[1]*R*1.05,d[2]*R*1.05,rnd(1.2,1.7),(c[1]),{s:z*1.2,k:2.3,g,tr:.14});
  else em(i,d,R*2.35*rnd(.86,1.04),rnd(1.2,1.9),{})}
 sp.glow(p.x,p.y,p.z,R*(B.map?.8:1.5),.55,c[0],B.map?.7:.75);sp.glow(p.x,p.y,p.z,R*.35,.16,C.white,3);sky(c[0],(o.sky??.26)*clamp(R/6,.4,1.6)*S);
 if(!B.map){if(rnd()<.7)for(let i=0;i<3;i++)B.sm.add(p.x+rnd(-R,R)*.3,p.y+rnd(-R,R)*.3,p.z-.5,{r:R*.2,gr:R*.55,life:3.4,a:.13,vx:0,vy:-.2});light(P(p.x*.6,p.y*.8,p.z+5),c[0],40*clamp(R/6,.5,2),3)}
 if(!o.q){A.boom((o.v||.55)*(B.map?.5:1));if(st==='crackle')A.crackle(24,1.4,.1)}}
/* hugis sa langit */
const PT={};
export function shape(p,R,key,w,draw,o={}){if(!PT[key]){const c=document.createElement('canvas');c.width=w;c.height=120;const g=c.getContext('2d',{willReadFrequently:true});g.translate(w/2,60);draw(g);const d=g.getImageData(0,0,w,120).data,L=[];for(let y=0;y<120;y+=2)for(let x=0;x<w;x+=2){const i=(y*w+x)*4;if(d[i+3]>140)L.push([(x-w/2)/60,(60-y)/60,hex(`rgb(${d[i]},${d[i+1]},${d[i+2]})`)])}PT[key]=L}
 const L=PT[key],n=(o.n||900)*Math.max(.6,B.q),k=3;for(let i=0;i<n;i++){const[a,b,c]=pick(L);B.sp.add(p.x,p.y,p.z,a*R*k,b*R*k+.6,rnd(-.4,.4),rnd(2.4,3.4)*(o.l||1),o.c||c,{k,g:.35,s:.085*(R/4)**.5,tr:.1,m:rnd()<.25?1:0,b:1.9})}
 B.sp.glow(p.x,p.y,p.z,R*2,.7,o.c||L[0][2],.8);sky(o.c||L[0][2],.6);A.boom(o.v||.9)}
export const heart=(p,R=4)=>shape(p,R,'heart',120,dHeart,{c:C.pink}),turtle=(p,R=4.5)=>shape(p,R,'turtle',120,dTurtle),orange=(p,R=4.5)=>shape(p,R,'orange',120,dOrange),words=(p,R,t,c='#ffbe3c',o={})=>shape(p,R,'w'+t,Math.round(50+t.length*52),textShape(t,c),{n:1500,l:1.3,...o});
/* kwitis: lilipad mula a hanggang b */
export const rockets=[];
export function rocket(a,b,o={}){return new Promise(r=>{rockets.push({a,b,t:0,d:o.d||1.1,wob:o.wob||0,c:o.c||C.gold,done:o.done,r,obj:o.obj,x:a.x,y:a.y,z:a.z,ph:rnd(9),big:o.big||1});if(!o.q)A.whistle(o.d||1.1,1,o.v||.045)})}
export function stepRockets(dt){for(let i=rockets.length-1;i>=0;i--){const r=rockets[i],o=[r.x,r.y,r.z];r.t=Math.min(1,r.t+dt/r.d);const e=1-Math.pow(1-r.t,1.8),w=r.wob*Math.sin(r.t*Math.PI),h=r.t*r.d*11+r.ph;r.x=lerp(r.a.x,r.b.x,e)+Math.cos(h)*w;r.y=lerp(r.a.y,r.b.y,e);r.z=lerp(r.a.z,r.b.z,e)+Math.sin(h)*w;const n=Math.ceil(5*B.q);
  for(let k=0;k<n;k++){const q=rnd();B.sp.add(lerp(o[0],r.x,q),lerp(o[1],r.y,q),lerp(o[2],r.z,q),rnd(-.5,.5),rnd(-2.6,-.4),rnd(-.5,.5),rnd(.3,.8),pick([r.c,C.cream,C.orange]),{s:.045*r.big,g:1.5,tr:.09})}B.sp.glow(r.x,r.y,r.z,.55*r.big,.07,C.cream,2.4);if(rnd()<.5)B.sm.add(r.x,r.y,r.z,{r:.12,gr:.7,life:1.8,a:.2,vx:0,vz:0,vy:-.3});
  if(r.obj){r.obj.position.set(r.x-r.a.x,r.y-r.a.y,r.z-r.a.z);const dx=r.x-o[0],dy=r.y-o[1]||.001;r.obj.rotation.z=-Math.atan2(dx,dy)*.7}
  if(r.t>=1){rockets.splice(i,1);if(r.obj)r.obj.visible=false;r.done&&r.done(P(r.x,r.y,r.z));r.r()}}}
export const shell=(x,z,X,Y,Z,R,o={})=>rocket(P(x,o.y0??.4,z),P(X,Y,Z),{d:o.d||rnd(.9,1.35),q:o.sil,big:o.big,done:p=>{burst(p,R,o);if(o.also)o.also(p)}});
