"""Bind the WA7 octave kernel and WA5 Palace to six fixed face centers. No control outputs."""
from Pages160 import *
import importlib.util,struct
from itertools import combinations,product
DONOR=Path.home()/'AuraOS-Workspaces'/'Gemini_Work_Agent_7_2026-12-30'/'glyph_recovery'
if not (DONOR/'cipher12_prototype_verifier.py').exists():DONOR=H.parent/'src'/'EVE160'
def donor():
    p=DONOR/'cipher12_prototype_verifier.py'
    need(filehash(p)=='ed71cb1265721334194588e722d3cc1c4ed4a377590a8f1049daac6fd432dc93','WA7 verifier')
    spec=importlib.util.spec_from_file_location('wa7_oct',p)
    w=importlib.util.module_from_spec(spec);sys.modules[spec.name]=w;spec.loader.exec_module(w)
    return w
def glyphs(w):
    p=DONOR/'proto_out'/'cipher12_prototype.k27z.aev'
    raw=(p if p.exists() else DONOR/'prototype.aev').read_bytes()
    need(sha(raw)=='aed563309f0a2fdb281eb8e6669bcbcf929a6e197051df9ac8219f7bf8a31d8a','WA7 archive')
    rs=w.GF256RS64()
    for count in (2,3):
        for missing in combinations(range(6),count):
            out,status=rs.heal_erasures([None if j in missing else raw[j*1080:(j+1)*1080] for j in range(6)])
            need((count==2 and b''.join(out)==raw) or (count==3 and not out and status.startswith('SAFE_HOLD')),'panel gate')
    core=raw[:4320];need(sha(core)=='0f2ae58095aaf287fd2b8331d59c2e89be2d17e22ef9f629fe15e1087a4ab7be','cold projection')
    # Regenerate every geometry tuple from the WA7 field program. Do not store 64 raster images.
    ids=set();fields=set()
    for i in range(64):
        a,b,ox,oy,phase,r,t,u=struct.unpack_from(w.GLYPH_FMT,core,48*i)
        row,j=divmod(i,9)
        wanted=tuple(map(w.f32,[3+j*.75+row*.375,2.5+(8-j)*.65+row*.25,j*(math.pi/4.5)+row*(math.pi/16),
             (.28 if j==4 else (.38 if w.CELL_IS_UPPER_9[j] else .32))+row*.015]))
        need(wanted==(ox,oy,phase,r) and t>>32==i,'glyph recipe')
        ids.add(a);fields.add(wanted)
    need(len(ids)==len(fields)==64,'glyph alias')
    return dict(sha=sha(core[:3072]),records=len(fields),record_bytes=48,upper=list(w.CELL_IS_UPPER_9),pairs=15,triples=20)
# Exact 2O. Quaternion components are integers divided by sqrt(D), D in {1,2,4}.
def normalize(q):
    f=math.gcd(*q);q=tuple(x//f for x in q)
    need(sum(x*x for x in q) in (1,2,4),'unit')
    return q
def times(q,z):
    a,b,c,d=q;e,f,g,h=z
    return normalize((a*e-b*f-c*g-d*h,a*f+b*e+c*h-d*g,a*g-b*h+c*e+d*f,a*h+b*g-c*f+d*e))
def inv(q):return (q[0],-q[1],-q[2],-q[3])
def orient(q,v):return times(times(q,(0,*v)),inv(q))[1:]
def rotation():
    Q=[(1,0,0,0)];G=[(1,1,0,0),(1,0,1,0),(1,0,0,1)]
    for q in Q:
        for g in G:
            p=times(g,q)
            if p not in Q:Q.append(p)
    need(len(Q)==48,'double cover')
    faces=defaultdict(list);moves=[]
    for i,q in enumerate(Q):
        axes=tuple(orient(q,g[1:]) for g in G)
        faces[axes].append(i);moves.append([Q.index(times(g,q)) for g in G+list(map(inv,G))])
    need(len(faces)==24 and all(len(v)==2 and tuple(-a for a in Q[v[0]])==Q[v[1]] for v in faces.values()),'cover')
    for i in range(48):
        for j in range(6):
            k=i
            for _ in range(4):k=moves[k][j]
            need(Q[k]==tuple(-a for a in Q[i]),'one turn')
            for _ in range(4):k=moves[k][j]
            need(k==i and moves[moves[i][j]][(j+3)%6]==i,'undo')
    return dict(q=Q,next=moves,pairs=list(faces.values()))
from collections import defaultdict
def attach(v,g,w):
    import Score159 as s,Light159 as l,Faces156 as F
    from Sphere150 import FRAMES,targets
    from Chromatic148 import Lens
    views=[];cuts=[];points=0
    with contextlib.closing(v.Reader(R/'EVE159_Native',v.LABEL,'eve',Run159.PIN,hot=3)) as reader,contextlib.closing(v.Reader(R/'Score159_Native','scores','eve',l.S,hot=3)) as store:
        hub=s.Score(g,reader,store,'EVE')
        for h,p,d in product(range(3),s.POLES,s.DIR):
            arm=hub.atlas.arm(h,p,d);token=arm['letter']+arm['hex']
            lens=Lens(token,arm['trail'],arm['palette'])
            q=w.Cipher12OctaveRoot.from_token(token)
            seq=w.Cipher12OctaveRoot.from_kernel_24b(token,q.kernel_24b())
            ticket,k=hub.ticket('agent60',[13,4,22],24+h,h,p,d)
            frame=hub.observe(ticket,k)
            need(frame.pole==p and ticket['body']['path']==list(F.path(h,p)),'face contact')
            if d in s.DIR[:4]:need(arm['to']==targets(p)[s.DIR.index(d)] and p in targets(arm['to']),'boundary')
            for a,b,c in product(range(24),repeat=3):
                u=seq.cell24(a,b,c)
                need(u==lens.root.cell24(a,b,c) and seq.recover_z24(a,b,u)==c,'octave drift')
                points+=1
            views.append([h,p,d,arm['letter'],arm['color'],arm['hex'],arm['palette'],arm['trail'],arm['to'],F.FACE[p],list(q.kernel_24b()),lens.forward])
            cuts.append(ticket['check'])
    helix=[];pt=(0,0)
    for j in range(36):
        helix.append(pt);y=w.helical_6x6_step(*pt,1,0,1)
        need(w.helical_6x6_unstep(*y,1,0,1)==pt,'seam');pt=y
    need(pt==(0,0) and helix[-1]==(5,5) and len(set(helix))==36,'helical orbit')
    return dict(views=views,positions=points,geometry=FRAMES,helix=helix,tickets=sha(enc(cuts)),anchors=F.FACE,center=13)
def make():
    w=donor()
    with Run159.inherited() as (v,g):
        return dict(schema='Garden160.six-cross.v1',authority='NONE',shared_writes=0,rotation=rotation(),glyph=glyphs(w),**attach(v,g,w))
if __name__=='__main__':
    out=make();print(sha(enc(out)),out['positions'])
    dest=H/'Sphere160.json'
    if dest.exists():need(json.loads(dest.read_bytes())==json.loads(enc(out)),'comparison')
    else:sealjson(dest,out)
