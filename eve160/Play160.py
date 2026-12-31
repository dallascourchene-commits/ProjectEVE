"""Offline player for Garden160 v1. Standard library, Python 3.10+. No bank or checkpoint.
Example: python Play160.py Triad160.g16 9223372036854775807
         python Play160.py Triad160.json 27 --pack myscore.g16
Binary form preserves typed operations, parameter values, sharing and order. Source row IDs
and the discovery timeline remain in the corresponding JSON and custody records.
"""
import hashlib,json,math,argparse
from pathlib import Path
from functools import lru_cache
KINDS=('solo','temporal','triad','live','sum')
PARAM=(0,0,0,0,0,0,0,0,2,1,1,2,4,1,0,1)
ARITY=(1,2,2,2,1,1,1,1,2,0,0,0,0,0,3,0)
H=lambda b:hashlib.sha256(b).digest()
def check(ok,why):
    if not ok:raise ValueError(why)
def ui(x):
    check(type(x)is int and 0<=x<2**48,'integer range')
    b=bytearray()
    while x>127:b.append(128|(x&127));x>>=7
    b.append(x)
    return b
def pack(data):
    a=json.loads(data);s=a['score']
    check(H(json.dumps(s,separators=(',',':')).encode()).hex()==a['sha256'],'score digest')
    check(s['schema']=='Garden160.score.v1' and s['authority']=='NONE','schema')
    kind=KINDS.index(s['kind']);head=bytearray(b'G1')+bytes([kind])
    check(len(s['roots'])==(3 if kind==2 else 1),'parts')
    if kind in (1,2):
        t=s['time']
        check(t==dict(shell=4,width=1,span=[3,9,27],weight=[1,2,4],prefix='exclusive'),'span rule')
        head+=ui(t['span'][0])+ui(t['weight'][1])
    check(s['residues']==[97,101,103],'residue contract')
    for p in s['residues']:head+=ui(p)
    tags=[];args=bytearray();known={}
    def visit(i,d=0):
        check(d<128 and len(tags)<270000,'score too deep or large')
        if type(i)is list:
            check(kind==4 and len(i)==3,'sum shape');tags.append(14)
            for x in i:visit(x,d+1)
            return
        check(type(i)is int and 0<=i<2**32,'address')
        if i in known:
            check(known[i] is not None,'cycle');tags.append(15);args.extend(ui(known[i]));return
        k=len(tags);known[i]=None
        r=s['rows'][str(i)]
        check(type(r)is list and len(r)>0,'record')
        if i%4<3:op=11+i%4
        else:
            op,*r=r
            check(type(op)is int and 0<=op<=10,'opcode')
        n=PARAM[op];check(len(r)==n+ARITY[op],'arity');tags.append(op)
        for u in r[:n]:args.extend(ui(u))
        for x in r[n:]:
            check(type(x)is int and (x%4!=3 or x<i),'parent order');visit(x,d+1)
        known[i]=k
    for root in s['roots']:visit(root)
    check(len(known)==len(s['rows']),'unreachable record')
    head+=ui(len(tags))
    if len(tags)%2:tags.append(0)
    body=bytes(head)+bytes((a<<4)|b for a,b in zip(tags[::2],tags[1::2]))+bytes(args)
    return body+H(body)
def decode(data):
    b=data[:-32];check(b[:2]==b'G1' and H(b)==data[-32:],'G1 integrity')
    k=b[2];check(k<len(KINDS),'kind');pos=3
    def num():
        nonlocal pos
        value=0;start=pos
        for i in range(7):
            t=b[pos];pos+=1;value|=(t&127)<<(7*i)
            if t<128:
                check(ui(value)==b[start:pos],'noncanonical integer');return value
        raise ValueError('integer')
    time=(num(),num()) if k in (1,2) else None
    check(time in (None,(3,2)),'time')
    mods=[num() for _ in range(3)];check(mods==[97,101,103],'residues')
    cnt=num();check(1<=cnt<=270000,'nodes')
    off=pos;pos+=(cnt+1)//2
    check(pos<=len(b) and (cnt%2==0 or b[pos-1]&15==0),'nibbles')
    nodes=[]
    def read(d=0):
        i=len(nodes);check(i<cnt and d<128,'tree')
        op=(b[off+i//2]>>(4 if i%2==0 else 0))&15
        u=[num() for _ in range(PARAM[op])]
        if op==15:check(u[0]<i and nodes[u[0]] is not None,'link')
        if op==14:check(k==4,'sum')
        nodes.append(None);p=[read(d+1) for _ in range(ARITY[op])]
        nodes[i]=(op,u,p);return i
    roots=[read() for _ in range(3 if k==2 else 1)]
    check(len(nodes)==cnt and pos==len(b),'trailing data')
    return KINDS[k],time,mods,roots,nodes
def value(c,n):
    return sum(v*math.comb(n,i) for i,v in enumerate(c))
def differences(fn,m=0):
    # Every admitted transformation is known to have degree <= 4 before interpolation.
    row=[fn(i) for i in range(5)];c=[]
    while row:
        c.append(row[0]%m if m else row[0])
        row=[y-x for x,y in zip(row,row[1:])]
    while len(c)>1 and c[-1]==0:c.pop()
    return c
def compile_score(data):
    kind,time,mods,roots,nodes=decode(data)
    @lru_cache(None)
    def get(i):
        op,u,ids=nodes[i];p=[get(j) for j in ids]
        if op==15:return get(u[0])
        if op in (11,12,13):
            if op==13:
                check(2<=u[0]<=100000,'fold');return [0,1,1],u[0]
            c=[0,*u] if op==11 else u[:]
            while len(c)>1 and not c[-1]:c.pop()
            return c,0
        m=0
        if p:a,m=p[0]
        if len(p)>1:b,r=p[1]
        if op==0:
            check(m==0 and len(a)<=4,'prefix')
            c=differences(lambda x:sum(value(a,j) for j in range(x)))
        elif op==1:
            check(m==r==0 and len(a)+len(b)<=6,'product')
            c=differences(lambda x:value(a,x)*value(b,x))
        elif op==2:
            check(min(m,r)>1 and a==b and math.gcd(m,r)==1,'CRT')
            c=a;m*=r
        elif op==3:
            check(not m and r>1,'reduction');c=a;m=r
        elif 4<=op<=7:
            c=differences(lambda x:sum(value(a,x+j) for j in range(3**(op-3))),m)
        elif op==8:
            check(m==r==0 and 1<=min(u)<=max(u)<=12,'weights')
            c=differences(lambda x:u[0]*value(a,x)+u[1]*value(b,x))
        elif op in (9,10):
            h=u[0];check(h>0,'shell')
            def shell(z):return (z+h)**4-z**4
            c=differences(shell if op==9 else lambda x:sum(map(shell,range(x))))
        elif op==14:
            check(all(ring==m for _,ring in p),'mixed moduli')
            c=differences(lambda x:sum(value(f,x) for f,_ in p),m)
        else:raise ValueError('opcode')
        check(0<=m<=100000 and min(c)>=0 and max(c)<2**128,'domain')
        return c,m
    pairs=[get(i) for i in roots]
    if time:
        a,m=pairs[-1];check((a,m)==([1,14,36,24],0),'unit shell')
        span,w=time
        # Sum the shell over time first. The two end faces telescope.
        pairs[-1]=(differences(lambda x:sum(w**j*sum((x+t)**4-t**4 for t in range(span**(j+1))) for j in range(3))),0)
    return kind,mods,pairs
def perform(data,n):
    check(type(n)is int and n>=0,'nonnegative coordinate')
    if data[:2]!=b'G1':data=pack(data)
    kind,mods,pairs=compile_score(data)
    vals=[value(c,n)%m if m else value(c,n) for c,m in pairs]
    M=math.prod(mods);r=[vals[-1]%p for p in mods]
    folded=sum(x*(M//p)*pow(M//p,-1,p) for x,p in zip(r,mods))%M
    check(folded==vals[-1]%M,'projection')
    return dict(authority='NONE',shared_writes=0,kind=kind,n=str(n),parts=list(map(str,vals)),residues=r,crt=folded,bytes=len(data),sha256=H(data).hex())
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('score',type=Path);a.add_argument('n',type=int);a.add_argument('--pack',type=Path)
    x=a.parse_args();check(x.score.stat().st_size<=8000000,'size')
    data=x.score.read_bytes()
    if not data.startswith(b'G1'):data=pack(data)
    result=perform(data,x.n)
    if x.pack:
        if x.pack.exists():check(x.pack.read_bytes()==data,'choose a fresh path')
        else:
            with x.pack.open('xb') as f:f.write(data)
    print(json.dumps(result,indent=2))
