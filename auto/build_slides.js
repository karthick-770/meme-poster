// node auto/build_slides.js auto/posts/NAME/post.json media/NAME : puts headline, tags and notes on the text-free pictures (1080x1350 JPEG)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [,,cfg,out]=process.argv,post=JSON.parse(fs.readFileSync(cfg)),dir=path.dirname(path.resolve(cfg));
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
(async()=>{fs.mkdirSync(out,{recursive:true});const b=await chromium.launch(),pg=await b.newPage({viewport:{width:1080,height:1350}});
for(let i=0;i<post.slides.length;i++){const s=post.slides[i];sd=101+i*37;let o=0;
 const box=(t,x,y,size,rot,j,cls='')=>`<div class="p ${cls}" data-j="${j}" style="left:${x}px;top:${y}px;font-size:${size}px;line-height:1.22;transform:translate(-50%,-50%) rotate(${rot}deg);padding:${size*.5}px ${size*.7}px ${size*.36}px;white-space:nowrap"><span>${t.replace(/\n/g,'<br>')}</span></div>`;
 const h=s.headline.replace(/\*(.+?)\*/g,'<b>$1</b>').replace(/\n/g,'<br>');
 await pg.setContent(`<style>${css}</style><img class="bg" style="transform:translateY(${s.shift||0}px) scale(${1+2*(s.shift||0)/1350})" src="data:image/jpeg;base64,${b64(path.join(dir,s.image))}"><div class="sh"></div><div class="kc">KARLH COOKS</div><div class="hw">${stroke()}<div class="h" style="font-size:${s.size||118}px">${h}</div></div>${(s.tags||[]).map((t,k)=>box(t[0],t[1],t[2],t[3]||31,(k%2?1.6:-1.8),6)).join('')}${s.note?box(s.note,s.nx||540,s.ny||1216,s.ns||42,s.nr??-1.2,11,'n'):''}${s.save?'<div class="save">Save this recipe</div>':''}`);
 await pg.evaluate(()=>document.fonts.ready);
 const ds=await pg.$$eval('.p',e=>e.map(x=>[x.offsetWidth,x.offsetHeight,+x.dataset.j]));
 const sv=ds.map(d=>paper(o++,...d));await pg.evaluate(v=>document.querySelectorAll('.p').forEach((e,i)=>e.insertAdjacentHTML('afterbegin',v[i])),sv);
 const bad=await pg.$$eval('.hw,.p,.save',e=>e.map(x=>{const r=x.getBoundingClientRect();return r.left<8||r.right>1072||r.top<8||r.bottom>1346?[x.className,x.innerText,Math.round(r.left),Math.round(r.right),Math.round(r.bottom)]:0}).filter(Boolean));
 if(bad.length)console.log('EDGE',i+1,JSON.stringify(bad));
 await pg.waitForTimeout(120);await pg.screenshot({path:path.join(out,`${i+1}.jpg`),type:'jpeg',quality:94});}
await b.close()})();
