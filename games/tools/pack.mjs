// 게시 환경은 .glb/.bin 을 막는다. 바이너리를 JSON 으로 감싼다: node tools/pack.mjs in.glb out.json [in2 out2 ...]
import fs from 'fs'; const a=process.argv.slice(2); for(let i=0;i+1<a.length;i+=2){ const b=fs.readFileSync(a[i]); fs.writeFileSync(a[i+1],JSON.stringify({b64:b.toString('base64')})); console.log(a[i+1],(b.length/1024).toFixed(0)+'KB →',(fs.statSync(a[i+1]).size/1024).toFixed(0)+'KB') }
