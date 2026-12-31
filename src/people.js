import * as THREE from 'three';
import {rnd,pick,clamp,lerp,TAU,U} from './fx.js';import {SAY} from './data.js';
const Q=new THREE.Quaternion(),Q2=new THREE.Quaternion(),E=new THREE.Euler(),D=Math.PI/180;
// lahat ng anggulo: galing sa tindig na nakababa ang braso. x: yuko/liko pasulong, z: pataas ang braso
const POSE={
 idle:{upperarm01_L:[0,0,6],upperarm01_R:[0,0,-6],lowerarm01_L:[-18,0,0],lowerarm01_R:[-18,0,0]},
 akimbo:{upperarm01_L:[18,0,38],upperarm01_R:[18,0,-38],lowerarm01_L:[-30,0,-78],lowerarm01_R:[-30,0,78],spine03:[-5,0,0]},
 ears:{clavicle_L:[0,0,12],clavicle_R:[0,0,-12],upperarm01_L:[-12,0,112],upperarm01_R:[-12,0,-112],lowerarm01_L:[-14,0,118],lowerarm01_R:[-14,0,-118],spine03:[14,0,0],spine01:[8,0,0],head:[14,0,0],upperleg01_L:[-22,0,0],upperleg01_R:[-22,0,0],lowerleg01_L:[40,0,0],lowerleg01_R:[40,0,0],foot_L:[-18,0,0],foot_R:[-18,0,0],y:-.075},
 cheer:{clavicle_L:[0,0,18],clavicle_R:[0,0,-18],upperarm01_L:[-8,0,140],upperarm01_R:[-8,0,-140],lowerarm01_L:[-10,0,22],lowerarm01_R:[-10,0,-22],head:[-14,0,0],spine01:[-5,0,0]},
 watch:{head:[-26,0,0],neck01:[-8,0,0],spine01:[-4,0,0],upperarm01_L:[0,0,6],upperarm01_R:[0,0,-6],lowerarm01_L:[-10,0,0],lowerarm01_R:[-10,0,0]},
 phone:{upperarm01_R:[-52,0,-10],lowerarm01_R:[-62,0,14],upperarm01_L:[0,0,6],lowerarm01_L:[-18,0,0],head:[4,0,0]},
 light:{upperarm01_R:[-62,0,14],lowerarm01_R:[-14,0,0],upperarm01_L:[-10,0,30],lowerarm01_L:[-60,0,0],spine03:[24,0,0],spine01:[10,0,0],head:[-16,0,0],upperleg01_L:[-52,0,0],upperleg01_R:[-38,0,0],lowerleg01_L:[74,0,0],lowerleg01_R:[66,0,0],foot_L:[-22,0,0],foot_R:[-28,0,0],y:-.2},
 point:{upperarm01_R:[-80,0,-22],lowerarm01_R:[-6,0,0],upperarm01_L:[18,0,38],lowerarm01_L:[-30,0,-78],head:[-6,0,0]},
 run:{spine03:[13,0,0],head:[-6,0,0],lowerarm01_L:[-92,0,0],lowerarm01_R:[-92,0,0]}};
const BN=['spine05','spine03','spine01','neck01','head','jaw','clavicle_L','clavicle_R','upperarm01_L','upperarm01_R','lowerarm01_L','lowerarm01_R','upperleg01_L','upperleg01_R','lowerleg01_L','lowerleg01_R','foot_L','foot_R'];
export class Tao{
 constructor(r,phone){Object.assign(this,r);this.dog=r.n==='aspin';this.x=this.z=0;this.yaw=0;this.tyaw=0;this.mode='idle';this.y=0;this.vy=0;this.ph=rnd(9);this.sp=0;this.path=null;this.c={};this.y0=0;this.mouth=0;this.look=0;this.def='idle';this.kid=/bata/.test(r.n);
  if(!this.dog){for(const k of BN)this.c[k]=[0,0,0];const B=this.B;// ibaba ang braso, tapos iyon ang bagong pahinga
   this.raw(  'upperarm01_L',0,0,-41);this.raw('upperarm01_R',0,0,41);this.raw('upperleg01_L',0,0,-6);this.raw('upperleg01_R',0,0,6);this.raw('foot_L',0,0,5);this.raw('foot_R',0,0,-5);
   this.g.updateMatrixWorld(true);for(const k in B){const b=B[k];b.q.copy(b.b.quaternion);b.b.parent.getWorldQuaternion(b.pw)}
   if(phone){const h=new THREE.Group();h.add(phone);phone.position.set(0,0,0);h.scale.setScalar(.55);h.position.set(.02,.11,.03);h.rotation.set(.3,0,0);B.wrist_R.b.add(h)}}}
 raw(k,x,y,z){const b=this.B[k];if(!b)return;Q.setFromEuler(E.set(x*D,y*D,z*D));Q2.copy(b.pw).invert().multiply(Q).multiply(b.pw).multiply(b.q);b.b.quaternion.copy(Q2)}
 put(x,z,yaw=0){this.x=this.hx=x;this.z=this.hz=z;this.yaw=this.tyaw=this.hyaw=yaw;this.path=null;this.mode=this.def;return this}
 go(x,z,sp=1.4,then){this.path={x,z,sp,then}}
 home(sp=3){this.go(this.hx,this.hz,sp,()=>{this.tyaw=this.hyaw;this.mode=this.def})}
 set(m){if(this.mode!==m)this.mode=m}
 jump(v=1){if(this.y<=0&&this.n!=='lolo')this.vy=rnd(1.9,2.8)*v}
 step(dt){const T=U.uT.value;let sp=0;
  if(this.path){const p=this.path,dx=p.x-this.x,dz=p.z-this.z,d=Math.hypot(dx,dz),s=p.sp*dt;if(d<=s){this.x=p.x;this.z=p.z;this.path=null;p.then&&p.then()}else{this.x+=dx/d*s;this.z+=dz/d*s;this.tyaw=Math.atan2(dx,dz);sp=p.sp}}
  this.sp=lerp(this.sp,sp,1-Math.exp(-dt*12));let dy=this.tyaw-this.yaw;dy=Math.atan2(Math.sin(dy),Math.cos(dy));this.yaw+=dy*(1-Math.exp(-dt*9));
  this.vy-=9.8*dt;this.y=Math.max(0,this.y+this.vy*dt);if(this.y<=0&&this.vy<0){this.vy=0;if(this.mode==='cheer'&&rnd()<dt*7)this.jump(this.kid?1:.7)}
  const g=this.g;g.position.set(this.x,this.floor()+this.y,this.z);g.rotation.y=this.yaw;
  if(this.dog)return this.dogStep(dt,T);
  const P=this.sp>2.2?POSE.run:POSE[this.mode]||POSE.idle,k=1-Math.exp(-dt*(this.mode==='ears'||this.sp>2?13:7)),w=this.ph,br=Math.sin(T*1.7+w);
  for(const n of BN){const c=this.c[n],t=P[n];for(let i=0;i<3;i++)c[i]+=((t?t[i]:0)-c[i])*k}
  this.y0+=((P.y||0)-this.y0)*k;g.position.y+=this.y0*(this.kid?.7:1);
  const ch=this.mode==='cheer'&&this.sp<2?1:0,run=clamp((this.sp-2.2)/2,0,1),wk=clamp(this.sp/1.2,0,1)*(1-run),A=run*46+wk*24,f=(run?13:0)+(1-run)*7.5,s=Math.sin(T*f+w),co=Math.cos(T*f+w),sh=this.mode==='ears'?Math.sin(T*41+w)*1.6:0,air=this.y>.02?1:0;
  const add={upperleg01_L:[-s*A-air*18,0,0],upperleg01_R:[s*A-air*8,0,0],lowerleg01_L:[Math.max(0,-co)*A*1.7+air*36,0,0],lowerleg01_R:[Math.max(0,co)*A*1.7+air*30,0,0],upperarm01_L:[s*A*.9,0,ch*Math.sin(T*9+w)*14],upperarm01_R:[-s*A*.9,0,ch*Math.sin(T*9+w+1.5)*14],
   spine01:[br*1.1,ch*Math.sin(T*4+w)*7,sh],spine05:[0,0,ch*Math.sin(T*4.5+w)*4+br*.5],head:[br*1.5+sh,(this.look+Math.sin(T*.6+w)*9*(this.mode==='idle'?1:.2)),ch*Math.sin(T*5+w)*7],jaw:[this.mouth*17,0,0]};
  this.mouth=lerp(this.mouth,T<(this.talk||0)?.5+.5*Math.sin(T*19):ch?.6:this.mode==='ears'?.15:0,.35);
  for(const n of BN){const c=this.c[n],a=add[n];this.raw(n,c[0]+(a?a[0]:0),c[1]+(a?a[1]:0),c[2]+(a?a[2]:0))}
  if(run||wk)g.position.y+=Math.abs(co)*(.05*run+.02*wk)}
 floor(){return this.z<2.04?0:-.14}
 dogStep(dt,T){const s=this.sp,f=T*(s>2?20:9)+this.ph,A=clamp(s/3,0,1)*.9,hide=this.mode==='ears';this.legs.forEach((l,i)=>{l.rotation.z=Math.sin(f+(i%2?Math.PI:0)+(i>1?1:0))*A;l.scale.y=lerp(l.scale.y,hide?l.userData.sy*.55:l.userData.sy,.2)});this.tail.rotation.x=Math.sin(T*(hide?30:13))*(hide?.1:.5);this.tail.rotation.z=hide?1.7:0;this.head.rotation.z=(hide?-.35:Math.sin(T*1.3)*.09)+(T<(this.talk||0)?Math.abs(Math.sin(T*13))*.35:0);this.g.rotation.y-=Math.PI/2;this.g.position.y-=hide?.09:0}
 say(key){return pick(SAY[this.n][key])}}
