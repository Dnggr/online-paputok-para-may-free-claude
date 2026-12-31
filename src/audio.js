/* tunog: lahat synthesized, walang file */
const rnd=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t;
const hiss=c=>{const n=c.sampleRate*2,b=c.createBuffer(1,n,c.sampleRate),d=b.getChannelData(0);for(let i=0;i<n;i++)d[i]=Math.random()*2-1;return b};
export const A={on:true,low:false,
 init(){ if(this.c){this.c.resume();return}
  const C=window.AudioContext||window.webkitAudioContext; if(!C)return;
  let c;try{c=new C({latencyHint:this.low?.12:'balanced'})}catch(e){c=new C()}this.c=c;
  this.m=c.createGain(); this.m.gain.value=this.on?.85:0;
  const k=c.createDynamicsCompressor(); k.threshold.value=-14;k.ratio.value=8;k.attack.value=.002;k.release.value=.22;
  this.m.connect(k);k.connect(c.destination);this.nb=hiss(c)},
 set(on){this.on=on;if(this.c)this.m.gain.setTargetAtTime(on?.85:0,this.c.currentTime,.02)},
 ok(){return this.c&&this.on&&this.c.state==='running'},
 noise(t,dur,type,f0,f1,g,q=.7,wet=0,att=.002){const c=this.c,s=c.createBufferSource(),f=c.createBiquadFilter(),a=c.createGain();
  s.buffer=this.nb;s.loop=true;f.type=type;f.Q.value=q;f.frequency.setValueAtTime(f0,t);f.frequency.exponentialRampToValueAtTime(Math.max(20,f1),t+dur);
  a.gain.setValueAtTime(.0001,t);a.gain.exponentialRampToValueAtTime(g,t+att);a.gain.exponentialRampToValueAtTime(.0001,t+dur);
  s.connect(f);f.connect(a);a.connect(this.m);if(wet&&this.v){const w=c.createGain();w.gain.value=wet;a.connect(w);w.connect(this.v)}
  s.start(t,Math.random());s.stop(t+dur+.05)},
 tone(t,dur,type,f0,f1,g,att=.004,wet=0){const c=this.c,o=c.createOscillator(),a=c.createGain();o.type=type;
  o.frequency.setValueAtTime(f0,t);o.frequency.exponentialRampToValueAtTime(Math.max(15,f1),t+dur);
  a.gain.setValueAtTime(.0001,t);a.gain.exponentialRampToValueAtTime(g,t+att);a.gain.exponentialRampToValueAtTime(.0001,t+dur);
  o.connect(a);a.connect(this.m);if(wet&&this.v){const w=c.createGain();w.gain.value=wet;a.connect(w);w.connect(this.v)}o.start(t);o.stop(t+dur+.05);return o},
 flint(){if(!this.ok())return;const t=this.c.currentTime;this.noise(t,.07,'highpass',3200,5200,.5);this.noise(t+.07,.05,'highpass',4200,6000,.35);this.noise(t+.1,.35,'lowpass',700,260,.22,.7,0,.05)},
 fuse(dur){if(!this.ok())return;const t=this.c.currentTime;this.stopFuse();const c=this.c,s=c.createBufferSource(),f=c.createBiquadFilter(),a=c.createGain();
  s.buffer=this.nb;s.loop=true;f.type='bandpass';f.frequency.value=5200;f.Q.value=.8;a.gain.value=.11;s.connect(f);f.connect(a);a.connect(this.m);s.start(t);this.fz={s,a}},
 stopFuse(){if(this.fz){const{s,a}=this.fz;a.gain.setTargetAtTime(0,this.c.currentTime,.02);s.stop(this.c.currentTime+.15);this.fz=null}},
 whistle(dur=.8,up=1,g=.1){if(!this.ok())return;const t=this.c.currentTime;const o=this.tone(t,dur,'sine',up?700:2400,up?2600:600,g,.05,.5);
  const l=this.c.createOscillator(),lg=this.c.createGain();l.frequency.value=19;lg.gain.value=60;l.connect(lg);lg.connect(o.frequency);l.start(t);l.stop(t+dur);
  this.noise(t,dur,'bandpass',900,3200,g*1.3,.6,.2,.05)},
 boom(v=1,d=0){if(!this.ok())return;const t=this.c.currentTime+d;
  this.noise(t,.35+v*1.0,'lowpass',2600+v*900,70,clamp(.55*v+.15,.1,1.5),.4,.55);
  this.tone(t,.25+v*.65,'sine',120+40/v,30,clamp(.7*v,.1,1.6),.003,.2);
  this.noise(t,.05,'highpass',2400,1500,.4*Math.min(1,v))},
 pop(v=.5,d=0){if(!this.ok())return;const t=this.c.currentTime+d;this.noise(t,.09,'bandpass',rnd(900,2300),400,v,.6,.35);this.tone(t,.08,'triangle',260,70,v*.6)},
 crackle(n=26,dur=1.2,g=.16){if(!this.ok())return;for(let i=0;i<n;i++)this.noise(this.c.currentTime+rnd(dur),.03,'highpass',rnd(2500,7000),2500,rnd(g*.3,g),1,.3)},
 knock(){if(!this.ok())return;const t=this.c.currentTime;for(const d of[0,.2,.4]){this.tone(t+d,.09,'triangle',210,120,.8);this.noise(t+d,.05,'lowpass',900,300,.4)}},
 thud(){if(!this.ok())return;const t=this.c.currentTime;this.tone(t,.9,'sine',90,24,1.5);this.noise(t,.7,'lowpass',600,50,1,.5,.6)},
 beep(f){if(!this.ok())return;this.tone(this.c.currentTime,.16,'square',f,f,.1,.004,.5)},
 dog(d=0){if(!this.ok())return;const t=this.c.currentTime+d;for(let i=0;i<2;i++){const f=rnd(380,520);this.tone(t+i*.24,.13,'sawtooth',f*1.5,f*.7,.09,.012,.8);this.noise(t+i*.24,.1,'bandpass',1100,600,.12,1.5,.5)}},
 alarm(dur=3.5){if(!this.ok())return;const t=this.c.currentTime;for(let i=0;i<dur/.32;i++)this.tone(t+i*.32,.3,'square',i%2?740:980,i%2?740:980,.035,.01,.7);
  for(let i=0;i<dur/.5;i++)this.tone(t+.2+i*.5,.42,'sawtooth',500,1300,.022,.02,.7)},
 rumble(dur){if(!this.ok())return;this.noise(this.c.currentTime,dur,'lowpass',160,60,1.3,.5,.3,.4)},
 siren(dur){if(!this.ok())return;const t=this.c.currentTime,o=this.tone(t,dur,'sawtooth',90,340,.09,dur*.6,.5)},
 cheer(dur=2){if(!this.ok())return;const t=this.c.currentTime;for(let i=0;i<9;i++)this.noise(t+rnd(.25),dur*rnd(.6,1),'bandpass',rnd(600,1100),rnd(800,1700),.13,rnd(3,7),.5,.18)},
 toot(f,t,dur,g=.1){const c=this.c,a=c.createGain(),lp=c.createBiquadFilter();lp.type='lowpass';lp.frequency.value=2300;lp.Q.value=2;
  a.gain.setValueAtTime(.0001,t);a.gain.linearRampToValueAtTime(g,t+.03);a.gain.setValueAtTime(g,t+dur*.75);a.gain.linearRampToValueAtTime(.0001,t+dur*.97);
  for(const k of[1,1.012,.5]){const o=c.createOscillator();o.type=k===.5?'triangle':'sawtooth';o.frequency.setValueAtTime(f*k*.93,t);o.frequency.exponentialRampToValueAtTime(f*k,t+.05);o.connect(lp);o.start(t);o.stop(t+dur)}
  lp.connect(a);a.connect(this.m);if(this.v){const w=c.createGain();w.gain.value=.4;a.connect(w);w.connect(this.v)}},
 lang(){ /* Auld Lang Syne, torotot arrangement */
  if(!this.ok())return;const q=.43,G4=392,A4=440,C=523.25,D=587.33,E=659.25,G=784,H=880;let t=this.c.currentTime+.2;
  for(const[f,b]of[[G4,1],[C,1.5],[C,.5],[C,1],[E,1],[D,1.5],[C,.5],[D,1],[E,1],[C,1.5],[C,.5],[E,1],[G,1],[H,3],[H,1],[G,1.5],[E,.5],[E,1],[C,1],[D,1.5],[C,.5],[D,1],[E,1],[C,1.5],[A4,.5],[A4,1],[G4,1],[C,3.4]]){this.toot(f,t,b*q*.97,.085);t+=b*q}},
 torotot(){if(this.ok())this.toot(rnd(290,420),this.c.currentTime,rnd(.4,.9),.05)},
 karaoke(){if(!this.ok())return;const n=[523,587,659,523,784,740,622];n.forEach((f,i)=>this.toot(f*rnd(.94,1.05),this.c.currentTime+i*.2,.2,.07))}
};
/* Nire-record muna ang bawat tunog (kasama ang alingawngaw), tapos pinapatugtog na lang.
   Dati, bawat putok ay siyam na node at may convolver na walang tigil: iyon ang pumuputol ng tunog sa mahinang phone. */
const S={},V=[];let last=0;
const syn={};for(const k of['boom','pop','crackle','whistle','cheer','thud','knock','dog','alarm','karaoke','lang'])syn[k]=A[k];
const OC=window.OfflineAudioContext||window.webkitOfflineAudioContext;
async function rec(key,dur,fn,sr,ch){const mk=r=>new OC(ch,Math.ceil(dur*r),r);let c;try{c=mk(sr)}catch(e){c=mk(44100)}
 const o=Object.create(A);Object.assign(o,syn,{c,ok:()=>true,m:c.createGain(),v:c.createConvolver(),nb:hiss(c)});o.m.connect(c.destination);
 const n=c.sampleRate*(A.low?1.5:2.6)|0,ir=c.createBuffer(ch,n,c.sampleRate);for(let h=0;h<ch;h++){const q=ir.getChannelData(h);let lp=0;for(let i=0;i<n;i++){const t=i/n;lp+=(Math.random()*2-1-lp)*lerp(.5,.06,t);q[i]=lp*Math.pow(1-t,3)*1.6}}
 o.v.buffer=ir;const g=c.createGain();g.gain.value=.8;o.v.connect(g);g.connect(o.m);fn(o);
 const b=await new Promise((ok,no)=>{c.oncomplete=e=>ok(e.renderedBuffer);const p=c.startRendering();p&&p.catch&&p.catch(no)});(S[key]=S[key]||[]).push(b)}
const BV=[.4,.75,1.3,2.2];
A.bake=async()=>{if(!OC||A.baked)return;A.baked=1;const sr=A.low?24000:44100,ch=A.low?1:2,R=(k,d,f)=>rec(k,d,f,sr,ch).then(()=>new Promise(r=>setTimeout(r,A.low?30:0)));
 try{for(const i of[1,0,2,3])await R('boom'+i,1.6+BV[i]*.8,o=>o.boom(BV[i]));for(let i=0;i<3;i++)await R('pop',.8,o=>o.pop(.5));await R('whistle1',1.7,o=>o.whistle(1.2,1,.1));await R('crackle',2.2,o=>o.crackle(26,1.4,.16));
  await R('knock',1.2,o=>o.knock());await R('thud',1.9,o=>o.thud());await R('dog',1.3,o=>o.dog());await R('cheer',3.6,o=>o.cheer(3));await R('whistle0',2.2,o=>o.whistle(1.6,0,.1));
  for(const i of[1,0])await R('boom'+i,1.6+BV[i]*.8,o=>o.boom(BV[i]));await R('crackle',2.2,o=>o.crackle(26,1.4,.16));await R('alarm',4.8,o=>o.alarm(4));await R('karaoke',2.4,o=>o.karaoke());await R('lang',19.5,o=>o.lang())}catch(e){console.warn('tunog',e)}A.done=1};
// p: 0 puwedeng laktawan kapag siksikan, 1 mahalaga
function play(key,g=1,o={}){const L=S[key];if(!L)return false;const c=A.c,t=c.currentTime,max=A.low?9:22;for(let i=V.length-1;i>=0;i--)if(V[i].e<t)V.splice(i,1);
 if(V.length>=max){if(!o.p)return true;let q=0;for(let i=1;i<V.length;i++)if(V[i].g*(V[i].e-t)<V[q].g*(V[q].e-t))q=i;const v=V.splice(q,1)[0];v.a.gain.setTargetAtTime(0,t,.015);v.s.stop(t+.08)}
 const b=pick(L),s=c.createBufferSource(),a=c.createGain(),r=o.r||1,at=t+(o.d||0),len=Math.min(b.duration/r,o.len||1e9);s.buffer=b;s.playbackRate.value=r;a.gain.value=g;if(o.len)a.gain.setTargetAtTime(0,at+o.len-.12,.04);s.connect(a);a.connect(A.m);s.start(at);s.stop(at+len);s.onended=()=>{s.disconnect();a.disconnect()};V.push({s,a,g,e:at+len});return true}
Object.assign(A,{voices:()=>V.length,
 boom(v=1,d=0){if(!A.ok())return;const t=A.c.currentTime+d;if(v<1&&Math.abs(t-last)<(A.low?.07:.03))return;last=t;let i=0;while(i<3&&v>BV[i]*1.3)i++;if(!play('boom'+i,clamp(v/BV[i],.4,1.3),{r:rnd(.92,1.08),d,p:v>.5?1:0}))syn.boom.call(A,v,d)},
 pop(v=.5,d=0){if(A.ok()&&!play('pop',v*2,{r:rnd(.8,1.3),d}))syn.pop.call(A,v,d)},
 crackle(n=26,dur=1.2,g=.16){if(!A.ok())return;if(!S.crackle)return syn.crackle.call(A,Math.min(n,8),dur,g);for(let i=0;i<Math.max(1,Math.round(dur/1.5));i++)play('crackle',g/.16*(n>50?1.3:1),{r:rnd(.9,1.12),d:i*1.2})},
 whistle(dur=.8,up=1,g=.1){if(A.ok()&&!play('whistle'+(up?1:0),g/.1,{r:clamp((up?1.2:1.6)/dur,.6,2)}))syn.whistle.call(A,dur,up,g)},
 cheer(){if(A.ok())play('cheer',1,{r:rnd(.95,1.05),p:1})},
 alarm(dur=3.5){if(A.ok()&&!play('alarm',1,{len:dur,p:1}))syn.alarm.call(A,dur)},
 dog(d=0){if(A.ok()&&!play('dog',1,{r:rnd(.9,1.12),d,p:1}))syn.dog.call(A,d)}});
for(const k of['knock','thud','karaoke','lang'])A[k]=()=>{if(A.ok()&&!play(k,1,{p:1}))syn[k].call(A)};
