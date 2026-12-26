// A 1080x1920 reel from a finished post, code only (camera, steam, flame, text and tiles move; people stay still).
// 1) LAYERS=1 node auto/build_slides.js DIR/post.json DIR/layers   (each slide has reel:{sec, at:[x,y] of the food, flame:[x,y], steam})
// 2) node auto/build_reel.js DIR out_dir [part parts]  -> numbered JPEG frames, 30 per second   3) ffmpeg joins them with sound
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [,,dir,out,part='0',parts='1']=process.argv,post=JSON.parse(fs.readFileSync(path.join(dir,'post.json'))),FPS=30,L=path.join(dir,'layers');
const LIBS=[path.join(__dirname,'assets'),path.join(__dirname,'../drafts/assets')].filter(d=>fs.existsSync(path.join(d,'assets.json'))).map(d=>[d,JSON.parse(fs.readFileSync(path.join(d,'assets.json')))]);
const pic=n=>{const l=LIBS.find(l=>l[1][n]);return l?path.join(l[0],l[1][n].file):path.join(dir,n)};
const url=(f,t)=>`data:image/${t};base64,${fs.readFileSync(f).toString('base64')}`;
const S=post.slides.map((s,i)=>({...s.reel,band:s.band?url(pic(s.band),'jpeg'):0,bw:s.bw||860,img:s.image?url(pic(s.image),'jpeg'):0,
 layers:fs.readdirSync(L).filter(f=>f.startsWith(`${i+1}_`)).map(f=>[f.replace(/^\d+_|\.png$/g,''),url(path.join(L,f),'png')]).sort((a,b)=>a[0].localeCompare(b[0],0,{numeric:true}))}));
const CT=url(path.join(dir,'counter.jpg'),'jpeg'); // plain counter under the picture, so nothing is mirrored there
let t0=0;for(const s of S){s.t0=t0;t0+=s.sec}
const page=`<style>*{margin:0}body{width:1080px;height:1920px;overflow:hidden;background:#120905;position:relative}
.sc{position:absolute;inset:0;overflow:hidden;visibility:hidden}.cam{position:absolute;left:0;top:250px;width:1080px;height:1350px}
.cam img{position:absolute;left:0;width:1080px;height:1350px;object-fit:cover;filter:brightness(${post.bright||1.08}) contrast(.98) saturate(1.06)}
.cam .ctr{top:1240px;height:470px;-webkit-mask:linear-gradient(#0000 0,#000 24%);mask:linear-gradient(#0000 0,#000 24%)}
.l{position:absolute;left:0;top:250px;width:1080px;height:1350px}.g{position:absolute;inset:0;background:linear-gradient(#000e 0,#000b 6%,#0006 15%,#0002 27%,#0000 38%,#0000 74%,#0009 92%,#000c 100%)}
.dark{position:absolute;inset:0;background:radial-gradient(120% 70% at 50% 40%,#5b3419 0,#2c190d 55%,#150b06 100%)}
.band{position:absolute;right:0;top:0;-webkit-mask:linear-gradient(90deg,#0000 0,#000 45%),linear-gradient(#0000 0,#000 22%,#000 90%,#0000 100%);-webkit-mask-composite:source-in;mask-composite:intersect}
canvas{position:absolute;left:0;top:0}</style>`+S.map((s,i)=>`<div class="sc" id="s${i}">${s.img?`<div class="cam">${[-1350,0].map(y=>`<img src="${s.img}" style="top:${y}px;${y?'transform:scaleY(-1)':''}">`).join('')}<img class="ctr" src="${CT}"><canvas width="1080" height="1350"></canvas></div><div class="g"></div>`:`<div class="dark"></div><div class="l"><img class="band" style="width:${s.bw}px;top:auto;bottom:0" src="${s.band}"></div>`}${s.layers.map(l=>`<img class="l y" data-n="${l[0]}" src="${l[1]}">`).join('')}</div>`).join('');
const seek=(t,S)=>{ // runs in the page: draws the reel at second t
 const cl=x=>Math.max(0,Math.min(1,x)),out=x=>1-Math.pow(1-cl(x),3),back=x=>{x=cl(x);const c=1.6;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)},rnd=n=>{const v=Math.sin(n*127.1)*43758.5453;return v-Math.floor(v)};
 const TR=.34;let c=S.length-1;while(c&&t<S[c].t0)c--;
 S.forEach((s,i)=>{const e=document.getElementById('s'+i),u=t-s.t0,on=i==c||(i==c-1&&t-S[c].t0<TR);e.style.visibility=on?'visible':'hidden';if(!on)return;
  if(i==c){const k=i?out(u/TR):1;e.style.zIndex=2;e.style.transform=`translateX(${(1-k)*1080}px)`}else{const k=out((t-S[c].t0)/TR);e.style.zIndex=1;e.style.transform=`translateX(${-k*320}px)`}
  const cam=e.querySelector('.cam');if(cam){const p=cl(u/s.sec),q0=p*p*(3-2*p),z=1.0+.055*(i%2?1-q0:q0);cam.style.transformOrigin='880px 760px';cam.style.transform=`scale(${z})`;
   const cv=cam.querySelector('canvas'),x=cv.getContext('2d');x.clearRect(0,0,1080,1350);x.globalCompositeOperation='screen';
   if(s.flame){const f=.30+.14*Math.sin(t*23)+.10*Math.sin(t*37+1),g=x.createRadialGradient(s.flame[0],s.flame[1],4,s.flame[0],s.flame[1],150);g.addColorStop(0,`rgba(70,140,255,${f})`);g.addColorStop(1,'rgba(30,80,255,0)');x.save();x.translate(0,s.flame[1]*.6);x.scale(1,.4);x.fillStyle=g;x.fillRect(s.flame[0]-160,s.flame[1]-160,320,320);x.restore()}
   if(s.steam)for(let k=0;k<26;k++){const life=2.2+rnd(k)*1.2,q=((t+20+rnd(k+50)*life)%life)/life,big=s.steam>1.2,h=big?520:360,r=(big?26:46)+q*(big?90:120),X=s.at[0]+(rnd(k+9)-.5)*(big?20:230)+Math.sin(q*5+k)*(18+q*50),Y=s.at[1]-30-q*h,al=Math.sin(Math.PI*q)*.115*s.steam,g=x.createRadialGradient(X,Y,0,X,Y,r);g.addColorStop(0,`rgba(255,248,238,${al})`);g.addColorStop(1,'rgba(255,248,238,0)');x.fillStyle=g;x.fillRect(X-r,Y-r,2*r,2*r)}}
  const bd=e.querySelector('.band');if(bd)bd.style.transform=`translateX(${(1-out((u-.15)/.5))*160}px)`;
  e.querySelectorAll('.y').forEach(l=>{l.style.top=/^(kc|head)/.test(l.dataset.n)?'196px':'250px';const n=l.dataset.n,m=n.replace(/\d+$/,''),k=+(n.match(/\d+$/)||[0])[0];const at={kc:0,head:.10,chips:.42,note:.55,table:.25,save:1.1,tile:.32+k*(k<6||1?.12:0)}[m];let d=u-at;if(!i&&(m=='head'||m=='note'))d=9;let o=cl(d/.12),tf='';
   if(m=='head'){const v=back(d/.38);tf=`scale(${1.35-.35*v})`;l.style.transformOrigin='540px 170px'}
   else if(m=='chips'){tf=`scale(${.5+.5*back(d/.32)})`;l.style.transformOrigin='540px 1105px'}
   else if(m=='note'){tf=`translateY(${(1-back(d/.42))*150}px) rotate(${(1-out(d/.42))*-3}deg)`;l.style.transformOrigin='540px 1240px'}
   else if(m=='tile'){tf=`translateY(${(1-back(d/.34))*70}px)`}
   else if(m=='table'){tf=`translateY(${(1-out(d/.5))*120}px)`}
   else if(m=='save'){tf=`scale(${(.6+.4*back(d/.35))*(1+.03*Math.sin(Math.max(0,d-.4)*7))})`;l.style.transformOrigin='540px 1300px'}
   if(m=='kc')o=1;l.style.opacity=o;l.style.transform=tf})})};
(async()=>{fs.mkdirSync(out,{recursive:true});const b=await chromium.launch(),pg=await b.newPage({viewport:{width:1080,height:1920}});await pg.setContent(page,{timeout:120000});
 await pg.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())));const M=S.map(({t0,sec,at,flame,steam})=>({t0,sec,at,flame,steam}));
 await pg.evaluate(`window.S=${JSON.stringify(M)};window.seek=${seek}`);
 const list=process.env.AT?process.env.AT.split(',').map(x=>Math.round(x*FPS)):[...Array(Math.round(t0*FPS)).keys()].filter(f=>f%+parts==+part);
 for(const f of list){await pg.evaluate(t=>window.seek(t,window.S),f/FPS);await pg.screenshot({path:path.join(out,String(f).padStart(5,'0')+'.jpg'),type:'jpeg',quality:93})}
 console.log(list.length,'frames of',Math.round(t0*FPS));await b.close()})();
