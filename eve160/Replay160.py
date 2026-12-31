"""Independent passes. The reference reads the export. The player has only the relationship pages."""
from Perform160 import *
import mmap
FMT=struct.Struct('<6Q')
def source_digest(v,src):
    with tempfile.TemporaryDirectory() as t:
        tmp=Path(t)/'plain'
        pin='7f262cb9d63a843ec2aad7c3fb571a103f5593592fe55e66543b26abd894bbc1'
        root=decode_file(src,pin,tmp);digest=hashlib.sha256()
        with tmp.open('rb') as f:
            doc=header(f)
            for j in range(3):
                for r in doc['meso']['schemas'][S[j]]['rows']:
                    k=v.key(*basic(j,r));digest.update((k+'\n').encode())
            for r,raw in chunks(f,doc['macro']['totalMacroLaws']):
                digest.update((r['canonical']+'\n').encode())
    return digest.hexdigest()
def regenerate(v):
    t=time.perf_counter()
    with Shelf(v,H/'Garden160',TIP) as bank,tempfile.TemporaryFile() as temp:
        counts=bank.head['totals'];memo=sum(counts)*FMT.size
        temp.truncate(memo)
        with mmap.mmap(temp.fileno(),0) as buf:
            sha256=hashlib.sha256();stats=Counter();leaf=0;words=0;top=0
            def get(j):
                i,lane=divmod(j,4)
                need(0<=lane<=3 and i<counts[lane] and (lane<3 or i<index),'earlier term')
                off=sum(counts[:lane])+i
                c=FMT.unpack_from(buf,off*FMT.size)
                return v.canon(c[:5]),c[-1]
            for j in range(4):
                for index in range(counts[j]):
                    r=bank.row(index*4+j)
                    if j==3:
                        op,params,links=parts(r)
                        c,m=apply(v,op,params,list(map(get,links)))
                        stats[OP[op]]+=1
                    else:
                        c,m=basic(j,r[0] if j==2 else r);leaf+=len(r)
                    top=max(top,len(c));words+=len(c)
                    FMT.pack_into(buf,FMT.size*(sum(counts[:j])+index),*c,*([0]*(5-len(c))),m)
                    sha256.update((v.key(c,m)+'\n').encode())
            need(stats==bank.head['ops'],'operator inventory')
            return dict(authority='NONE',shared_writes=0,tip=TIP,keys=sha256.hexdigest(),laws=sum(counts),macro=counts[3],primitives=sum(counts[:3]),
                        pages=bank.reads,hot_pages=len(bank.cache),temporary_table_bytes=memo,expanded_coefficients=words,
                        primitive_parameters_including_moduli=leaf,stored_macro_output_coefficients=0,max_terms=top,
                        ops=dict(stats),seconds=round(time.perf_counter()-t,4))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reference',type=Path);p.add_argument('--expected');a=p.parse_args()
    if not a.reference:
        def guard(event,args):
            if event=='open' and 'aura_autonomous_garden_p' in str(args[0]).lower():raise PermissionError('checkpoint excluded')
        sys.addaudithook(guard)
    with Run159.inherited() as (v,g):
        if a.reference:print(source_digest(v,a.reference))
        else:
            result=regenerate(v)
            if a.expected:need(a.expected==result['keys'],'different expanded catalogue')
            print(json.dumps(result,indent=2))
