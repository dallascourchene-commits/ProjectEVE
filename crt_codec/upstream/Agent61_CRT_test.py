import json, math, random, zlib
from pathlib import Path
A,B=53,98
M=A*B
u=B*pow(B,-1,A); v=A*pow(A,-1,B)
seen=set()
for l in range(A):
 for g in range(B):
  s=(u*l+v*g)%M
  assert (s%A,s%B)==(l,g)
  seen.add(s)
assert len(seen)==M
# Three-symbol block packing, versus fixed 13-bit per symbol.
# 5194**3 fits in 38 bits; 3*13=39.
r=random.Random(61); trials=10000
for _ in range(trials):
 x=[r.randrange(M) for _ in range(3)]
 p=x[0]+M*x[1]+M*M*x[2]
 y=[]
 for _ in range(3): p,a=divmod(p,M);y.append(a)
 assert x==y and p==0
out=dict(author='ChatGPT Agent 61',moduli=[A,B],coefficients=[u,v],exhaustive_pairs=len(seen),collisions=0,block_trials=trials,block_bits=(M**3-1).bit_length(),fixed_bits=39,scope='Digital integer encoding only; no physical frequency transmission tested')
print(json.dumps(out,indent=2));Path('/mnt/data/Agent61_CRT_receipt.json').write_text(json.dumps(out,indent=2)+'\n')
