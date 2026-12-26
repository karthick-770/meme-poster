// Subtitles for a stop-motion reel as see-through pictures. node auto/film_text.js DIR   (reads DIR/film.json shots[].caps: [text, from second, "say"]; *word* is yellow)
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');const D=process.argv[2],F=JSON.parse(fs.readFileSync(path.join(D,'film.json'))),A=path.join(__dirname,'fonts');
const font=(n,p)=>`@font-face{font-family:${n};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(A,p)).toString('base64')})}`;
const css=font('M','montserrat-latin-600-normal.woff2')+font('K','knewave-latin-400-normal.woff2')+`*{margin:0}body{width:1080px;height:1920px;background:transparent;color:#fff;text-align:center}
.c{position:absolute;left:70px;right:70px;top:1448px;font:600 47px/1.28 M;text-shadow:0 2px 3px #000,0 0 14px #000c,0 0 34px #000a;white-space:pre-line}.c b{color:#ffd24a;font-weight:600}
.s{position:absolute;left:60px;right:60px;top:268px;font:400 88px/1.06 K;color:#fff4dc;text-shadow:0 4px 0 #4a1c0d,0 0 26px #000b,0 8px 22px #0009;white-space:pre-line}.s b{color:#ffcf3a;font-weight:400}
.s.low{top:1425px;right:440px}
.n{position:absolute;left:0;right:0;top:196px;font:600 27px M;letter-spacing:.09em;text-shadow:0 2px 6px #000a}`;
const h=s=>s.replace(/&/g,'&amp;').replace(/\*(.+?)\*/g,'<b>$1</b>');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}}),O=path.join(D,'text');fs.rmSync(O,{recursive:true,force:true});fs.mkdirSync(O);
const go=async(html,f)=>{await p.setContent(`<style>${css}</style>${html}`);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:path.join(O,f),omitBackground:true})};
await go('<div class="n">KARLH COOKS</div>','name.png');for(const[i,s]of F.shots.entries())for(const[j,c]of(s.caps||[]).entries())await go(`<div class="${c[2]==='low'?'s low':c[2]?'s':'c'}">${h(c[0])}</div>`,`${i}_${j}.png`);await b.close()})();
