const X=id=>document.getElementById(id)
const U=(id,v)=>X(id).textContent=v
const words=['+X','-X','+Y','-Y','+Z','-Z'],dirs=['right','above','left','below','in','out']
const inks={Red:'#ff7370',Green:'#68eb92',Blue:'#779cff',Yellow:'#ffdd68',Magenta:'#ef83e1',Cyan:'#67efef'}
const rings=['#72e6ce','#c59df9','#ffc686'],poles=['#ea625a','#42cbce','#56be87','#df79d7','#5f91fd','#f1bf55']
for(const k of words)X('pole160').add(new Option(k,k))
for(const k of dirs)X('arm160').add(new Option(k,k))
X('arm160').value='in'
let angle160=-.66, tilt160=.42, orient160=0, motion160=0,step160=35,selection160, imported160
const ax160=()=>X('tor160').selectedIndex,px160=()=>X('pole160').selectedIndex
const v160=(h=ax160(),p=px160(),a=X('arm160').selectedIndex)=>SP.views[36*h+6*p+a]
const epoch160=()=>selection160?.n??0n
const unit=(axis)=>[0,1,2].map(k=>k===(axis>>1)?1-axis%2*2:0)
const mulv=(v,n)=>v.map(t=>t*n)
function rotv([a,b,c,d],[x,y,z]){
 const t=a*a+b*b+c*c+d*d
 return [(a*a+b*b-c*c-d*d)*x+2*(b*c-a*d)*y+2*(b*d+a*c)*z,2*(b*c+a*d)*x+(a*a-b*b+c*c-d*d)*y+2*(c*d-a*b)*z,2*(b*d-a*c)*x+2*(c*d+a*b)*y+(a*a-b*b-c*c+d*d)*z].map(s=>s/t)
}
function observe160(){
 const cv=X('world'),ctx=cv.getContext('2d'), h=ax160(),pole=px160(),q=SP.rotation.q[orient160]
 const idx=SP.rotation.pairs.findIndex(p=>p.includes(orient160)),sign=SP.rotation.pairs[idx][0]===orient160?1:-1
 const tau=2*Math.PI,ca=Math.cos(angle160),sa=Math.sin(angle160),ct=Math.cos(tilt160),st=Math.sin(tilt160)
 function project([x,y,z]){
  const X=x*ca+z*sa,Z=-x*sa+z*ca
  return [275+X,231-y*ct+st*Z,y*st+ct*Z]
 }
 function line(points,col,w,fill=null,close=false){
  ctx.beginPath();for(const [x,y] of points)ctx.lineTo(x,y)
  if(close)ctx.closePath()
  if(fill){ctx.fillStyle=fill;ctx.fill()}ctx.strokeStyle=col;ctx.lineWidth=w;ctx.stroke()
 }
 function dot(P,r,color,edge='#ffffff38'){
  ctx.beginPath();ctx.arc(P[0],P[1],r,0,tau);ctx.fillStyle=color;ctx.fill();ctx.strokeStyle=edge;ctx.lineWidth=1;ctx.stroke()
 }
 ctx.setTransform(2,0,0,2,0,0);ctx.clearRect(0,0,550,463)
 const sphere=186
 dot([275,231],sphere,'#10304140','#7299bd6b')
 for(let a=0;a<3;a++){
  let points=[]
  for(let i=0;i<=144;i++){
   const v=[0,0,0];v[(a+1)%3]=sphere*Math.cos(i*tau/144);v[(a+2)%3]=sphere*Math.sin(i*tau/144);points.push(project(v))
  }line(points,'#6599b680',1.4)
 }
 const clock=epoch160()
 // Each torus is sampled as a horn torus. The three slots have independent clocks.
 for(let j=2;j>=0;j--){
  const r=19*(1<<j),f=Number(clock%[12n,24n,144n][j])/[12,24,144][j]
  const tor=(u,v)=>{
   const v3=[r*(1+Math.cos(v))*Math.cos(u),r*Math.sin(v),r*(1+Math.cos(v))*Math.sin(u)]
   return project(v3.slice(j).concat(v3.slice(0,j)))
  }
  for(let k=0;k<24;k++){
   const pts=[]
   for(let i=0;i<=48;i++)pts.push(tor(tau*(k+f)/24,tau*i/48))
   line(pts,rings[j]+(j===h?'40':'20'),.85)
  }
  for(let k of [0,1,2,4,5]){
   let pts=[]
   for(let i=0;i<=96;i++)pts.push(tor(tau*i/96,k*tau/6))
   line(pts,rings[j]+(j===h?'a0':'5e'),k===0?1.8:1)
  }
  dot(tor(tau*f,0),j===h?5:3.8,rings[j])
 }
 // Fixed outer contacts, fixed face centers. A view change permutes the other 48 stickers.
 const anchors=words.map((s,i)=>project(mulv(unit(i),sphere)))
 for(let i=0;i<6;i++){
  const v=unit(i),n=unit((i+2)%6),p=[]
  for(let j=0;j<=60;j++){
   const u=j/60,r=41+(sphere-41)*u
   const w=Math.sin(Math.PI*u)*Math.sin(Math.PI*2*u)*13*sign
   p.push(project(v.map((t,k)=>r*t+w*n[k])))
  }
  line(p,poles[i]+'bd',i===pole?6:3)
 }
 const faces=[]
 for(let i=0;i<6;i++){
  let v=unit(i);const view=project(v)
  if(view[2]<.0001)continue
  const fu=unit((i+2)%6),fv=unit((i+4)%6)
  for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){
   const corners=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([l,m])=>project(v.map((t,k)=>43*t+27*((a+.46*l)*fu[k]+(b+.46*m)*fv[k]))))
   const faceID=(a||b)?[0,1,2,3,4,5].find(j=>rotv(q,unit(j)).every((x,l)=>v[l]===x)):i
   const c=project(v.map((t,k)=>43*t+27*(a*fu[k]+b*fv[k])))
   faces.push({corners,c,i,faceID,center:!a&&!b})
  }
 }
 for(let F of faces.sort((a,b)=>a.c[2]-b.c[2])){
  line(F.corners,'#091422',1.4,poles[F.faceID],true)
  if(F.center)dot(F.c,5.4,'#122834','#f4fbff')
 }
 for(let i=0;i<6;i++){
  let [x,y]=anchors[i],k=v160(h,i,0)
  dot([x,y],i===pole?17:13,'#071827',i===pole?'#ffffff':poles[i])
  ctx.font='bold 17px system-ui';ctx.fillStyle='#'+k[4];ctx.textAlign='center';ctx.textBaseline='middle'
  ctx.fillText(k[3],x,y);ctx.font='bold 12px monospace';ctx.fillStyle='#d6e8f5';ctx.fillText(words[i],x+(x>=275?28:-28),y)
 }
 U('orientation160','View '+(idx+1)+' / 24   ·   Lift '+(sign===1?'+':'−')+'   ·   State '+(orient160+1)+' / 48')
}
function grid160(){
 const v=v160(),[h,p,arm,letter,color,hex,pal,trail,to,center,k,forward]=v
 const T=X('token160');T.replaceChildren()
 for(let i=-1;i<6;i++){const t=document.createElement('span');t.textContent=i<0?letter:hex[i];t.style.color=i<0?'#'+color:inks[pal[i]];T.append(t)}
 U('port160',p+' · '+arm+' → '+(to==='E'?'face '+center+' → Point Zero':to)+' · '+trail)
 const [x,y]=SP.helix[step160],n=epoch160()
 const val=selection160?.vals[h]??selection160?.vals.at(-1)??0n
 const z=Number(val%24n)
 const sym=(x,y,z)=>k[(k[6+x%6]+k[12+y%6]+k[18+z%6])%6]
 const cell=+sym(x,y,z)+6*((z/6|0)&1) +12*((z>=12?1:0)^(letter===letter.toUpperCase()?1:0))
 const c=X('plane').getContext('2d')
 c.setTransform(2,0,0,2,0,0);c.clearRect(0,0,280,196)
 const gx=5,gy=15
 for(let i=0;i<36;i++){
  const pos=forward[i],a=pos%6,b=pos/6|0,d=sym(i%6,i/6|0,0),col=inks[pal[d]],on=x===a&&y===b
  c.fillStyle=on?col:col+'19';c.fillRect(gx+a*28,gy+b*28,25,25);c.font='bold 15px monospace';c.textAlign='center';c.fillStyle=on?'#051829':col;c.fillText(hex[d],gx+a*28+12.5,gy+b*28+17)
 }
 const gid=Number((val+BigInt(cell))%64n),j=gid%9,row=gid/9|0,t=Number(n%144n)*Math.PI/72
 const fx=Math.fround(3+j*.75+row*.375),fy=Math.fround(2.5+(8-j)*.65+row*.25),ph=Math.fround(j*(Math.PI/4.5)+row*Math.PI/16),rad=Math.fround((j===4 ? .28 : SP.glyph.upper[j] ? .38 : .32)+row*.015)
 const im=c.createImageData(192,192)
 for(let iy=0;iy<192;iy++)for(let ix=0;ix<192;ix++){
  const x=(ix-96)/148,y=(iy-96)/148,d=Math.abs(Math.hypot(x,y)-rad)-.045
  const v=.5*Math.cos(fx*x+ph+t)+.35*Math.sin(fy*y-ph+2*t)+.15*Math.cos((fx+fy)*(x*y)+3*t)
  let a=(.55+.45*Math.tanh(v))/(1+Math.exp(18*d))
  im.data.set([136,247,215,255*a],(192*iy+ix)*4)
 }
 c.putImageData(im,362,84);c.font='12px monospace';c.fillStyle='#b1cddd';c.fillText('Glyph '+gid,228,159)
 U('seek160','(' + x+', '+y+') · cell '+(step160+1)+'/36 · z '+z+' → '+cell)
}
function render160(){observe160();grid160()}
function rotate160(axis,n){
 if(motion160)return
 function next(){
  orient160=SP.rotation.next[orient160][axis];observe160()
  if(--n>0)motion160=setTimeout(next,120);else motion160=0
 } next()
}
;['X','Y','Z'].forEach((v,j)=>X('turn'+v).onclick=()=>rotate160(j,1))
X('turnFull').onclick=()=>rotate160(1,4)
X('home160').onclick=()=>{clearTimeout(motion160);motion160=0;orient160=0;angle160=-.66;tilt160=.42;observe160()}
let drag160
X('world').onpointerdown=e=>{drag160=[e.clientX,e.clientY];e.target.setPointerCapture(e.pointerId)}
X('world').onpointermove=e=>{if(!drag160)return;angle160+=(e.clientX-drag160[0])*.01;tilt160=Math.max(-1.3,Math.min(1.3,tilt160-(e.clientY-drag160[1])*.01));drag160=[e.clientX,e.clientY];observe160()}
X('world').onlostpointercapture=()=>{drag160=null}
X('back160').onclick=()=>{step160=(step160+35)%36;grid160()}
X('step160').onclick=()=>{step160=(step160+1)%36;grid160()}
X('edge160').onclick=()=>{step160=35;grid160()}
for(const id of ['pole160','arm160','tor160'])X(id).onchange=render160

const jsonHash160=async obj=>sha256Hex(new TextEncoder().encode(JSON.stringify(obj)))
const mathPlan160={shell:4,width:1,span:[3,9,27],weight:[1,2,4],prefix:'exclusive'}
const readings160=[97n,101n,103n], chain160=[]
let busy160=false,focus160=null
function getFocus160(){
 const kind=X('kind160').value
 if(kind==='selected')return focus160
 if(kind==='triad')return {roots:[2759823,3764463,5451],kind}
 if(kind==='temporal')return {roots:[5451],kind}
 const r=X('row160').value.trim()
 require160(/^(0|[1-9]\d{0,6})$/.test(r),'Choose a nonnegative row number.')
 return {roots:[Number(r)*4+Number(kind)],kind:'solo'}
}
function stale160(){
 selection160=null;X('save160').disabled=true
 for(const name of ['stats160','parents160','lane160','detail160','res160','threads','err160'])U(name,'')
 U('value160','Press Play to evaluate'); render160()
}
function controls160(){
 const k=X('kind160').value
 X('locator160').hidden=!/^\d$/.test(k)
}
function custom160(o,label){
 if(!X('kind160').querySelector('option[value="selected"]'))X('kind160').add(new Option(label,'selected'))
 X('kind160').value='selected';X('kind160').selectedOptions[0].textContent=label
 focus160=o;controls160()
}
async function perform160(){
 if(busy160)return
 busy160=true
 const locks=['kind160','row160','n160','play160','max160','jump160','zero160','last160','tree160','open160']
 for(const id of locks)X(id).disabled=true
 try{
  stale160()
  const raw=X('n160').value.trim()
  require160(/^(0|[1-9]\d{0,240})$/.test(raw),'Enter a nonnegative integer of up to 241 digits.')
  const n=BigInt(raw),f=getFocus160(),before=fetched160
  const {acts,recipe}=await open160(f.roots,f.kind,f.rows)
  const temporal=['temporal','triad'].includes(f.kind)
  if(temporal)recipe.time=mathPlan160
  recipe.residues=readings160.map(Number)
  const sha256=await jsonHash160(recipe)
  if(f.sha256)require160(sha256===f.sha256,'unrecognized or unreferenced score data')
  const played=acts.map(pair=>play160(pair,n)),vals=played.map(p=>p.value),val=vals.at(-1)
  const residues=readings160.map(m=>val%m)
  const M=1009091n
  const crt=residues.reduce((s,z,i)=>{
    const p=readings160[i],q=M/p
    let t=1n;while(t<p&&q*t%p!==1n)t++
    return s+q*t*z
  },0n)%M
  require160(crt===val%M,'residue mismatch')
  const rec={step:chain160.length+1,previous:chain160.at(-1)?.hash||null,score:sha256,
    n:raw,values:vals.map(String),modular:String(crt),observer:[ax160(),px160(),X('arm160').selectedIndex,orient160,step160],authority:'NONE'}
  chain160.push({...rec,hash:await jsonHash160(rec)})
  selection160={n,vals,score:recipe,sha256}
  U('title160',temporal?'Accumulated consequence':'Evaluated law')
  U('value160',String(val))
  U('lane160',played.at(-1).lane+' · exact at n = '+raw)
  X('res160').replaceChildren(...residues.map((v,i)=>{
   const s=document.createElement('span');s.className='mono';s.textContent='mod '+readings160[i]+' → '+v;return s}))
  U('detail160','CRT reconstruction  '+crt+'  (mod 1,009,091)')
  const count=Object.keys(recipe.rows).length
  U('stats160',count+' record'+(count===1?'':'s')+' · '+(f.rows?'independent score':(fetched160-before)+' page reads · '+pageCache.size+' cached')+' · '+sha256.slice(0,12))
  const lines=acts.map((p,i)=>'Part '+(i+1)+'    '+lawKey(...p))
  if(temporal)lines.push('Last part uses spans 3, 9, 27 with weights 1, 2, 4 and an exclusive prefix.')
  lines.push('Root addresses '+JSON.stringify(recipe.roots).slice(0,110))
  for(const [id,r] of Object.entries(recipe.rows).slice(0,80)){
   const lane=id%4
   lines.push(id+'  '+(lane===3?names160[r[0]]:['Quadratic','Polynomial','Fold'][lane])+'  '+r.slice(lane===3?1:0).join(' · '))
  }
  if(count>80)lines.push('The download contains all '+count+' records.')
  U('parents160',lines.join('\n'));X('parents160').style.whiteSpace='pre-wrap'
  X('threads').replaceChildren(...[0,1,2].map(i=>{
    const d=document.createElement('div');d.className='mono';d.style.color=rings[i]
    d.textContent=['Self','Other','Environment'][i]+'  ·  '+[12,24,144][i]+'-step phase '+(n%[12n,24n,144n][i])+'  ·  '+(vals.length===1?'same score':i===2?'time ↑':vals[i])
    return d
  }))
  U('log160',chain160.length+' local · last n '+raw+' · '+chain160.at(-1).hash.slice(0,12))
  X('save160').disabled=false;render160()
 }catch(e){stale160();U('value160','Held');U('err160',e.message)}
 finally{busy160=false;for(const id of locks)X(id).disabled=false;liveStats160()}
}
function download160(name,o){
 const u=URL.createObjectURL(new Blob([JSON.stringify(o)+'\n'],{type:'application/json'}))
 const a=document.createElement('a');a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1500)
}
X('save160').onclick=()=>{if(selection160){
 const {score,sha256}=selection160;download160('Garden160-'+score.kind+'-'+sha256.slice(0,10)+'.json',{score,sha256})}}
X('return160').onclick=()=>download160('Returns160.json',{schema:'Garden160.returns.v1',authority:'NONE',shared_writes:0,rows:chain160})
X('open160').onclick=()=>X('load160').click()
X('load160').onchange=async e=>{
 const file=e.target.files?.[0];if(!file||busy160)return
 e.target.value=''
 try{
  require160(file.size<8000000,'score exceeds the 8 MB import limit')
  const {score:s,sha256}=JSON.parse(await file.text())
  require160(s?.schema==='Garden160.score.v1'&&s.authority==='NONE'&&Array.isArray(s.roots)&&s.rows&&typeof s.rows==='object'&&!Array.isArray(s.rows),'unsupported score')
  require160(sha256===await jsonHash160(s),'score hash mismatch')
  custom160({...s,sha256},'Opened · '+s.kind);await perform160()
 }catch(err){stale160();U('err160',err.message);U('value160','Held')}
}
X('play160').onclick=perform160
X('kind160').onchange=()=>{controls160();const k=X('kind160').value;if(/^\d$/.test(k))X('row160').value=k==='3'?689955:0;perform160()}
for(const id of ['n160','row160']){
 X(id).oninput=stale160
 X(id).onkeydown=e=>{if(e.key==='Enter')perform160()}
}
for(const [id,val] of [['zero160','0'],['jump160','27'],['max160',String(I64_MAX)]])X(id).onclick=()=>{X('n160').value=val;perform160()}
function liveStats160(){
 const l=live160
 U('auto160',l.count.toLocaleString()+' linked · '+l.made.toLocaleString()+' triads · '+l.holds+' held · selectable level '+(l.last?.level||0))
 X('last160').disabled=busy160||l.latest===null;X('tree160').disabled=busy160||!l.last
}
for(const [button,sum] of [['last160',false],['tree160',true]])X(button).onclick=()=>{
 const id=sum?live160.last.id:live160.latest
 custom160({roots:[id],kind:sum?'sum':'live',rows:live160.export(id)},sum?'Live triad · level '+live160.last.level:'Live · latest law')
 perform160()
}
setInterval(liveStats160,500);controls160();perform160()
