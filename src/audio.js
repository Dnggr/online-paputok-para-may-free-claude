/* tunog: lahat synthesized, walang file */
const rnd=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t;
export const A={on:true,
 init(){ if(this.c){this.c.resume();return}
  const C=window.AudioContext||window.webkitAudioContext; if(!C)return;
  const c=this.c=new C(), sr=c.sampleRate;
  this.m=c.createGain(); this.m.gain.value=this.on?.85:0;
  const k=c.createDynamicsCompressor(); k.threshold.value=-14;k.ratio.value=8;k.attack.value=.002;k.release.value=.22;
  this.m.connect(k);k.connect(c.destination);
  const nb=this.nb=c.createBuffer(1,sr*2,sr),d=nb.getChannelData(0); for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
  const ir=c.createBuffer(2,sr*2.6,sr); for(let ch=0;ch<2;ch++){const q=ir.getChannelData(ch);let lp=0;for(let i=0;i<q.length;i++){const t=i/q.length;lp+=(Math.random()*2-1-lp)*lerp(.5,.06,t);q[i]=lp*Math.pow(1-t,3)*1.6}}
  this.v=c.createConvolver();this.v.buffer=ir;const vg=c.createGain();vg.gain.value=.8;this.v.connect(vg);vg.connect(this.m)},
 set(on){this.on=on;if(this.c)this.m.gain.setTargetAtTime(on?.85:0,this.c.currentTime,.02)},
 ok(){return this.c&&this.on&&this.c.state==='running'},
 noise(t,dur,type,f0,f1,g,q=.7,wet=0,att=.002){const c=this.c,s=c.createBufferSource(),f=c.createBiquadFilter(),a=c.createGain();
  s.buffer=this.nb;s.loop=true;f.type=type;f.Q.value=q;f.frequency.setValueAtTime(f0,t);f.frequency.exponentialRampToValueAtTime(Math.max(20,f1),t+dur);
  a.gain.setValueAtTime(.0001,t);a.gain.exponentialRampToValueAtTime(g,t+att);a.gain.exponentialRampToValueAtTime(.0001,t+dur);
  s.connect(f);f.connect(a);a.connect(this.m);if(wet){const w=c.createGain();w.gain.value=wet;a.connect(w);w.connect(this.v)}
  s.start(t,Math.random());s.stop(t+dur+.05)},
 tone(t,dur,type,f0,f1,g,att=.004,wet=0){const c=this.c,o=c.createOscillator(),a=c.createGain();o.type=type;
  o.frequency.setValueAtTime(f0,t);o.frequency.exponentialRampToValueAtTime(Math.max(15,f1),t+dur);
  a.gain.setValueAtTime(.0001,t);a.gain.exponentialRampToValueAtTime(g,t+att);a.gain.exponentialRampToValueAtTime(.0001,t+dur);
  o.connect(a);a.connect(this.m);if(wet){const w=c.createGain();w.gain.value=wet;a.connect(w);w.connect(this.v)}o.start(t);o.stop(t+dur+.05);return o},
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
  lp.connect(a);a.connect(this.m);const w=c.createGain();w.gain.value=.4;a.connect(w);w.connect(this.v)},
 lang(){ /* Auld Lang Syne, torotot arrangement */
  if(!this.ok())return;const q=.43,G4=392,A4=440,C=523.25,D=587.33,E=659.25,G=784,H=880;let t=this.c.currentTime+.2;
  for(const[f,b]of[[G4,1],[C,1.5],[C,.5],[C,1],[E,1],[D,1.5],[C,.5],[D,1],[E,1],[C,1.5],[C,.5],[E,1],[G,1],[H,3],[H,1],[G,1.5],[E,.5],[E,1],[C,1],[D,1.5],[C,.5],[D,1],[E,1],[C,1.5],[A4,.5],[A4,1],[G4,1],[C,3.4]]){this.toot(f,t,b*q*.97,.085);t+=b*q}},
 torotot(){if(this.ok())this.toot(rnd(290,420),this.c.currentTime,rnd(.4,.9),.05)},
 karaoke(){if(!this.ok())return;const n=[523,587,659,523,784,740,622];n.forEach((f,i)=>this.toot(f*rnd(.94,1.05),this.c.currentTime+i*.2,.2,.07))}
};

