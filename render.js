// node render.js <mode> <from> <to> <out.mp4|dir> [stills f1,f2..]
const {chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs'),http=require('http'),path=require('path');
(async()=>{const [,,m,a,b,out,st]=process.argv;const root=__dirname;
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html':f.endsWith('.png')?'image/png':f.endsWith('.webp')?'image/webp':'font/woff2'});r.end(d)})}).listen(0);
const br=await chromium.launch(),p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',e=>e.type()=='error'&&console.log(e.text()));
await p.goto(`http://127.0.0.1:${srv.address().port}/scene.html`);await p.evaluate(()=>init());
const get=async(f,bl)=>Buffer.from((await p.evaluate(([m,f,bl])=>frame(m,f,bl),[m,f,bl])).split(',')[1],'base64');
if(st){fs.mkdirSync(out,{recursive:true});for(const f of st.split(','))fs.writeFileSync(`${out}/${m}_${f.padStart(3,'0')}.jpg`,await get(+f,1))}
else{const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',out],{stdio:['pipe',1,2]});
for(let f=+a;f<+b;f++){if(!ff.stdin.write(await get(f,4)))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await br.close();srv.close()})();
