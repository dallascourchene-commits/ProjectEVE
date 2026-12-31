"""Carry the same G1 score through EVE's existing MemPalace, or cross-check the full bridge.
No production state is opened for writing. Run with --check to print a deterministic receipt.
"""
from Perform160 import H,R,Run159,TIP,need,enc,sha,Shelf,crossed
import Play160 as player
import contextlib,math,random,sys,argparse,json,tempfile,subprocess
from pathlib import Path
from itertools import product
def route(hub,s,profile,n,turn,h,p,d,step,expected):
    # Marks 0..23 are active on each axis. The high three marks name the torus.
    # Use one extra K27 digit on the path, never substitute it for an active cell.
    key=hub.shelf.table['score'][1]
    word=hub.atlas.arm(h,p,d)
    v=next(row for row in profile['views'] if row[:3]==[h,p,d])
    need([word[i] for i in ['letter','color','hex','palette','trail','to']]==v[3:9],'pose')
    xy=profile['helix'][step%36]
    x,y=[c+6*((turn//(4**j))%4) for j,c in enumerate(xy)]
    z=n%24;path=[24+h,x,y,z]
    ticket,received=hub.ticket('score',path,turn,h,p,d)
    need(key==received,'scope');frame=hub.observe(ticket,key)
    item=hub.shelf.item(key);body=ticket['body']
    need(frame.parents==tuple(path) and body['face']==profile['anchors'][p],'K27 anchor')
    raw=bytes.fromhex(item['body']['g1']);need(sha(raw)==expected,'wrong score')
    kernel=v[10];slot=kernel[(kernel[6+x%6]+kernel[12+y%6]+kernel[18+z%6])%6]
    lo=((x//6)^(y//6)^(z//6))&1
    hi=(x//12)^(y//12)^(z//12)^int(v[3].isupper())
    code=slot+6*(2*hi+lo)
    band,letter=divmod(code,6)
    rem=kernel[18:].index((kernel[:6].index(letter)-kernel[6+x%6]-kernel[12+y%6])%6)
    recovered=rem+6*((band^(x//6)^(y//6))&1)+12*((band//2)^(x//12)^(y//12)^int(v[3].isupper()))
    need(recovered==z,'inverse')
    value=player.perform(raw,n)
    pose=0
    for j in range(turn%8):pose=profile['rotation']['next'][pose][1]
    before=dict(body=key,score=expected,ticket=ticket['check'],source='MemPalace',word=word,
        port=body['face'],contact=body['contact'],zero=13,anchor=24+h,point=s.point(path),
        address=[x,y,z],cell24=code,lift=pose,clocks=body['clocks'])
    return [path,p,d,step,turn,str(n)],before,value
@contextlib.contextmanager
def open_hub(v,g,data):
    import Score159 as s
    player.compile_score(data)
    profile=json.loads((H/'Sphere160.json').read_bytes())
    need(sha((H/'Sphere160.json').read_bytes())=='815f941edb5073031153a0b2c5641cdf00edf5fa04f7b29acc9163671f304c90','observer pin')
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        item=dict(name='score',version=1,authority='NONE',body=dict(op='G1',g1=data.hex()))
        with v.Writer(root,'scores','eve') as w:
            j=w.add(enc(item));w.add(enc({'score':[j,v.cid(item)]}))
        with contextlib.closing(v.Reader(R/'EVE159_Native',v.LABEL,'eve',Run159.PIN,hot=3)) as r,contextlib.closing(v.Reader(root,'scores','eve',w.pin,hot=2)) as st:
            hub=s.Score(g,r,st,'EVE')
            yield s,hub,profile
def audit(v,g):
    original=(H/'Triad160.g16').read_bytes();live=(H/'LiveTriad160.g16').read_bytes()
    for name,data in [('Triad160',original),('LiveTriad160',live)]:
        need(player.pack((H/(name+'.json')).read_bytes())==data,'same score')
    rng=random.Random(161)
    coords=[0,1,27,1200,2**63-1,10**50]+[rng.randrange(2**63) for _ in range(994)]
    _,mods,pairs=player.compile_score(original);M=math.prod(mods)
    with Shelf(v,H/'Garden160',TIP) as bank:
        first=[bank.get(4*i+3) for i in [689955,941115]]
        for (c,m),(d,r) in zip(pairs,first):need(tuple(c)==d and m==r,'composition')
        for n in coords:
            t=crossed(n);expected=[v.M.oracle(c,m,n) for c,m in first]+[t]
            a=[player.value(c,n)%m if m else player.value(c,n) for c,m in pairs]
            need(a==expected,'alternative player')
            need(sum((t%k)*(M//k)*pow(M//k,-1,k) for k in mods)%M==t%M,'CRT')
        ex=json.loads((H/'Garden160/P1755875/receipt.json').read_bytes())['examples'];hits=[]
        for op,(j,key) in sorted(ex.items()):
            f=bank.score(j*4+3)
            o=dict(schema='Garden160.score.v1',kind='solo',roots=[f['root']],rows=f['terms'],authority='NONE',residues=mods)
            b=player.pack(json.dumps(dict(score=o,sha256=sha(json.dumps(o,separators=(',',':')).encode()))).encode())
            (c,m),=player.compile_score(b)[2]
            need(v.key(c,m)==key,op);hits.append(op)
    held=0
    for j in range(len(original)*8):
        altered=bytearray(original);altered[j//8]^=1<<(j%8)
        try:player.compile_score(bytes(altered))
        except ValueError:held+=1
    need(held==8*len(original),'integrity')
    detached=[]
    with tempfile.TemporaryDirectory() as temp:
        # The player plus one score, no source, no coefficient bank or third party imports.
        stage=Path(temp);(stage/'Play160.py').write_bytes((H/'Play160.py').read_bytes())
        for data,n in [(original,2**63-1),(live,27)]:
            (stage/'only.g16').write_bytes(data)
            out=json.loads(subprocess.check_output([sys.executable,'-B','-I','-S','Play160.py','only.g16',str(n)],cwd=stage))
            need(out==player.perform(data,n),'detached');detached.append(out)
    need(detached[0]['crt']==697706 and detached[1]['parts']==['32598730890'],'independent browser')
    prev='0'*64;events=[]
    with open_hub(v,g,original) as (s,hub,profile):
        for j,(h,p,d) in enumerate(product(range(3),s.POLES,s.DIR)):
            call,before,value=route(hub,s,profile,2**63-1,j,h,p,d,j,sha(original))
            need(value==detached[0],'projection altered law')
            receipt=s.receipt(prev,'EVE',j,call,before,value);events.append(receipt);prev=receipt['head']
        s.replay(events,prev,'EVE')
        need(len({a['event']['before']['ticket'] for a in events})==108,'perspective')
    return dict(authority='NONE',shared_writes=0,roles=s.ROLE,checks=len(coords),parts_compared=3*len(coords),families=hits,detached=detached,
      nodes=len(player.decode(original)[-1]),bit_changes_held=held,scope='EVE',ticket_count=len(events),head=prev,
      recipe_bytes=len(original)-32,integrity_bytes=32,player_bytes=(H/'Play160.py').stat().st_size)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--score',type=Path,default=H/'Triad160.g16')
    cli.add_argument('--n',type=int,default=27)
    cli.add_argument('--turn',type=int,default=4,help='quarter turns around Y')
    cli.add_argument('--step',type=int,default=35)
    cli.add_argument('--torus',type=int,choices=range(3),default=2)
    cli.add_argument('--pole',default='+X');cli.add_argument('--arm',default='in')
    a=cli.parse_args()
    with Run159.inherited() as (v,g):
        if a.check:result=audit(v,g)
        else:
            need(0<=a.n<10**241 and 0<=a.turn<2**31 and 0<=a.step<2**31 and a.score.stat().st_size<=8000000,'bounds')
            data=a.score.read_bytes()
            with open_hub(v,g,data) as (s,hub,profile):
                call=route(hub,s,profile,a.n,a.turn,a.torus,a.pole,a.arm,a.step,sha(data))
                result=s.receipt('0'*64,'EVE',0,*call)
    print(json.dumps(result,indent=2))
