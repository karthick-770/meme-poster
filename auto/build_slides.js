// node auto/build_slides.js auto/posts/NAME/post.json media/NAME : puts headline, tags and notes on the text-free pictures (1080x1350 JPEG)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [,,cfg,out]=process.argv,post=JSON.parse(fs.readFileSync(cfg)),dir=path.dirname(path.resolve(cfg));
const LIBS=[path.join(__dirname,'assets'),path.join(__dirname,'../drafts/assets')].filter(d=>fs.existsSync(path.join(d,'assets.json'))).map(d=>[d,JSON.parse(fs.readFileSync(path.join(d,'assets.json')))]);
const pic=n=>{const l=LIBS.find(l=>l[1][n]);return l?path.join(l[0],l[1][n].file):path.join(dir,n)}; // a name from auto/assets (public) or drafts/assets (private people, never committed), or a file next to post.json
const F=process.env.FONTS||path.join(__dirname,"fonts");
const b64=f=>fs.readFileSync(f).toString('base64');
const font=(n,p,w)=>`@font-face{font-family:${n};font-weight:${w};src:url(data:font/woff2;base64,${b64(path.join(F,p))})}`;
const css=font('Brush',process.env.BRUSH||'knewave-latin-400-normal.woff2',400)+font('Hand','kalam-latin-400-normal.woff2',400)+font('Head','montserrat-latin-600-normal.woff2',600)+`
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;overflow:hidden;position:relative;background:#000}
.bg{position:absolute;inset:0;width:1080px;height:1350px;object-fit:cover;filter:brightness(${post.bright||1.2}) contrast(.98) saturate(1.06)}
.sh{position:absolute;inset:0;background:linear-gradient(#0009 0,#0003 26%,#0000 38%,#0000 74%,#0006 100%)}
.kc{position:absolute;top:44px;width:100%;text-align:center;font:600 28px Head;letter-spacing:.06em;color:#f3ece2}
.hw{position:absolute;top:96px;left:50%;transform:translateX(-50%) rotate(-4deg);display:inline-block;white-space:nowrap}
.hw svg{position:absolute;inset:-6px -64px -10px;width:calc(100% + 128px);height:calc(100% + 16px)}
.h{position:relative;font-family:Brush;line-height:.98;text-align:center;color:#fff0cf;text-shadow:0 3px 0 #5a120b,0 5px 10px #0008;padding:12px 6px;font-style:italic;letter-spacing:.01em}
.h b{font-weight:400;color:#ffcf33}
.p{position:absolute;font-family:Hand;color:#17120d;text-align:center;filter:drop-shadow(0 6px 9px #0009)}
.p svg{position:absolute;inset:0;width:100%;height:100%}.p span{position:relative;display:block}

.dark{position:absolute;inset:0;background:radial-gradient(120% 70% at 50% 38%,#5b3419 0,#2c190d 55%,#150b06 100%)}
.band{position:absolute;right:0;bottom:0;-webkit-mask:linear-gradient(90deg,#0000 0,#000 45%),linear-gradient(#0000 0,#000 22%);-webkit-mask-composite:source-in;mask-composite:intersect}
.grid{position:absolute;top:264px;left:34px;width:1012px;display:flex;flex-wrap:wrap;justify-content:center;gap:18px 20px}
.t{width:var(--w);background:#f6eeda;border-radius:14px;overflow:hidden;box-shadow:0 8px 16px #000a;text-align:center;font-family:Hand;color:#17120d;padding:9px 9px 5px}
.t img{width:100%;height:var(--h);object-fit:cover;border-radius:8px;display:block;filter:brightness(1.18)}
.t b{display:block;font-weight:400;font-size:calc(33px*var(--f));line-height:1.08;margin-top:9px}.t i{display:block;font-style:normal;font-size:calc(27px*var(--f));line-height:1.1;color:#6b5a44}.t em{display:block;font:600 calc(27px*var(--f)) Head;color:#b3261a;line-height:1.35}
.chips{position:absolute;left:50%;transform:translate(-50%,-50%);display:flex;gap:16px;white-space:nowrap;z-index:3}
.c{display:flex;align-items:center;gap:12px;font:600 34px Head;color:#fff;padding:11px 26px 11px 20px;border-radius:44px;border:4px solid #fff0cf;box-shadow:0 6px 12px #0009}
.c svg{height:42px;display:block}.fire{background:#c4281c}.time{background:#1f3a4d}.off{background:#4a4038}
table{position:absolute;left:40px;top:236px;width:1000px;border-collapse:separate;border-spacing:0;background:#f6eeda;border-radius:16px;overflow:hidden;box-shadow:0 8px 18px #000b;font-family:Hand;color:#17120d}
td{padding:9px 14px 5px;font-size:34px;line-height:1.12;border-top:2px solid #dccfb0;vertical-align:middle}tr:first-child td{border:0;background:#ad2a1c;color:#fff0cf;font:600 25px Head;padding:11px 14px}
td:first-child{font:600 30px Head;color:#b3261a;text-align:center;width:66px}tr:first-child td:first-child{color:#fff0cf;font-size:25px}td svg{height:32px;vertical-align:-5px;margin-right:9px}td:nth-child(3){width:262px;white-space:nowrap}td:last-child{width:190px;white-space:nowrap}
.save{position:absolute;bottom:34px;left:50%;transform:translateX(-50%);background:#c4281c;color:#fff;font:600 30px Head;padding:14px 34px;border-radius:40px}`;
let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const torn=(w,h,j)=>{const s=[],n=(a,b)=>Math.max(3,Math.round(Math.abs(b-a)/(j*2.2)));const e=(x1,y1,x2,y2)=>{const k=n(x1+y1,x2+y2);for(let i=0;i<k;i++){const t=i/k;s.push([x1+(x2-x1)*t+(rnd()-.5)*j*(y1==y2?.6:1),y1+(y2-y1)*t+(rnd()-.5)*j*(y1==y2?1:.5)])}};const m=j*.6;
 e(m,m,w-m,m);e(w-m,m,w-m,h-m);e(w-m,h-m,m,h-m);e(m,h-m,m,m);return'M'+s.map(a=>a.map(v=>v.toFixed(1)).join(' ')).join('L')+'Z'};
const stroke=()=>{const N=46,L=[],R=[];for(let i=0;i<=N;i++){const y=6+i*88/N,c=1-Math.abs(i/N-.5)*1.1;L.push([5+rnd()*5*(i%3?1:.35)-c*2.2,y]);R.push([95-rnd()*6*(i%3?1:.3)+c*2.4,y])}
 let p=`<path d="M${[...L,...R.reverse()].map(q=>q.map(v=>v.toFixed(2)).join(' ')).join('L')}Z" fill="#ad2a1c"/>`;
 for(let i=0;i<70;i++){const y=5+rnd()*90,x=rnd()*70,w=8+rnd()*45;p+=`<path d="M${x} ${y}L${Math.min(99,x+w)} ${y+(rnd()-.5)*.8}" stroke="${rnd()<.5?'#c23a28':'#8e1d12'}" stroke-width="${.3+rnd()*.7}" opacity=".45"/>`}
 for(let i=0;i<16;i++){const l=rnd()<.5,y=8+rnd()*84;p+=`<path d="M${l?1+rnd()*3:90} ${y}L${l?12:99-rnd()*2} ${y+(rnd()-.5)}" stroke="#ad2a1c" stroke-width="${.5+rnd()*.9}"/>`}
 return`<svg viewBox="0 0 100 100" preserveAspectRatio="none">${p}</svg>`};
const paper=(o,w,h,j)=>`<svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="none"><defs><filter id="g${o}"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="4" seed="${o+3}"/><feColorMatrix values="0 0 0 0 .45 0 0 0 0 .36 0 0 0 0 .22 0 0 0 .5 -.12"/><feComposite in2="SourceGraphic" operator="in"/></filter></defs><path d="${torn(w,h,j)}" fill="#f6eeda"/><path d="${torn(w,h,j)}" fill="#f6eeda" filter="url(#g${o})" opacity=".55"/></svg>`;
const FL='M12 1C13 6 19 9 19 16a7 7 0 0 1-14 0C5 12 8 11 8 7c2 1 3 3 3 5 2-3 2-7 1-11Z';
const flame=(n,on='#ffcf33',no='#fff3')=>`<svg viewBox="0 0 ${n<0?24:72} 24">${n<0?'<circle cx="12" cy="12" r="9" fill="none" stroke="#fff0cf" stroke-width="3"/><path d="M5.5 18.5L18.5 5.5" stroke="#fff0cf" stroke-width="3"/>':[0,1,2].map(i=>`<path transform="translate(${i*24})" d="${FL}" fill="${i<n?on:no}"/>`).join('')}</svg>`;
const clock='<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="none" stroke="#ffcf33" stroke-width="2.6"/><path d="M12 6v6.5l4.2 2.6" fill="none" stroke="#ffcf33" stroke-width="2.6" stroke-linecap="round"/></svg>';
const LV={lowest:1,low:1,medium:2,high:3,off:-1};
const chip=c=>{const k=c.toLowerCase();return k in LV?`<div class="c ${LV[k]<0?'off':'fire'}">${flame(LV[k])}${k=='off'?'NO FLAME':c.toUpperCase()+' FLAME'}</div>`:`<div class="c time">${clock}${c}</div>`};
(async()=>{fs.mkdirSync(out,{recursive:true});const b=await chromium.launch(),pg=await b.newPage({viewport:{width:1080,height:1350}});
for(let i=0;i<post.slides.length;i++){const s=post.slides[i];sd=101+i*37;let o=0;
 const box=(t,x,y,size,rot,j,cls='')=>`<div class="p ${cls}" data-j="${j}" style="left:${x}px;top:${y}px;font-size:${size}px;line-height:1.22;transform:translate(-50%,-50%) rotate(${rot}deg);padding:${size*.5}px ${size*.7}px ${size*.36}px;white-space:nowrap"><span>${t.replace(/\n/g,'<br>')}</span></div>`;
 const h=s.headline.replace(/\*(.+?)\*/g,'<b>$1</b>').replace(/\n/g,'<br>');
 await pg.setContent(`<style>${css}</style>${s.band?`<div class="dark"></div><img class="band" style="width:${s.bw||860}px" src="data:image/jpeg;base64,${b64(pic(s.band))}">`:[`top:${(s.drop||0)+(s.drop<0?1349:-1349)}px;transform:scaleY(-1)`,`top:${s.drop||0}px`].slice(s.drop?0:1).map(t=>`<img class="bg" style="${t}" src="data:image/jpeg;base64,${b64(pic(s.image))}">`).join('')+'<div class="sh"></div>'}<div class="kc">KARLH COOKS</div><div class="hw">${stroke()}<div class="h" style="font-size:${s.size||118}px">${h}</div></div>${s.tiles?`<div class="grid" style="--h:${s.th||236}px;--w:${s.tw||324}px;--f:${s.tw?.86:1}">${s.tiles.map(t=>`<div class="t"><img src="data:image/jpeg;base64,${b64(pic(t[0]))}"><b>${t[1]}</b>${t[3]?`<i>${t[3]}</i>`:''}${t[2]?`<em>${t[2]}</em>`:''}</div>`).join('')}</div>`:''}${s.chart?`<table>${s.chart.map((r,k)=>`<tr>${r.map((c,m)=>`<td>${k&&m==2?(LV[c.toLowerCase()]>0?flame(LV[c.toLowerCase()],'#d8391f','#d9cbaa'):'')+(c=='Off'?'No flame':c):c}</td>`).join('')}</tr>`).join('')}</table>`:''}${s.chips?`<div class="chips" style="top:${s.cy||1040}px">${s.chips.map(chip).join('')}</div>`:''}${(s.tags||[]).map((t,k)=>box(t[0],t[1],t[2],t[3]||31,(k%2?1.6:-1.8),6)).join('')}${s.note?box(s.note,s.nx||540,s.ny||1216,s.ns||42,s.nr??-1.2,11,'n'):''}${s.save?'<div class="save">Save this recipe</div>':''}`);
 await pg.evaluate(()=>document.fonts.ready);
 const ds=await pg.$$eval('.p',e=>e.map(x=>[x.offsetWidth,x.offsetHeight,+x.dataset.j]));
 const sv=ds.map(d=>paper(o++,...d));await pg.evaluate(v=>document.querySelectorAll('.p').forEach((e,i)=>e.insertAdjacentHTML('afterbegin',v[i])),sv);
 const bad=await pg.$$eval('.hw,.p,.save,.chips,.t,table',e=>e.map(x=>{const r=x.getBoundingClientRect();return r.left<8||r.right>1072||r.top<8||r.bottom>1346?[x.className,x.innerText,Math.round(r.left),Math.round(r.right),Math.round(r.bottom)]:0}).filter(Boolean));
 if(bad.length)console.log('EDGE',i+1,JSON.stringify(bad));
 await pg.waitForTimeout(120);await pg.screenshot({path:path.join(out,`${i+1}.jpg`),type:'jpeg',quality:94});
 if(process.env.LAYERS){ // for auto/build_reel.js: every text element alone on a transparent 1080x1350 PNG
  await pg.addStyleTag({content:'html,body{background:transparent!important}.bg,.sh,.dark,.band,.kc,.hw,.chips,.p,.t,table,.save{visibility:hidden}.on,.on *{visibility:visible!important}'});
  for(const [n,q] of [['kc','.kc'],['head','.hw'],['chips','.chips'],['note','.p.n'],['table','table'],['save','.save'],['tile','.t']])for(let k=0,c=await pg.$$eval(q,e=>e.length);k<c;k++){
   await pg.$$eval(q,(e,k)=>{document.querySelectorAll('.on').forEach(x=>x.classList.remove('on'));e[k].classList.add('on')},k);
   await pg.screenshot({path:path.join(out,`${i+1}_${n}${n=='tile'?k:''}.png`),omitBackground:true});}}}
await b.close()})();
