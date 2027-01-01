// The short walk: every rendered picture shown once, 60 a second, so twice as fast as it was made and nothing made up in between.
// node short.mjs [name ...]; done films are skipped. The last one (ballroom to garden) keeps its own pace: the dance and the fireworks are what it is for.
import process from "node:process";import {spawn} from "child_process";import fs from "fs";const R="C:/Users/tedov/Desktop/Work/renders/",D=R+"walk-film/",FF=R+"pylib/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe",P=D+"short/";fs.mkdirSync(P,{recursive:true});
const seq=(dir,a,b)=>Array.from({length:b-a+1},(_,i)=>`${R}${dir}/${String(a+i).padStart(4,"0")}.jpg`),F="chateau/walk-front-tall-p1296";
// where two stretches meet the camera stands still; those pictures are hurried over so it never stops: every 4th, 3rd, 2nd ...
const hurry=(l,at,n)=>l.filter((_,i)=>{const d=Math.abs(i-at);return d>n||i===at||d%(d<n*.35?4:d<n*.65?3:2)===0});
const gates=seq("opening/film-p1296-names",0,690),hall=seq(F,1,288);
const W={gates:hurry([...gates,...hall],690,40),"hall-gallery":seq(F,288,598),"hall-suite":seq("chateau/walk-skip-gallery-tall-p1296",0,312-1),"gallery-suite":seq(F,598,914),"suite-chapel":seq(F,914,1251),
 "chapel-banquet":seq("chateau/walk-skip-orangery-tall-p1296",0,310-1),"banquet-ballroom":seq(F,1877,2203)};
const run=a=>new Promise((ok,no)=>{const p=spawn(FF,["-y","-loglevel","error",...a]);let e="";p.stderr.on("data",d=>e+=d);p.on("close",c=>c?no(new Error(a.at(-1)+" "+e.slice(-300))):ok())});
const out=(crf,max)=>["-c:v","libx264","-preset","medium","-crf",crf+"","-maxrate",max+"M","-bufsize",max+"M","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-g","60","-movflags","+faststart","-an"];
const V="scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p";
const jobs=[],want=process.argv.slice(2),ok=n=>!want.length||want.includes(n);
for(const [n,l] of Object.entries(W)){if(!ok(n))continue;const lack=l.filter(f=>!fs.existsSync(f));if(lack.length){console.log(n,"waits for",lack.length,"pictures");continue}
 for(const back of n==="gates"?[0]:[0,1]){const o=P+(back?"back-":"on-")+n+".mp4";if(fs.existsSync(o))continue;jobs.push(async()=>{const t=o+".txt";fs.writeFileSync(t,(back?[...l].reverse():l).map(f=>`file '${f}'\nduration 0.0166667`).join("\n"));
  await run(["-r","60","-f","concat","-safe","0","-i",t,"-vf","setpts=N/60/TB,"+V,"-r","60",...out(back?23:21,n==="gates"?13:back?12:15),o+".tmp.mp4"]);fs.renameSync(o+".tmp.mp4",o);fs.unlinkSync(t);console.log(n,back?"back":"on",l.length,"pictures",(fs.statSync(o).size/1048576).toFixed(1),"MB")})}}
if(ok("ballroom-garden"))for(const back of [0,1]){const o=P+(back?"back-":"on-")+"ballroom-garden.mp4";if(fs.existsSync(o))continue;const s=back?"r":"",l=["7-0","7-1","8-0","8-1","8-2","8-3"].map(x=>`file '${D}parts/${x}${s}.mp4'`);if(back)l.reverse();
 // 265 pictures to the dancers, 565 on to the garden
 jobs.push(async()=>{const t=o+".txt";fs.writeFileSync(t,l.join("\n"));const j=back?565:265,h=`abs(n-${j})`;await run(["-f","concat","-safe","0","-i",t,"-vf",`select='gt(${h},54)+not(mod(${h},if(lt(${h},18),4,if(lt(${h},36),3,2))))',setpts=N/60/TB,scale=in_range=tv:out_range=tv,format=yuv420p`,"-r","60",...out(back?23:21,back?12:15),o+".tmp.mp4"]);fs.renameSync(o+".tmp.mp4",o);fs.unlinkSync(t);console.log("ballroom-garden",back?"back":"on",(fs.statSync(o).size/1048576).toFixed(1),"MB")})}
const q=[...jobs];await Promise.all([0,1,2].map(async()=>{while(q.length)await q.shift()()}));
