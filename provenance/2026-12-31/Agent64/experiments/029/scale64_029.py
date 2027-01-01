import random,json,time,hashlib
from pathlib import Path
p=65521
groups=[list(range(3*i,min(3*i+3,24))) for i in range(8)]+[[]]
# ninth movement is closure, not a gate
def run(x,reverse=False):
    for group in (groups[::-1] if reverse else groups):
        for g in (group[::-1] if reverse else group):
            for s in (range(2,-1,-1) if reverse else range(3)):
                a=g%27;b=(g+1)%27
                x[s][b]=(x[s][b]+(-1 if reverse else 1)*(s+1)*x[s][a])%p
    return x
rng=random.Random(64);t=time.perf_counter();ok=0
for i in range(1000):
    x=[[rng.randrange(p) for _ in range(27)] for s in range(3)]
    y=run([v[:] for v in x]);ok+=run(y,True)==x
r=dict(lattice=[[a*b for b in (1,2,3)] for a in (1,3,9)],groups=groups,unique_gates=len(set(sum(groups,[]))),scale_gate_instances=72,exact_roundtrips=ok,trials=1000,elapsed_ms=(time.perf_counter()-t)*1000,negative_control_single_gate_per_move=9,scope="synthetic modular shears; no native K27 gate mapping; ninth movement closure only; no cross-scale coupling")
Path(__file__).with_suffix('.json').write_text(json.dumps(r,indent=2))
print(json.dumps(r))

