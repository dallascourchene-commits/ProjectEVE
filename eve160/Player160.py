"""Build the small offline player from the audited Garden layer. No catalogue or law table is embedded."""
from pathlib import Path
import hashlib,re,base64
H=Path(__file__).resolve().parent
def text(n):return (H/n).read_text(encoding='utf-8')
app=(H/'GardenTriMeta160.html').read_bytes()
assert hashlib.sha256(app).hexdigest()=='9b5a61772ddbca7d5dfeb6d2c1ec49d6b0a258ed575843daea187f3973b53ce1'
app=app.decode()
head=app[:app.index('<style>')].replace('The Mathematical Garden','Garden Score Player')
body=text('Studio160.html').replace('The Mathematical Garden','Garden Score Player').replace('1,099,220 laws · Eight generations · Six fixed anchors','Offline · No catalogue required · Six fixed anchors')
body=body.replace('<a class="link" href="#running160">Live garden ↓</a>','<button id="binary160">Save binary</button>').replace('Save score','Save JSON').replace('accept=".json"','accept=".json,.g16"')
body=body[:body.index('<option value="triad">')]+'<option value="selected">Three parts · 84 bytes</option>'+body[body.index('</select></label>'):]
body=body[:body.index('<div><div class="tiny">Continuous')]+"""<div><div class="tiny">Portable score</div>
<div id="size160" class="mono"></div><button id="example160" class="steps">Restore example</button></div>
<div><div class="tiny">Bring your own score</div><p>Open a Garden score in JSON or G1 format. Binary preserves the mathematics. Keep the original JSON for source addresses. Local returns can be saved separately.</p></div></div></section>"""
body='<style>*{margin:0;padding:0;box-sizing:border-box}body{background:#071523}#g160{min-height:100vh}</style></head><body>'+body
def between(t,a,b):return t[t.index(a):t.index(b,t.index(a)+1)]
kernel=between(app,'const I64_MAX =','/* ---------- 3. Browser-Native')+between(app,'async function sha256Hex','function u8ToB64')
score=text('Score160.js')
score=score[:score.index('const pageCache')]+'const fetched160=0;\n'+between(score,'function time160','// The running laboratory')
score=score.replace('local?local[String(id)]:await read160(id)','local[String(id)]')
v=text('View160.js')
v=v[:v.index('function getFocus160()')]+'function getFocus160(){return focus160}\n'+v[v.index('function stale160()'):]
v=v[:v.index('function liveStats160()')]
v=v.replace("'last160','tree160'","'binary160','example160'").replace('liveStats160()','showSize160()')
v=v.replace("X('save160').disabled=true","X('binary160').disabled=true;U('size160','');X('save160').disabled=true")
v=v.replace("const {score:s,sha256}=JSON.parse(await file.text())","if((await file.slice(0,2).text())==='G1')return await showBinary(new Uint8Array(await file.arrayBuffer()));const {score:s,sha256}=JSON.parse(await file.text())")
v=v.replace("selection160={n,vals,score:recipe,sha256}","selection160={n,vals,score:recipe,sha256,g1:await encodeG1(recipe)}")
v=v.replace("f.rows?'independent score':(fetched160-before)+' page reads · '+pageCache.size+' cached'","'independent score'")
demo=(H/'Triad160.g16').read_bytes()
assert len(demo)==84
js=kernel+'\nconst SP='+text('Sphere160.json').strip()+';\n'+score+'\n'+v+'\nconst demo="'+base64.b64encode(demo).decode()+'";\n'
js+=r"""
const kinds=['solo','temporal','triad','live','sum']
const param=[0,0,0,0,0,0,0,0,2,1,1,2,4,1,0,1]
const arity=[1,2,2,2,1,1,1,1,2,0,0,0,0,0,3,0]
function encU(z,out){
 require160(Number.isSafeInteger(z)&&z>=0&&z<2**48,'integer')
 while(z>127){out.push(128|(z%128));z=Math.floor(z/128)}out.push(z)
}
async function encodeG1(s){
 const k=kinds.indexOf(s.kind),out=[71,49,k],tags=[],args=[],seen=new Map()
 if(k===1||k===2)out.push(3,2)
 out.push(97,101,103)
 function emit(i){
  require160(tags.length<270000,'program length')
  if(Array.isArray(i)){tags.push(14);i.forEach(emit);return}
  if(seen.has(i)){tags.push(15);encU(seen.get(i),args);return}
  seen.set(i,tags.length)
  const r=s.rows[i],op=i%4===3?r[0]:11+i%4,offset=i%4===3?1:0
  tags.push(op)
  r.slice(offset,offset+param[op]).forEach(a=>encU(a,args))
  r.slice(offset+param[op]).forEach(emit)
 }
 s.roots.forEach(emit);encU(tags.length,out)
 for(let i=0;i<tags.length;i+=2)out.push(tags[i]*16+(tags[i+1]||0))
 const b=Uint8Array.from(out.concat(args)),both=new Uint8Array(b.length+32)
 both.set(b);both.set(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),b.length)
 return both
}
async function showBinary(raw){
 require160(raw.length>=41&&raw[0]===71&&raw[1]===49,'G1')
 const data=raw.slice(0,-32),hash=new Uint8Array(await crypto.subtle.digest('SHA-256',data))
 require160(raw.slice(-32).every((v,i)=>v===hash[i]),'G1 checksum mismatch')
 let pos=3,seq=0
 const u=()=>{
  let value=0
  for(let i=0;i<7;i++){
   require160(pos<data.length,'truncated integer')
   const t=data[pos++];value+=(t&127)*128**i
   if(t<128){require160(value<2**48&&(!i||t>0),'integer');return value}
  }
  throw Error('integer')
 }
 const kind=kinds[data[2]]
 require160(kind,'G1 mode')
 if(kind==='temporal'||kind==='triad')require160(u()===3&&u()===2,'unknown temporal rule')
 require160(u()===97&&u()===101&&u()===103,'residue rule')
 const count=u(),offset=pos,nodes=[],rows=Object.create(null)
 pos+=Math.ceil(count/2)
 require160(count>=1&&count<=270000&&pos<=data.length&&(!(count%2)||!(data[pos-1]&15)),'length')
 function read(d=0){
  const j=nodes.length;require160(j<count&&d<128,'structure')
  const op=(data[offset+(j>>1)]>>(j%2?0:4))&15
  const pars=Array.from({length:param[op]},u)
  if(op===15){
   const ref=nodes[pars[0]];require160(Number.isInteger(ref),'reference')
   nodes.push(null);return ref
  }
  nodes.push(null)
  const subs=Array.from({length:arity[op]},()=>read(d+1))
  if(op===14){require160(kind==='sum','group');return subs}
  require160(subs.every(Number.isInteger),'children')
  const id=4*seq+++(op<11?3:op-11)
  rows[id]=op<11?[op,...pars,...subs]:pars
  nodes[j]=id;return id
 }
 const roots=Array.from({length:kind==='triad'?3:1},()=>read())
 require160(nodes.length===count&&pos===data.length,'trailing bytes')
 custom160({roots,kind,rows},'G1 · '+kind+' · '+raw.length+' bytes')
 await perform160()
}
function showSize160(){
 const obj=selection160
 X('binary160').disabled=!obj
 if(obj)U('size160',(obj.g1.length-32)+' recipe + 32 checksum = '+obj.g1.length+' bytes')
}
X('binary160').onclick=()=>{
 const b=selection160?.g1;if(!b)return
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([b],{type:'application/octet-stream'}))
 a.download='Garden-'+selection160.score.kind+'.g16';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)
}
X('example160').onclick=()=>showBinary(Uint8Array.from(atob(demo),c=>c.charCodeAt(0)))
await X('example160').onclick()
"""
assert 'CAT.' not in js and 'live160.' not in js and '</script' not in js
out=(head+body+'\n<script type="module">\n'+js+'</script></body></html>\n').encode()
p=H/'GardenPlayer160.html'
if p.exists():
    if p.read_bytes()!=out:raise ValueError('keep existing edition')
else:
    with p.open('xb') as f:f.write(out)
print(len(out),hashlib.sha256(out).hexdigest())
