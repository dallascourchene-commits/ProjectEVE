"""A reusable three-part score and independent performance checks. No source checkpoint at play time."""
from Pages160 import *
import random
TIP='bbeaafdfeac92ef52bd92c1f60f0b129ea5a3095965c3d8291476faac6de0a5e'
SIZES=(3,9,27)
WEIGHTS=(1,2,4)
MOD=(97,101,103)
def crt(vals,moduli):
    M=math.prod(moduli)
    return sum(a*(M//p)*pow(M//p,-1,p) for a,p in zip(vals,moduli,strict=True))%M
def instrument(v,bank):
    from Laws157 import add,prefix
    origin=bank.score(4*1362+3)
    need(origin['key']=='1,14,36,24|0','unit shell')
    operands=[bank.score(4*i+3) for i,_ in bank.head['deep']]
    need(len(operands)==2,'this pinned frontier')
    c=(0,)
    for w,L in zip(WEIGHTS,SIZES):
        u=v.O.span(v.decode(origin['key'])[0],0,0,L)
        c=add(c,tuple(w*z for z in u))
    c=prefix(c)
    need(c==(0,2138967,339906,40140,3096),'score')
    return dict(version=160,authority='NONE',shared_writes=0,tip=TIP,terms=operands+[origin],
                transform=['PREFIX_EX','LIN_COMB',list(WEIGHTS),list(SIZES)],time=v.key(c,0),moduli=list(MOD))
def direct(n):
    return sum(w*sum((t+j+1)**4-(t+j)**4 for t in range(n) for j in range(L)) for w,L in zip(WEIGHTS,SIZES))
def crossed(n):
    # Summing over time first leaves a bounded number of fourth powers at both ends.
    return sum(w*sum((n+j)**4-j**4 for j in range(L)) for w,L in zip(WEIGHTS,SIZES))
def confirm(v,obj):
    for s in obj['terms']:
        def read(i):
            need(type(i)is int and 0<=i<2**32,'pointer')
            u=s['terms'][str(i)]
            if i%4<3:return basic(i%4,u[0] if i%4==2 else u)
            op,a,pp=parts(u);need(all(j%4!=3 or j<i for j in pp),'forward link')
            return apply(v,op,a,list(map(read,pp)))
        need(s['source']==TIP and v.key(*read(s['root']))==s['key'],'parent projection')
def routes(v,g,bank,obj,folder):
    import Score159 as S,Connect160 as C
    with v.Writer(folder,'scores','eve') as w:
        t={}
        for name,s in zip(('self','other','environment'),obj['terms']):
            item=dict(name=name,version=1,authority='NONE',body=dict(op='formula',term=s))
            t[name]=[w.add(v.enc(item)),v.cid(item)]
        q=dict(name='triad',version=1,authority='NONE',body=dict(op='sequence',children=[a[1] for a in t.values()]))
        t['triad']=[w.add(v.enc(q)),v.cid(q)];w.add(v.enc(t))
    checks=[];D=C.donor()
    with contextlib.closing(v.Reader(R/'EVE159_Native',v.LABEL,'eve',Run159.PIN,hot=3)) as r,contextlib.closing(v.Reader(folder,'scores','eve',w.pin,hot=3)) as st:
        hub=S.Score(g,r,st,'EVE')
        for h,name in enumerate(('self','other','environment')):
            s=obj['terms'][h];o=s['root']//4;path=[(o//27**j)%27 for j in range(4,-1,-1)]
            for p,d in itertools.product(S.POLES,S.DIR):
                ticket,k=hub.ticket(name,path,24+h,h,p,d);frame=hub.observe(ticket,k)
                u=hub.shelf.item(k)['body']['term'];arm=hub.atlas.arm(h,p,d)
                octv=D.Cipher12OctaveRoot.from_token(arm['letter']+arm['hex'])
                x,y,z=[a%24 for a in frame.parents[-3:]]
                need(octv.recover_z24(x,y,octv.cell24(x,y,z))==z and u==s and list(frame.parents)==path,'route')
                checks.append([p,d,h,k,ticket['check'],S.point(path)])
        tk,key=hub.ticket('triad',[13,13,13],720);need(hub.act(tk,key)['value']==q['body']['children'],'reopen')
    return dict(pin=w.pin,head=key,routes=len(checks),witness=v.cid(checks))
def perform(v,obj,n):
    confirm(v,obj);pairs=[v.decode(s['key']) for s in obj['terms'][:2]]+[v.decode(obj['time'])]
    out=v.M.invoke([[list(map(str,c)),str(m),str(n)] for c,m in pairs]+[[list(map(str,pairs[2][0])),str(m),str(n)] for m in MOD],'run')
    vals=[int(x['value']) for x in out]
    need([v.M.oracle(*p,n) for p in pairs]==vals[:3] and vals[2]==crossed(n),'direct check')
    need(vals[3:]==[vals[2]%m for m in MOD] and crt(vals[3:],MOD)==vals[2]%math.prod(MOD),'crt')
    return dict(n=str(n),tuple=list(map(str,vals[:3])),residues=vals[3:],crt=crt(vals[3:],MOD),lanes=[x['lane'] for x in out])
def run(v,g,record,n):
    with Shelf(v,H/'Garden160',TIP) as b:
        obj=instrument(v,b);reads=b.reads
        if not record:return perform(v,obj,n)
        with tempfile.TemporaryDirectory() as tmp:gate=routes(v,g,b,obj,Path(tmp))
        rng=random.Random(160)
        c,m=v.decode(obj['time'])
        small=[rng.randrange(500) for _ in range(100)]
        for n in small:need(direct(n)==v.M.oracle(c,m,n),'nested')
        probes=[0,1,27,2**63-1]+[rng.randrange(2**63) for _ in range(996)]
        for n in probes:
            a=v.M.oracle(c,0,n)
            need(a==crossed(n) and crt([a%p for p in MOD],MOD)==a%math.prod(MOD),'withdraw projection')
        wide=perform(v,obj,2**63-1)
        need(wide['crt']==697706 and wide['residues']==[82,99,87],'coordinate')
        chain=[dict(pulse=x['state']['pulses'],totals=x['totals'],source=x['sha256'],tip=x['id'],new=x['new'],bytes=x['stored_bytes']) for p,x in b.parts]
        return dict(authority='NONE',shared_writes=0,score=obj,score_id=v.cid(obj),routes=gate,nested=len(small),
           crt=len(probes),maximum=wide,history=chain,segments=len(chain),depths=b.head['depths'],pages=sum(len(r.desc) for r in b.readers),
           native_bytes=sum(x['bytes'] for x in chain),needed_pages=reads,hot_limit=6,loaded_source_checkpoints=0)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--n',type=int)
    args=parser.parse_args()
    with Run159.inherited() as (v,g):
        r=run(v,g,args.n is None,args.n)
        if args.n is not None:print(json.dumps(r,indent=2))
        else:
            print(v.cid(r),r['score_id'],r['needed_pages'],r['pages'],r['native_bytes'])
            dest=H/'Instrument160.json'
            if dest.exists():need(json.loads(dest.read_bytes())==r,'changed release')
            else:sealjson(dest,r)
