"""Read WA7 L4 exports, rederive the math, preserve source coordinates and seal new relationships.
Python 3.11+. Uses EVE 159 and the pinned native V-Glass stack. Run from an isolated review tree.
"""
from pathlib import Path
import sys,os,itertools,json,hashlib,base64,struct,time,math,contextlib,zlib,re,tempfile,argparse,functools
from collections import Counter,OrderedDict
H=Path(__file__).resolve().parent
R=next(p for p in (H.parent/'MetaScale-159-review',H.parent/'work159') if (p/'Run159.py').is_file())
sys.path.insert(0,str(R))
import Run159
S=('S_quad_poly','S_cubic_poly','S_tri_mod','macro')
OP=('PREFIX_EX','MUL','CRT_FOLD','POLY_MOD','SPAN_3','SPAN_9','SPAN_27','SPAN_81','LIN_COMB','SHELL4D','SHELL4D_PREFIX')
W=2187
BASE='007062de3685e04bcf49fb5d75adf6e0ede9ed9acd6f6fcf6b2b516b6c268b90'
def need(cond,why):
    if not cond:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def enc(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def sealjson(p,x):
    with p.open('xb') as f:
        f.write(enc(x)+b'\n');f.flush();os.fsync(f.fileno())
def decode_file(src,expected,tmp):
    # Only one DATA panel is in transit. The uncompressed staging file is disposable.
    need(filehash(src)==expected,'source fingerprint')
    with src.open('rb') as f,tmp.open('xb') as out:
        tag=b'"panels":[';hdr=f.read(8192);k=hdr.index(tag)
        root=json.loads(hdr[:k]+tag+b']}')
        need(root['authority']=='NONE' and root['schema']=='aura.l4_vglass_cartridge.v1' and root['codec']=='RS64_GF256_0x11D_ZLIB9','export contract')
        plainlen=root['uncompressed_len'];remaining=root['compressed_len'];sl=root['shard_len']
        need(0<plainlen<=4_000_000_000 and sl==(remaining+3)//4,'lengths')
        f.seek(k+len(tag))
        d=zlib.decompressobj();cr=hashlib.sha256();hr=hashlib.sha256()
        for i in range(6):
            pos=f.tell();s=f.read(2048);sep=b'"b64":"';k=s.index(sep)
            meta=json.loads(s[:k]+b'"b64":""}')
            need(meta['panel_index']==i and meta['kind']==('DATA' if i<4 else 'PARITY') and meta['bytes_len']==sl,'panel header')
            f.seek(pos+k+len(sep));raw=base64.b64decode(f.read(4*((sl+2)//3)),validate=True)
            need(len(raw)==sl and sha(raw)==meta['sha256'] and f.read(3)==(b'"},' if i<5 else b'"}]'),'panel')
            if i<4:
                stop=min(sl,remaining);remaining-=stop
                for off in range(0,stop,131072):
                    piece=raw[off:min(stop,off+131072)];cr.update(piece);a=d.decompress(piece,plainlen-out.tell()+1)
                    need(out.tell()+len(a)<=plainlen,'payload bound')
                    hr.update(a);out.write(a)
            del raw
        need(f.read(64).strip()==b'}' and not remaining and d.eof and not d.unused_data and not d.unconsumed_tail,'truncated')
        need(out.tell()==plainlen and hr.hexdigest()==root['uncompressed_sha256'] and cr.hexdigest()==root['compressed_sha256'],'payload')
    return root
def chunks(f,count):
    dec=json.JSONDecoder();buf='';pos=0
    for j in range(count):
        if len(buf)-pos<65536:buf=buf[pos:]+f.read(1048576).decode('ascii');pos=0
        row,stop=dec.raw_decode(buf,pos)
        need(buf[stop]==(',' if j+1<count else ']'),'missing row')
        yield row,buf[pos:stop].encode()
        pos=stop+1
    need((buf[pos:]+f.read().decode()).strip()=='}}','unexpected tail')
def header(f):
    tag=b'"laws":[';buf=bytearray()
    while True:
        pos=len(buf);s=f.read(524288);need(s and pos<=67108864,'macro section')
        buf.extend(s);k=buf.find(tag,max(0,pos-len(tag)))
        if k>=0:break
    f.seek(k+len(tag));x=json.loads(buf[:k]+tag+b']}}')
    need(x['schema']=='aura.l4_combined_bundle.v1' and x['source_checkpoint_sha256']==BASE,'unrecognized Garden')
    need(all(t['authority']=='NONE' and t['source_checkpoint_sha256']==BASE for t in (x,x['meso'],x['macro'])),'lineage')
    return x
def basic(j,r):
    from Laws157 import canon
    if j==2:
        need(type(r)is int and 2<=r<=100000,'modulus')
        return (0,1,1),r
    need(type(r)is list and len(r)==(2 if j==0 else 4) and all(type(t)is int and 0<=t<2**53 for t in r),'integer leaf')
    return canon([0,*r] if j==0 else r),0
def apply(v,op,params,parents):
    from Laws157 import add,shift,prefix
    if op>=9:
        h,=params;need(1<=h<10**9 and not parents,'shell')
        c=(0,1,14,36,24);q=add(shift(c,h),c,-1)
        return (prefix(q) if op==10 else q),0
    if 4<=op<=7:
        (c,m),=parents
        return v.O.span(c,m,0,3**(op-3)),m
    if op==8:
        (c,m),(d,n)=parents;a,b=params
        need(m==n==0 and 1<=min(a,b)<=max(a,b)<=12,'weighted sum')
        return add(tuple(t*a for t in c),tuple(t*b for t in d)),0
    return v.derive(OP[op],parents)
def parts(rec):
    op=rec[0];n=2 if op==8 else int(op>=9)
    return op,rec[1:1+n],rec[1+n:]
def verify_row(v,x,table,leaves):
    k=x['canonical'];op=OP.index(x['op']);name=x['name']
    params=[];parents=[];links=[];depth=1
    if op>=9:
        h=int(name.rsplit('_h',1)[1]);need(x['parents']==['n^4_h'+str(h)],'shell parent')
        params=[h]
    else:
        if op==8:
            a,b=re.fullmatch(r'@meta_comb_(\d+)x_(\d+)y_p\d+',name).groups()
            params=[int(a),int(b)]
        for p in x['parents']:
            if type(p)is str:
                pk=p
            else:
                j=S.index(p['schema']);i=p['row_index']
                need(j<3 and type(i)is int and 0<=i<len(leaves[j]),'invalid coordinate')
                val=leaves[j][i];need(val==p['m' if j==2 else 'row'],'leaf source mismatch')
                pk=v.key(*basic(j,val))
            link=table[pk];depth=max(depth,1+(link&255));links.append(link>>8)
            c,m=pk.split('|');parents.append((tuple(map(int,c.split(','))),int(m)))
    c,m=apply(v,op,params,parents)
    need(depth<256 and 1<=len(c)<=5 and min(c)>=0 and k==v.key(c,m) and x['c']==list(map(str,c)) and x['m']==str(m),'formula mismatch '+k)
    return [op,*params,*links],depth
def packed(page):
    # Varints. Each record begins with its own word count.
    b=bytearray()
    for row in page:
        row=row if isinstance(row,list) else [row]
        b.append(len(row))
        for m in row:
            need(type(m)is int and 0<=m<2**64,'word')
            while m>=128:b.append(128|(m&127));m>>=7
            b.append(m)
    return bytes(b)
def unpack(b):
    out=[];i=0
    while i<len(b):
        row=[];n=b[i];i+=1
        for _ in range(n):
            m=0;shift=0
            while True:
                x=b[i];i+=1;m|=(x&127)<<shift
                if x<128:break
                shift+=7;need(shift<64,'varint')
            row.append(m)
        out.append(row)
    return out
def absorb(v,src,pin,dest,parent=None):
    t0=time.perf_counter()
    need(not dest.exists(),'choose a new branch')
    prev=parent['totals'] if parent else [0]*4
    ops=Counter();depths=Counter();samples={};deep=[];top=0;table={};streams=[];digests=[]
    with tempfile.TemporaryDirectory(dir=dest.parent,prefix='hydrating-') as td:
        stage=Path(td)/'segment';stage.mkdir()
        tmp=Path(td)/'decoded';root=decode_file(src,pin,tmp)
        with tmp.open('rb') as f,v.Writer(stage,'relations','eve') as w:
            x=header(f);meso=x['meso'];schemas=meso['schemas'];count=x['macro']['totalMacroLaws']
            need(not schemas['S_general']['rows'] and set(schemas)==set(S[:3])|{'S_general'},'unsupported generator')
            leaves=[schemas[tag]['rows'] for tag in S[:3]]
            totals=[len(l) for l in leaves]+[count]
            need(sum(totals[:3])==meso['totalUniqueLaws'] and all(a>=b for a,b in zip(totals,prev)),'shrinking branch')
            meta=root['metadata'];state=x['garden_state']
            need(meta['pulses']==state['pulses'] and meta['total_unified_laws']==sum(totals) and meta['total_l2_laws']==sum(totals[:3]) and meta['total_l3_l4_laws']==count,'totals')
            def stream(j):
                nonlocal top,deep
                digest=hashlib.sha256();page=[];start=len(w.desc)
                data=chunks(f,count) if j==3 else ((val,enc(val)) for val in leaves[j])
                for i,(row,original) in enumerate(data):
                    digest.update(original);digest.update(b'\n')
                    if parent and i+1==prev[j]:need(digest.hexdigest()==parent['digests'][j],'history fork in '+S[j])
                    if j==3:
                        rec,depth=verify_row(v,row,table,leaves);k=row['canonical']
                        op=OP[rec[0]];ops[op]+=1;depths[depth]+=1
                        if depth>top:top=depth;deep=[]
                        if depth==top and len(deep)<3:deep.append([i,k])
                        samples[op]=[i,k]
                    else:
                        rec=row;depth=0;k=v.key(*basic(j,rec))
                    need(k not in table,'duplicate mathematical identity')
                    table[k]=((4*i+j)<<8)|depth
                    if i>=prev[j]:page.append(rec)
                    if len(page)==W:w.add(packed(page));page=[]
                if page:w.add(packed(page))
                streams.append([prev[j],totals[j],start,len(w.desc)-start])
                digests.append(digest.hexdigest())
            for j in range(4):stream(j)
            need(len(table)==sum(totals),'row count')
            del table,leaves,schemas,meso
        summary=dict(schema='Garden160.relations.v1',authority='NONE',shared_writes=0,base=BASE,
          name=src.name,sha256=pin,bytes=src.stat().st_size,payload=root['uncompressed_sha256'],state=state,
          previous=parent['id'] if parent else None,totals=totals,new=sum(totals)-sum(prev),streams=streams,
          digests=digests,ops=dict(ops),depths={str(k):depths[k] for k in sorted(depths)},deep=deep,
          segment=w.pin,rows_per_page=W,pages=len(w.desc),math_only=True,
          stored_bytes=sum(p.stat().st_size for p in (stage/'relations').iterdir()))
        summary['id']=sha(enc(summary))
        sealjson(stage/'index.json',summary)
        with Shelf(v,dest.parent,summary['id'],stage) as bank:
            checks=[]
            for i,k in [*samples.values(),*deep]:
                cm=bank.get(4*i+3);need(v.key(*cm)==k,'reopen')
                checks.append([list(map(str,cm[0])),str(cm[1]),str(2**63-1)])
            ans=v.M.invoke(checks,'run')
            need(len(ans)==len(checks) and all(int(a['value'])==v.M.oracle(tuple(map(int,c)),int(m),int(n)) for (c,m,n),a in zip(checks,ans)),'dispatch')
            # Validate each sealed page, every legal omission pair on the first, every triple held.
            r=bank.readers[-1]
            for ix in range(len(r.desc)):r.page(ix)
            if r.desc:
                q=r.page(0)
                for pair in itertools.combinations(range(6),2):need(q==r.page(0,pair),'two erasures')
                for triple in itertools.combinations(range(6),3):
                    try:r.page(0,triple)
                    except ValueError:continue
                    raise ValueError('three erasures')
            result=dict(id=summary['id'],source=pin,verified_rows=count,checks=len(ans),examples=samples,lanes=dict(Counter(a['lane'] for a in ans)),
                read_all_pages=len(r.desc),first_page_pairs=15 if r.desc else 0,first_page_triples=20 if r.desc else 0,
                seconds=round(time.perf_counter()-t0,3),authority='NONE',shared_writes=0)
        sealjson(stage/'receipt.json',result)
        need(not dest.exists(),'existing branch');stage.rename(dest)
    return summary
def read_index(p):
    a=json.loads((p/'index.json').read_bytes());identity=a.pop('id')
    need(sha(enc(a))==identity and a['authority']=='NONE' and a['shared_writes']==0 and a['base']==BASE and a['rows_per_page']==W,'index')
    a['id']=identity
    return a
class Shelf:
    def __init__(self,v,root,tip,staging=None):
        self.v=v;self.readers=[];self.cache=OrderedDict();self.reads=0;self.trace={}
        paths=[p for p in Path(root).iterdir() if p.is_dir() and p.name.startswith('P') and (p/'index.json').exists()]
        if staging:paths.append(staging)
        db={x['id']:(p,x) for p in paths for x in [read_index(p)]}
        stack=[]
        while tip:
            p,x=db.pop(tip);stack.append((p,x));tip=x['previous']
        self.parts=list(reversed(stack));self.head=self.parts[-1][1]
        for p,x in self.parts:self.readers.append(v.Reader(p,'relations','eve',x['segment'],hot=0))
    def __enter__(self):return self
    def __exit__(self,*args):
        for r in self.readers:r.close()
        self.cache.clear()
    def row(self,addr):
        i,j=divmod(addr,4)
        for k,(_,part) in enumerate(self.parts):
            a,b,offset,_=part['streams'][j]
            if a<=i<b:
                t,u=divmod(i-a,W);key=(k,offset+t)
                if key not in self.cache:
                    self.cache[key]=unpack(self.readers[k].page(offset+t));self.reads+=1
                    if len(self.cache)>6:self.cache.popitem(last=False)
                self.cache.move_to_end(key)
                return self.cache[key][u]
        raise KeyError(addr)
    def get(self,addr):
        self.trace={}
        @functools.lru_cache(None)
        def expand(i):
            r=self.row(i);j=i%4;self.trace[i]=r
            if j<3:return basic(j,r[0] if j==2 else r)
            op,params,links=parts(r)
            need(all(p%4!=3 or p<i for p in links),'cyclic dependency')
            return apply(self.v,op,params,[expand(p) for p in links])
        return expand(addr)
    def score(self,addr):
        c,m=self.get(addr)
        return dict(root=addr,key=self.v.key(c,m),terms={str(i):self.trace[i] for i in sorted(self.trace)},source=self.head['id'])
def ingest(v,root,pairs):
    root.mkdir(parents=True,exist_ok=True);prev=None;results=[]
    for src,pin in pairs:
        name=re.fullmatch(r'aura_autonomous_garden_p(\d+)_l4_vglass.json',src.name).group(1)
        dest=root/('P'+name)
        if dest.exists():
            x=read_index(dest);need(x['sha256']==pin and x['previous']==(prev['id'] if prev else None),'branch differs')
        else:x=absorb(v,src,pin,dest,prev)
        prev=x;results.append(x)
        print(name,x['state']['pulses'],sum(x['totals']),x['new'],x['stored_bytes'],x['id'],flush=True)
    return results
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--root',type=Path,default=H/'Garden160')
    a.add_argument('--inputs',type=Path,default=Path.home()/'Downloads')
    a.add_argument('--through',type=int,default=1755875)
    a.add_argument('--tip',help='Pinned segment identity for a selective query')
    a.add_argument('--macro',type=int,default=0)
    a.add_argument('--n',type=int,default=1200)
    a.add_argument('--order',type=int,default=0)
    a.add_argument('--add',nargs=2,metavar=('NEW_EXPORT','EXPECTED_SHA256'),help='Append an independently pinned export after the known inputs')
    o=a.parse_args()
    with Run159.inherited() as (v,g):
        if o.tip:
            with Shelf(v,o.root,o.tip) as b:
                s=b.score(4*o.macro+3)
                print(json.dumps(dict(score=s,execution=v.dispatch(s['key'],sha(enc(s)),o.n,o.order),pages=b.reads,cache=len(b.cache)),indent=2))
        else:
            pins=json.loads((H/'Sources160.json').read_bytes())['checkpoints']
            pairs=[(o.inputs/('aura_autonomous_garden_p'+k+'_l4_vglass.json'),z) for k,z in pins.items() if int(k)<=o.through]
            if o.add:pairs.append((Path(o.add[0]),o.add[1]))
            ingest(v,o.root,pairs)
