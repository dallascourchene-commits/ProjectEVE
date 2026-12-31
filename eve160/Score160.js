// EVE 160 companion to WA7's AutonomousGarden. Stored score rows never contain executable code.
const require160=(ok,s)=>{if(!ok)throw Error(s)}
const names160=['Prefix','Product','CRT fold','Periodic','Span 3','Span 9','Span 27','Span 81','Weighted pair','4D shell','4D prefix']
function refs160(row){const k=row[0];return k>=9?[]:row.slice(k===8?3:1)}
function leaf160(id,row){
 const j=id%4,r=row.map(BigInt)
 require160(row.length===[2,4,1][j],'leaf shape')
 return j===2?[[0n,1n,1n],r[0]]:[canon(j===0?[0n,...r]:r),0n]
}
function resolve160(r,p){
 const k=r[0], A=p[0],B=p[1]
 require160(k<=10&&p.length===[1,2,2,2,1,1,1,1,2,0,0][k],'parent count')
 if(k===0){require160(A[1]===0n&&A[0].length<5,'prefix domain');return [prefixExclusive(A[0]),0n]}
 if(k===1){require160(!A[1]&&!B[1]&&A[0].length+B[0].length<=6,'product domain');return [mulPoly(A[0],B[0]),0n]}
 if(k===2){require160(A[1]>1n&&B[1]>1n&&gcdBig(A[1],B[1])===1n&&String(A[0])===String(B[0]),'CRT domain');return [A[0],A[1]*B[1]]}
 if(k===3){require160(!A[1]&&B[1]>1n,'fold domain');return [A[0],B[1]]}
 if(k<8)return [spanPoly(A[0],3n**BigInt(k-3),A[1]),A[1]]
 if(k===8){require160(!A[1]&&!B[1]&&r[1]>=1&&r[1]<=12&&r[2]>=1&&r[2]<=12,'combination domain');return [addPoly(scalePoly(A[0],BigInt(r[1])),scalePoly(B[0],BigInt(r[2]))),0n]}
 require160(r.length===2&&r[1]>0,'shell width')
 const n4=[0n,1n,14n,36n,24n],c=addPoly(shiftPolySigned(n4,BigInt(r[1])),n4,-1n)
 return [k===9?c:prefixExclusive(c),0n]
}
const pageCache=new Map();let fetched160=0
async function read160(id){
 const lane=id%4, i=Math.floor(id/4)
 const seg=CAT.segments.find(s=>i>=s[lane][0]&&i<s[lane][1])
 require160(seg,'outside the sealed catalogue')
 const [a,b,offset]=seg[lane],key=offset+Math.floor((i-a)/2187)
 if(!pageCache.has(key)){
  const [hash,stream]=CAT.pages[key],raw=await inflateZlib(b64ToU8(stream))
  require160(await sha256Hex(raw)===hash,'changed native page')
  const rr=[]
  for(let p=0;p<raw.length;){
   const n=raw[p++],row=[]
   for(let j=0;j<n;j++){
    let v=0,b=1,u
    do{u=raw[p++];v+=(u&127)*b;b*=128}while(u&128)
    require160(Number.isSafeInteger(v),'unsafe word');row.push(v)
   }
   rr.push(row)
  }
  pageCache.set(key,rr);fetched160++
  if(pageCache.size>6)pageCache.delete(pageCache.keys().next().value)
 }
 const block=pageCache.get(key);pageCache.delete(key);pageCache.set(key,block)
 return block[(i-a)%2187]
}
function time160(shell){
 require160(lawKey(...shell)==='1,14,36,24|0','unit shell required')
 let x=[0n]
 for(const [w,L] of [[1n,3n],[2n,9n],[4n,27n]])x=addPoly(x,scalePoly(spanPoly(shell[0],L),w))
 return [prefixExclusive(x),0n]
}
async function open160(roots,kind,local=null){
 const memo=new Map(),rows=Object.create(null)
 require160(['solo','temporal','triad','live','sum'].includes(kind)&&roots.length===(kind==='triad'?3:1),'score shape')
 async function go(id,d){
  require160(Number.isSafeInteger(id)&&id>=0&&id<=4294967295&&d<96&&memo.size<=65536,'address or depth')
  if(memo.has(id))return memo.get(id)
  const r=local?local[String(id)]:await read160(id)
  require160(Array.isArray(r)&&r.length>=1&&r.length<=5&&r.every(x=>Number.isSafeInteger(x)&&x>=0&&x<2**48),'row')
  rows[id]=r
  let pair
  if(id%4!==3)pair=leaf160(id,r)
  else{
   const inputs=[]
   for(const l of refs160(r)){require160(l%4!==3||l<id,'cycle');inputs.push(await go(l,d+1))}
   pair=resolve160(r,inputs)
  }
  require160(pair[0].length<=5&&pair[0].every(z=>z>=0n&&z<(1n<<128n))&&pair[1]<=100000n&&pair[1]!==1n,'scope')
  memo.set(id,pair);return pair
 }
 const acts=[]
 let visits=0
 async function reduce(id,d){
  require160(d<32&&++visits<=135000,'tree size')
  if(!Array.isArray(id))return go(id,0)
  require160(kind==='sum'&&id.length===3,'ordered triple')
  const [x,y,z]=await Promise.all(id.map(child=>reduce(child,d+1)))
  require160(x[1]===y[1]&&y[1]===z[1],'mixed residue rings')
  const c=addPoly(addPoly(x[0],y[0]),z[0])
  return [x[1]?canon(c.map(t=>t%x[1])):c,x[1]]
 }
 for(const root of roots)acts.push(await reduce(root,0))
 if(kind==='triad'||kind==='temporal')acts[acts.length-1]=time160(acts[acts.length-1])
 return {acts,recipe:{schema:'Garden160.score.v1',kind,roots,rows,authority:'NONE'}}
}
function play160(pair,n){
 const [c,m]=pair
 let value=evalLawBig(c,m,n),lane='BigInt'
 try{
  if(c.some(x=>x>I64_MAX))return {value,lane}
  const f=compileLawI64(c,m)
  if(n<=f.safe64){
   const w=f.fn(n)
   require160(w===value,'WASM mismatch');lane='WASM i64'
  }
 }catch(e){if(!String(e).includes('HOLD_I64_UNSAFE_AT_ZERO'))throw e}
 return {value,lane}
}
// The running laboratory retains its original proposal/verification loop. Only admitted records enter this graph.
const ops160=['PREFIX_EX','MUL','CRT_FOLD','POLY_MOD','SPAN_3','SPAN_9','SPAN_27','SPAN_81','LIN_COMB','SHELL4D','SHELL4D_PREFIX']
class Live160{
 constructor(){this.byKey=new Map();this.rows=[];this.forms=[0,0,0,0];this.tiers=new Map();this.count=0;this.made=0;this.last=null;this.latest=null;this.holds=0}
 add(rec){
  try{
   const pair=[rec.c,rec.m];let lane,row,parts=[]
   if(rec.tier===1){
    lane=rec.m?2:(rec.c[0]===0n&&rec.c.length<=3?0:1)
    row=lane===2?[Number(rec.m)]:lane===0?[Number(rec.c[1]||0n),Number(rec.c[2]||0n)]:[0,1,2,3].map(i=>Number(rec.c[i]||0n))
   }else{
    lane=3
    const op=ops160.indexOf(rec.op);require160(op>=0,'unsupported operation')
    if(op>=9)row=[op,Number(rec.name.split('_h').at(-1))]
    else{
     const params=op===8?rec.name.match(/comb_(\d+)x_(\d+)y/).slice(1).map(Number):[]
     parts=rec.parents.map(ref=>{
      let k=ref
      if(typeof ref!=='string'){
       const lane=['S_quad_poly','S_cubic_poly','S_tri_mod'].indexOf(ref.schema)
       k=lawKey(...leaf160(lane,lane===2?[ref.m]:ref.row))
      }
      const id=this.byKey.get(k);require160(id!==undefined,'unresolved live parent');return id
     })
     row=[op,...params,...parts]
    }
   }
   const from=id=>{const [l,r]=this.rows[Math.floor(id/4)];return l===3?resolve160(r,refs160(r).map(from)):leaf160(l,r)}
   const got=lane===3?resolve160(row,parts.map(from)):leaf160(lane,row)
   require160(lawKey(...got)===rec.canonical,'live reconstruction')
   const id=this.rows.length*4+lane
   this.rows.push([lane,row]);this.forms[lane]++;this.byKey.set(rec.canonical,id);this.latest=id;this.count++
   // Carry three distinct admissions in the same residue ring into a higher-order sum.
   let level=0,ref={id,pair};const group=String(rec.m)
   for(;;){
    const key=group+'/'+level
    const q=this.tiers.get(key)||[];q.push(ref);this.tiers.set(key,q)
    if(q.length<3)break
    const [a,b,c]=q.splice(0);let coeff=addPoly(addPoly(a.pair[0],b.pair[0]),c.pair[0])
    if(rec.m)coeff=canon(coeff.map(x=>x%rec.m))
    const next=[coeff,rec.m]
    for(const n of [1n,27n,1200n]){
     const direct=[a,b,c].reduce((s,t)=>s+evalLawBig(...t.pair,n),0n)
     require160(evalLawBig(...next,n)===(rec.m?direct%rec.m:direct),'carry')
    }
    level++;this.made++;ref={id:[a.id,b.id,c.id],pair:next}
    if(level<=8&&(!this.last||level>=this.last.level))this.last={level,...ref}
   }
  }catch(e){this.holds++}
 }
 export(id){
  const rows=Object.create(null)
  const visit=k=>{
   if(Array.isArray(k)){k.forEach(visit);return}
   if(k in rows)return
   const [l,r]=this.rows[Math.floor(k/4)];rows[k]=r
   if(l===3)refs160(r).forEach(visit)
  }
  visit(id);return rows
 }
}
let live160=new Live160()
const register160=garden.registerLaw.bind(garden),reset160=garden.reset.bind(garden)
garden.registerLaw=function(...a){const v=register160(...a);if(v.added)live160.add(v.rec);return v}
garden.reset=function(){reset160();live160=new Live160()}
